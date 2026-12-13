"""Task-to-model router with fallback chains, live Relay /v1/models discovery, and $0 Gemini overflow.
Costs are Relay ratios (x multiplier). Zero-spend mode never selects a model above MAX_ZERO_RATIO."""
from dataclasses import dataclass
import datetime
import json
import logging
import os
import re
import time
import requests

log = logging.getLogger("undercurrent.llm_router")

RATIO = {
    "nemotron-3.5-super-vl": 0.001,
    "nemotron-3-ultra": 0.05,
    "nemotron-3.5-lightning": 0.05,
    "muse-spark-1.2": 0.05,
    "qwen3.7-plus": 0.1,
    "mimo-v2.6-flash": 0.1,
    "muse-ember": 0.1,
    "deepseek-v4-flash": 0.1,
    "minimax-m3.1-flash": 0.15,
    "deepseek-v4.1-flash-1017": 0.19,
    "qwen3.7-max": 0.2,
    "mimo-v2.5-pro": 0.25,
    "qwen3.8-max": 0.3,
    "mimo-v2.6-pro": 0.3,
    "deepseek-v4.1-flash": 0.3,
    "gpt-6-luna": 0.38,
    "deepseek-v4-pro": 0.6,
    "claude-haiku-4-5": 0.9,
    "gemini-3.5-flash": 1.0,
    "gemini-3.7-flash": 1.0,
    "gemini-3.8-flash": 1.0,
    "gpt-4o-transcribe": 1.0,
    "claude-sonnet-5": 2.0,
    "claude-sonnet-4-6": 2.0,
    "gemini-3.1-pro": 2.0,
}
MAX_ZERO_RATIO = 0.3

CHAINS = {  # task -> (zero_spend chain, quality chain)
    "topic_discovery":    (["deepseek-v4-flash", "mimo-v2.6-flash", "minimax-m3.1-flash"], ["deepseek-v4-pro", "claude-sonnet-5", "mimo-v2.6-pro"]),
    "claim_extraction":   (["deepseek-v4-flash", "deepseek-v4.1-flash-1017", "mimo-v2.6-flash"], ["deepseek-v4-pro", "claude-haiku-4-5"]),
    "claim_verification": (["mimo-v2.6-pro", "deepseek-v4.1-flash", "mimo-v2.5-pro"], ["claude-sonnet-5", "deepseek-v4-pro"]),
    "script_outline":     (["deepseek-v4.1-flash", "mimo-v2.6-pro", "deepseek-v4-flash"], ["claude-sonnet-5", "deepseek-v4.1-flash"]),
    "script_draft":       (["deepseek-v4.1-flash", "mimo-v2.6-pro", "mimo-v2.5-pro", "deepseek-v4.1-flash-1017", "minimax-m3.1-flash"], ["claude-sonnet-5", "claude-sonnet-4-6"]),
    "scene_json":         (["deepseek-v4.1-flash", "mimo-v2.6-pro", "deepseek-v4-flash", "mimo-v2.6-flash"], ["claude-sonnet-5", "claude-sonnet-4-6"]),
    "director_plan":      (["deepseek-v4.1-flash", "mimo-v2.6-pro", "deepseek-v4-flash", "mimo-v2.6-flash"], ["claude-sonnet-5", "claude-sonnet-4-6"]),
    "director_code":      (["deepseek-v4.1-flash", "mimo-v2.6-pro", "deepseek-v4-flash", "mimo-v2.6-flash"], ["claude-sonnet-5", "claude-sonnet-4-6"]),
    "style_dna_vision":   (["nemotron-3.5-super-vl"], ["nemotron-3.5-super-vl", "gemini-3.8-flash"]),
    "visual_qc_vision":   (["nemotron-3.5-super-vl"], ["nemotron-3.5-super-vl", "gemini-3.8-flash"]),
    "seo_packaging":      (["deepseek-v4-flash", "mimo-v2.6-flash", "minimax-m3.1-flash"], ["mimo-v2.6-pro", "claude-sonnet-5"]),
    "translation":        (["deepseek-v4.1-flash", "mimo-v2.6-pro", "mimo-v2.5-pro"], ["claude-sonnet-5", "deepseek-v4.1-flash"]),
    "code_repair":        (["deepseek-v4.1-flash", "mimo-v2.6-pro"], ["claude-sonnet-5", "claude-sonnet-4-6"]),
}

TASK_MAX_TOKENS = {
    "script_draft": 12000,
    "scene_json": 12000,
    "director_plan": 8192,
    "director_code": 16000,
    "translation": 12000,
    "claim_extraction": 8192,
    "claim_verification": 8192,
}

