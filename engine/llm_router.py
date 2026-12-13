"""Task-to-model router with fallback chains. Modes: zero_spend | quality.
Costs are Relay ratios (x multiplier). Zero-spend mode never selects a model above MAX_ZERO_RATIO."""
from dataclasses import dataclass

RATIO = {
 "hy4flash":0.001,"nemotron-3.5-super-vl":0.001,"mimo-v2.5":0.05,"nemotron-3-ultra":0.05,
 "nemotron-3.5-lightning":0.05,"muse-spark-1.2":0.05,"qwen3.7-plus":0.1,"mimo-v2.6-flash":0.1,
 "muse-ember":0.1,"deepseek-v4-flash":0.1,"deepseek-v4.1-flash-1017":0.19,"qwen3.7-max":0.2,
 "qwen3.8-max":0.3,"mimo-v2.6-pro":0.3,"deepseek-v4.1-flash":0.3,"gpt-6-luna":0.38,
 "deepseek-v4-pro":0.6,"claude-haiku-4-5":0.9,"gemini-3.8-flash":1.0,"claude-sonnet-5":2.0,
 "claude-sonnet-4-6":2.0,"gemini-3.1-pro":2.0,"gpt-4o-transcribe":1.0,
}
MAX_ZERO_RATIO = 0.3

CHAINS = {  # task -> (zero_spend chain, quality chain)
 "topic_discovery":   (["hy4flash","mimo-v2.5","qwen3.7-plus"], ["qwen3.8-max","deepseek-v4-pro","claude-sonnet-5"]),
 "claim_extraction":  (["nemotron-3-ultra","mimo-v2.5","deepseek-v4-flash"], ["deepseek-v4-pro","claude-haiku-4-5"]),
 "claim_verification":(["nemotron-3-ultra","qwen3.7-max","mimo-v2.6-pro"], ["claude-sonnet-5","deepseek-v4-pro"]),
 "script_outline":    (["qwen3.7-max","mimo-v2.6-pro","deepseek-v4.1-flash"], ["claude-sonnet-5","qwen3.8-max"]),
 "script_draft":      (["qwen3.8-max","mimo-v2.6-pro","deepseek-v4.1-flash"], ["claude-sonnet-5","claude-sonnet-4-6"]),
 "scene_json":        (["qwen3.8-max","mimo-v2.6-pro","qwen3.7-max"], ["claude-sonnet-5","claude-sonnet-4-6"]),
 "style_dna_vision":  (["nemotron-3.5-super-vl"], ["nemotron-3.5-super-vl","gemini-3.8-flash"]),
 "visual_qc_vision":  (["nemotron-3.5-super-vl"], ["nemotron-3.5-super-vl","gemini-3.8-flash"]),
 "seo_packaging":     (["mimo-v2.5","qwen3.7-plus","hy4flash"], ["qwen3.8-max","claude-sonnet-5"]),
 "translation":       (["qwen3.7-max","mimo-v2.6-pro","deepseek-v4.1-flash"], ["claude-sonnet-5","qwen3.8-max"]),
 "code_repair":       (["qwen3.8-max","mimo-v2.6-pro"], ["claude-sonnet-5","claude-sonnet-4-6"]),
}

class RouterError(Exception): pass

@dataclass
class Attempt:
    model: str
    ratio: float

class LLMRouter:
    def __init__(self, mode="zero_spend", call=None, max_attempts=3):
        if mode not in ("zero_spend","quality"): raise RouterError(f"bad mode {mode}")
        self.mode, self.call, self.max_attempts = mode, call, max_attempts
        self.spent_ratio = 0.0
    def chain(self, task):
        if task not in CHAINS: raise RouterError(f"unknown task {task}")
        z, q = CHAINS[task]
        chain = list(z) if self.mode=="zero_spend" else list(q)+[m for m in z if m not in q]
        for m in chain:
            if m not in RATIO: raise RouterError(f"unpriced model {m}")
            if self.mode=="zero_spend" and RATIO[m] > MAX_ZERO_RATIO: raise RouterError(f"{m} too costly for zero_spend")
        return chain
    def run(self, task, prompt, validate=lambda r: True):
        errors = []
        for model in self.chain(task)[: self.max_attempts]:
            try:
                out = self.call(model, prompt)
                if validate(out):
                    self.spent_ratio += RATIO[model]
                    return {"model": model, "output": out, "attempts": len(errors)+1}
                errors.append((model, "validation_failed"))
            except Exception as e:
                errors.append((model, repr(e)))
        raise RouterError(f"all models failed for {task}: {errors}")
