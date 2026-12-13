"""Task-to-model router with fallback chains. Modes: zero_spend | quality.
Costs are Relay ratios (x multiplier). Zero-spend mode never selects a model above MAX_ZERO_RATIO."""
from dataclasses import dataclass
import json
import os
import re
import time
import requests

RATIO = {
    "hy4flash": 0.001, "nemotron-3.5-super-vl": 0.001, "mimo-v2.5": 0.05, "nemotron-3-ultra": 0.05,
    "nemotron-3.5-lightning": 0.05, "muse-spark-1.2": 0.05, "qwen3.7-plus": 0.1, "mimo-v2.6-flash": 0.1,
    "muse-ember": 0.1, "deepseek-v4-flash": 0.1, "deepseek-v4.1-flash-1017": 0.19, "qwen3.7-max": 0.2,
    "qwen3.8-max": 0.3, "mimo-v2.6-pro": 0.3, "deepseek-v4.1-flash": 0.3, "gpt-6-luna": 0.38,
    "deepseek-v4-pro": 0.6, "claude-haiku-4-5": 0.9, "gemini-3.8-flash": 1.0, "claude-sonnet-5": 2.0,
    "claude-sonnet-4-6": 2.0, "gemini-3.1-pro": 2.0, "gpt-4o-transcribe": 1.0,
}
MAX_ZERO_RATIO = 0.3

CHAINS = {  # task -> (zero_spend chain, quality chain)
    "topic_discovery":    (["hy4flash", "mimo-v2.5", "qwen3.7-plus"], ["qwen3.8-max", "deepseek-v4-pro", "claude-sonnet-5"]),
    "claim_extraction":   (["nemotron-3-ultra", "mimo-v2.5", "deepseek-v4-flash"], ["deepseek-v4-pro", "claude-haiku-4-5"]),
    "claim_verification": (["nemotron-3-ultra", "qwen3.7-max", "mimo-v2.6-pro"], ["claude-sonnet-5", "deepseek-v4-pro"]),
    "script_outline":     (["qwen3.7-max", "mimo-v2.6-pro", "deepseek-v4.1-flash"], ["claude-sonnet-5", "qwen3.8-max"]),
    "script_draft":       (["qwen3.8-max", "mimo-v2.6-pro", "deepseek-v4.1-flash"], ["claude-sonnet-5", "claude-sonnet-4-6"]),
    "scene_json":         (["qwen3.8-max", "mimo-v2.6-pro", "qwen3.7-max"], ["claude-sonnet-5", "claude-sonnet-4-6"]),
    "style_dna_vision":   (["nemotron-3.5-super-vl"], ["nemotron-3.5-super-vl", "gemini-3.8-flash"]),
    "visual_qc_vision":   (["nemotron-3.5-super-vl"], ["nemotron-3.5-super-vl", "gemini-3.8-flash"]),
    "seo_packaging":      (["mimo-v2.5", "qwen3.7-plus", "hy4flash"], ["qwen3.8-max", "claude-sonnet-5"]),
    "translation":        (["qwen3.7-max", "mimo-v2.6-pro", "deepseek-v4.1-flash"], ["claude-sonnet-5", "qwen3.8-max"]),
    "code_repair":        (["qwen3.8-max", "mimo-v2.6-pro"], ["claude-sonnet-5", "claude-sonnet-4-6"]),
}

DEFAULT_RELAY_BASE_URL = "https://api.relaymodels.com/v1"


class RouterError(Exception):
    pass


@dataclass
class Attempt:
    model: str
    ratio: float


def extract_json(raw_text: str):
    """Parse JSON object or array from raw LLM output, stripping markdown fences if present."""
    if isinstance(raw_text, (dict, list)):
        return raw_text
    txt = str(raw_text or "").strip()
    if txt.startswith("```"):
        txt = re.sub(r"^```[a-zA-Z0-9_-]*\s*", "", txt)
        txt = re.sub(r"\s*```$", "", txt)
    try:
        return json.loads(txt)
    except Exception:
        pass
    for open_ch, close_ch in (("{", "}"), ("[", "]")):
        idx = txt.find(open_ch)
        end = txt.rfind(close_ch)
        if idx != -1 and end > idx:
            try:
                return json.loads(txt[idx : end + 1])
            except Exception:
                continue
    raise ValueError(f"Could not parse JSON from model response: {txt[:220]}")


class RelayClient:
    """OpenAI-compatible HTTP client for RelayModels (https://api.relaymodels.com/v1)."""

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = 120.0,
        temperature: float = 0.25,
        max_tokens: int = 8192,
    ):
        self._api_key = api_key
        self._base_url = base_url
        self.timeout = timeout
        self.temperature = temperature
        self.max_tokens = max_tokens

    @property
    def api_key(self) -> str:
        return (self._api_key if self._api_key is not None else (os.getenv("RELAY_API_KEY") or os.getenv("RELAY_KEY") or "")).strip()

    @property
    def base_url(self) -> str:
        raw = self._base_url if self._base_url is not None else os.getenv("RELAY_BASE_URL", DEFAULT_RELAY_BASE_URL)
        return (raw or DEFAULT_RELAY_BASE_URL).strip().rstrip("/")

    def __call__(self, model: str, prompt: str | list[dict], *, expect_json: bool = False) -> str:
        key = self.api_key
        if not key:
            raise RouterError("RELAY_API_KEY is not configured")

        messages = prompt if isinstance(prompt, list) else [{"role": "user", "content": prompt}]
        payload: dict = {
            "model": model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
        if expect_json:
            payload["response_format"] = {"type": "json_object"}

        headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
        last_err: Exception | None = None
        for attempt in range(2):
            try:
                r = requests.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=self.timeout,
                )
                if r.status_code in (400, 422) and "response_format" in payload:
                    payload.pop("response_format", None)
                    continue
                if 400 <= r.status_code < 500 and r.status_code != 429:
                    raise RouterError(f"Relay HTTP {r.status_code} for {model}: {r.text[:240]}")
                r.raise_for_status()
                data = r.json()
                txt = str(data["choices"][0]["message"]["content"] or "").strip()
                if not txt:
                    raise RouterError(f"Empty response content from {model}")
                return txt
            except RouterError:
                raise
            except Exception as e:
                last_err = e
                if attempt == 0:
                    time.sleep(2.0)
        raise RouterError(f"Relay call failed for {model}: {last_err}")


class LLMRouter:
    def __init__(self, mode="zero_spend", call=None, max_attempts=3):
        if mode not in ("zero_spend", "quality"):
            raise RouterError(f"bad mode {mode}")
        self.mode = mode
        self.call = call if call is not None else RelayClient()
        self.max_attempts = max_attempts
        self.spent_ratio = 0.0

    def chain(self, task, exclude_models=None):
        if task not in CHAINS:
            raise RouterError(f"unknown task {task}")
        excluded = set(exclude_models or ())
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
        errors = []
        for model in self.chain(task, exclude_models=exclude_models)[: self.max_attempts]:
            try:
                out = self.call(model, prompt)
                if validate(out):
                    self.spent_ratio += RATIO[model]
                    return {"model": model, "output": out, "attempts": len(errors) + 1}
                errors.append((model, "validation_failed"))
            except Exception as e:
                errors.append((model, repr(e)))
        raise RouterError(f"all models failed for {task}: {errors}")