DEFAULT_RELAY_BASE_URL = "https://api.relaymodels.com/v1"
GEMINI_FREE_MODELS = ("gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-3.8-flash", "gemini-3.5-flash-lite")
LLM_TIMEOUT = (15, 120)
MODELS_TIMEOUT = (10, 30)


def _ts_log(msg: str) -> None:
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%H:%M:%S")
    print(f"[{ts}Z] {msg}", flush=True)


class RouterError(Exception):
    pass


@dataclass
class Attempt:
    model: str
    ratio: float


def extract_json(raw_text: str):
    """Parse JSON object or array from raw LLM output, stripping fences and surrounding prose."""
    if isinstance(raw_text, (dict, list)):
        return raw_text
    txt = str(raw_text or "").strip()

    # Extract fenced code block if present anywhere in response
    fence_match = re.search(r"```(?:json|JSON)?\s*([\s\S]*?)\s*```", txt)
    candidates = [txt]
    if fence_match:
        candidates.insert(0, fence_match.group(1).strip())
    elif txt.startswith("```"):
        stripped = re.sub(r"^```[a-zA-Z0-9_-]*\s*", "", txt)
        stripped = re.sub(r"\s*```$", "", stripped)
        candidates.insert(0, stripped.strip())

    decoder = json.JSONDecoder()
    for cand in candidates:
        try:
            return json.loads(cand)
        except Exception:
            pass
        for i, ch in enumerate(cand):
            if ch in "{[":
                try:
                    obj, _ = decoder.raw_decode(cand, i)
                    return obj
                except Exception:
                    continue
        for open_ch, close_ch in (("{", "}"), ("[", "]")):
            idx = cand.find(open_ch)
            end = cand.rfind(close_ch)
            if idx != -1 and end > idx:
                try:
                    return json.loads(cand[idx : end + 1])
                except Exception:
                    continue
    raise ValueError(f"Could not parse JSON from model response: {txt[:220]}")


def _canonical_model_key(model_id: str) -> str:
    """Resolve vendor-prefixed model IDs (e.g. vendor/model-id) to known RATIO keys if matched by suffix."""
    if model_id in RATIO:
        return model_id
    for sep in ("/", ":"):
        if sep in model_id:
            tail = model_id.rsplit(sep, 1)[-1]
            if tail in RATIO:
                return tail
    return model_id


def _ratio_for(model_id: str) -> float:
    return RATIO.get(_canonical_model_key(model_id), RATIO.get(model_id, 0.0))


def _match_live_model(target: str, live_ids: list[str]) -> str | None:
    """Match a configured model ID to a live /v1/models ID (exact first, then / or : suffix)."""
    if target in live_ids:
        return target
    suffixes = (f"/{target}", f":{target}")
    for lid in live_ids:
        if lid.endswith(suffixes):
            return lid
    return None


def call_gemini_free(
    prompt: str | list[dict],
    *,
    temperature: float = 0.25,
    max_tokens: int = 8192,
    timeout=LLM_TIMEOUT,
) -> tuple[str, str] | None:
    """Free Google AI Studio REST overflow fallback (ratio 0.0) when Relay chains are exhausted."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None

    sys_parts: list[str] = []
    user_parts: list[dict] = []
    if isinstance(prompt, list):
        for m in prompt:
            role = m.get("role", "user")
            content = m.get("content")
            if role == "system" and isinstance(content, str):
                sys_parts.append(content)
            elif isinstance(content, str):
                user_parts.append({"text": content})
    else:
        user_parts.append({"text": str(prompt)})

    for model in GEMINI_FREE_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        body: dict = {
            "contents": [{"role": "user", "parts": user_parts}],
            "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens},
        }
        if sys_parts:
            body["systemInstruction"] = {"parts": [{"text": "\n".join(sys_parts)}]}
        t0 = time.monotonic()
        try:
            r = requests.post(url, json=body, timeout=timeout)
            elapsed = time.monotonic() - t0
            if r.status_code != 200:
                _ts_log(f"llm overflow gemini:{model} HTTP {r.status_code} ({elapsed:.1f}s)")
                continue
            data = r.json()
            parts = (((data.get("candidates") or [{}])[0].get("content") or {}).get("parts") or [])
            txt = "".join(str(p.get("text") or "") for p in parts if isinstance(p, dict)).strip()
            if txt:
                _ts_log(f"llm overflow gemini:{model} ok ({elapsed:.1f}s, {len(txt)} chars)")
                return f"gemini-free:{model}", txt
        except Exception as e:
            elapsed = time.monotonic() - t0
            _ts_log(f"llm overflow gemini:{model} error ({elapsed:.1f}s): {str(e)[:120]}")
    return None


class RelayClient:
    """OpenAI-compatible HTTP client for RelayModels with live /v1/models discovery and dead-model cache."""

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout=LLM_TIMEOUT,
        temperature: float = 0.25,
        max_tokens: int = 8192,
    ):
        self._api_key = api_key
        self._base_url = base_url
        self.timeout = timeout
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._live_models: list[str] | None = None
        self._dead_models: set[str] = set()

    @property
    def api_key(self) -> str:
        return (self._api_key if self._api_key is not None else (os.getenv("RELAY_API_KEY") or os.getenv("RELAY_KEY") or "")).strip()

    @property
    def base_url(self) -> str:
        raw = self._base_url if self._base_url is not None else os.getenv("RELAY_BASE_URL", DEFAULT_RELAY_BASE_URL)
        return (raw or DEFAULT_RELAY_BASE_URL).strip().rstrip("/")

    def _is_dead(self, model_id: str) -> bool:
        return model_id in self._dead_models or _canonical_model_key(model_id) in self._dead_models

    def _mark_dead(self, model_id: str, reason: str) -> None:
        self._dead_models.add(model_id)
        self._dead_models.add(_canonical_model_key(model_id))
        _ts_log(f"llm marking model dead for run: {model_id} ({reason})")

    def list_models(self, *, force: bool = False) -> list[str]:
        """Fetch and cache live model IDs from GET {base_url}/models once per run."""
        if self._live_models is not None and not force:
            return self._live_models
        key = self.api_key
        if not key:
            return []
        try:
            r = requests.get(
                f"{self.base_url}/models",
                headers={"Authorization": f"Bearer {key}"},
                timeout=MODELS_TIMEOUT,
            )
            if r.status_code != 200:
                _ts_log(f"Relay /v1/models returned HTTP {r.status_code}")
                self._live_models = []
                return self._live_models
            data = r.json()
            items = data.get("data") if isinstance(data, dict) else (data if isinstance(data, list) else [])
            ids = [str(m.get("id") or m) for m in (items or []) if (isinstance(m, dict) and m.get("id")) or isinstance(m, str)]
            self._live_models = ids
            if ids:
                _ts_log(f"Relay /v1/models ({len(ids)} total, first 30): {ids[:30]}")
            return self._live_models
        except Exception as e:
            _ts_log(f"Relay /v1/models lookup failed: {str(e)[:160]}")
            self._live_models = []
            return self._live_models

    def resolve_chain(self, chain: list[str], *, mode: str, exclude_models: set[str] | None = None, task: str = "") -> list[str]:
        """Match configured chain IDs against live /v1/models, skipping dead models."""
        live = self.list_models()
        excluded = set(exclude_models or ())
        if not live:
            return [m for m in chain if not self._is_dead(m)]

        resolved: list[str] = []
        for m in chain:
            hit = _match_live_model(m, live)
            if hit and not self._is_dead(hit) and hit not in excluded and _canonical_model_key(hit) not in excluded and hit not in resolved:
                if mode == "zero_spend" and _ratio_for(hit) > MAX_ZERO_RATIO:
                    continue
                resolved.append(hit)

        if resolved:
            return resolved

        if task.endswith("_vision"):
            return []

        eligible: list[tuple[float, str]] = []
        for lid in live:
            if self._is_dead(lid):
                continue
            canon = _canonical_model_key(lid)
            if canon not in RATIO:
                continue
            if lid in excluded or canon in excluded:
                continue
            r = RATIO[canon]
            if mode == "zero_spend" and r > MAX_ZERO_RATIO:
                continue
            eligible.append((r, lid))
        eligible.sort(key=lambda item: (item[0], item[1]))
        return [lid for _, lid in eligible]

    def __call__(self, model: str, prompt: str | list[dict], *, expect_json: bool = False, max_tokens: int | None = None) -> str:
        key = self.api_key
        if not key:
            raise RouterError("RELAY_API_KEY is not configured")
        if self._is_dead(model):
            raise RouterError(f"Model {model} marked dead earlier in run")

        messages = prompt if isinstance(prompt, list) else [{"role": "user", "content": prompt}]
        payload: dict = {
            "model": model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": max_tokens or self.max_tokens,
        }
        if expect_json:
            payload["response_format"] = {"type": "json_object"}

        headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
        for _ in range(3):
            r = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=self.timeout,
            )
            if r.status_code in (400, 404, 422):
                low = (r.text or "").lower()
                if any(tok in low for tok in ("unknown model", "model_not_found", "not been priced", "does not exist")):
                    self._mark_dead(model, r.text[:120].strip())
                    raise RouterError(f"Relay HTTP {r.status_code} for {model}: {r.text[:240]}")
                if "response_format" in payload:
                    payload.pop("response_format", None)
                    continue
                if "max_tokens" in payload:
                    if int(payload["max_tokens"]) > 8192:
                        payload["max_tokens"] = 8192
                    else:
                        payload.pop("max_tokens", None)
                    continue
            if r.status_code >= 400:
                raise RouterError(f"Relay HTTP {r.status_code} for {model}: {r.text[:240]}")
            data = r.json()
            txt = str(data["choices"][0]["message"]["content"] or "").strip()
            if not txt:
                raise RouterError(f"Empty response content from {model}")
            return txt
        raise RouterError(f"Relay call failed for {model}")


def _eval_validator(validate, output: str) -> tuple[bool, str]:
    """Support bool, (bool, reason), or ValueError-raising validators uniformly."""
    try:
        res = validate(output)
    except ValueError as exc:
        return False, str(exc) or "validation_error"
    if isinstance(res, tuple):
        ok, reason = res[0], res[1]
        return bool(ok), str(reason or "validation_failed")
    return bool(res), "validation_failed"


class LLMRouter:
    def __init__(self, mode="zero_spend", call=None, max_attempts=3):
        if mode not in ("zero_spend", "quality"):
            raise RouterError(f"bad mode {mode}")
        self.mode = mode
        self._injected_call = call is not None
        self.call = call if call is not None else RelayClient()
        self.max_attempts = max_attempts
        self.spent_ratio = 0.0

    def chain(self, task, exclude_models=None):
        if task not in CHAINS:
            raise RouterError(f"unknown task {task}")
        raw_excluded = set(exclude_models or ())
        excluded = raw_excluded | {_canonical_model_key(m) for m in raw_excluded}
        z, q = CHAINS[task]
        chain = list(z) if self.mode == "zero_spend" else list(q) + [m for m in z if m not in q]
        chain = [m for m in chain if m not in excluded]
        for m in chain:
            if m not in RATIO:
                raise RouterError(f"unpriced model {m}")
            if self.mode == "zero_spend" and RATIO[m] > MAX_ZERO_RATIO:
                raise RouterError(f"{m} too costly for zero_spend")
        if not chain:
            raise RouterError(f"no eligible models left for {task} (excluded={sorted(excluded)})")
        return chain

    def run(self, task, prompt, validate=lambda r: True, exclude_models=None):
        base_chain = self.chain(task, exclude_models=exclude_models)
        excluded = set(exclude_models or ())
        max_tokens = TASK_MAX_TOKENS.get(task, 8192)
        if isinstance(self.call, RelayClient):
            effective_chain = self.call.resolve_chain(base_chain, mode=self.mode, exclude_models=excluded, task=task)
        else:
            effective_chain = base_chain

        errors = []
        for idx, model in enumerate(effective_chain[: self.max_attempts], start=1):
            t0 = time.monotonic()
            _ts_log(f"llm task={task} model={model} attempt={idx} start")
            try:
                if isinstance(self.call, RelayClient):
                    out = self.call(model, prompt, max_tokens=max_tokens)
                else:
                    out = self.call(model, prompt)
                elapsed = time.monotonic() - t0
                ok, reason = _eval_validator(validate, out)
                if ok:
                    self.spent_ratio += _ratio_for(model)
                    _ts_log(f"llm task={task} model={model} attempt={idx} ok ({elapsed:.1f}s)")
                    return {"model": model, "output": out, "attempts": len(errors) + 1}
                _ts_log(f"llm task={task} model={model} attempt={idx} validation_failed ({elapsed:.1f}s): {reason}")
                errors.append((model, f"validation_failed:{reason}"))
            except Exception as e:
                elapsed = time.monotonic() - t0
                _ts_log(f"llm task={task} model={model} attempt={idx} error ({elapsed:.1f}s): {str(e)[:160]}")
                errors.append((model, repr(e)))

        if not self._injected_call and not task.endswith("_vision"):
            t0 = time.monotonic()
            _ts_log(f"llm task={task} trying gemini-free overflow (max_tokens={max_tokens})")
            gem = call_gemini_free(prompt, max_tokens=max_tokens)
            if gem is not None:
                gem_model, gem_out = gem
                elapsed = time.monotonic() - t0
                try:
                    ok, reason = _eval_validator(validate, gem_out)
                    if ok:
                        _ts_log(f"llm task={task} model={gem_model} ok ({elapsed:.1f}s)")
                        return {"model": gem_model, "output": gem_out, "attempts": len(errors) + 1}
                    _ts_log(f"llm task={task} model={gem_model} validation_failed ({elapsed:.1f}s): {reason}")
                    errors.append((gem_model, f"validation_failed:{reason}"))
                except Exception as e:
                    _ts_log(f"llm task={task} model={gem_model} error ({elapsed:.1f}s): {str(e)[:160]}")
                    errors.append((gem_model, repr(e)))

        raise RouterError(f"all models failed for {task}: {errors}")
