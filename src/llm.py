"""Tiny LLM client that uses only the standard library.

Providers:
  groq    free tier, OpenAI-compatible endpoint (needs GROQ_API_KEY)
  ollama  local model through Ollama (no key; run `ollama pull <model>` first)
  custom  any OpenAI-compatible endpoint: set LLM_BASE_URL, LLM_MODEL, LLM_API_KEY
  mock    offline stub, only for testing the pipeline
"""
import json
import os
import pathlib
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent

PRESETS = {
    "groq": {
        "base_url": "https://api.groq.com/openai/v1",
        "model": "openai/gpt-oss-120b",
        "key_env": "GROQ_API_KEY",
    },
    "ollama": {
        "base_url": "http://localhost:11434/v1",
        "model": "llama3.1:8b",
        "key_env": None,
    },
}

MOCK_RESPONSE = json.dumps(
    {
        "conflicting_claim": "MOCK claim",
        "conflict_type": "methodological_disagreement",
        "explanation": "MOCK explanation used only to test the pipeline.",
    }
)


def load_env():
    """Read KEY=value lines from .env (no extra dependency needed)."""
    env_file = ROOT / ".env"
    if not env_file.exists():
        return
    for line in env_file.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def model_name(provider, model=None):
    """Name of the model that will be used (does not need an API key)."""
    load_env()
    if provider == "mock":
        return "mock"
    if provider == "custom":
        return model or os.environ.get("LLM_MODEL", "custom")
    return model or PRESETS[provider]["model"]


def _config(provider, model):
    load_env()
    if provider == "custom":
        base = os.environ.get("LLM_BASE_URL")
        name = model_name(provider, model)
        if not base or name == "custom":
            raise SystemExit("The custom provider needs LLM_BASE_URL and LLM_MODEL.")
        return base, name, os.environ.get("LLM_API_KEY")
    if provider not in PRESETS:
        raise SystemExit(f"Unknown provider: {provider}")
    preset = PRESETS[provider]
    key = os.environ.get(preset["key_env"]) if preset["key_env"] else None
    if preset["key_env"] and not key:
        raise SystemExit(f"Set {preset['key_env']} in .env or in your environment.")
    return preset["base_url"], model_name(provider, model), key


def _retry_after(error):
    value = error.headers.get("retry-after")
    try:
        return float(value) if value else None
    except ValueError:
        return None


def complete(provider, prompt, model=None, max_attempts=6):
    """Send one prompt and return (response_text, model_name)."""
    if provider == "mock":
        return MOCK_RESPONSE, "mock"

    base, name, key = _config(provider, model)
    payload = {
        "model": name,
        "temperature": 0,
        "messages": [{"role": "user", "content": prompt}],
        "response_format": {"type": "json_object"},
    }
    headers = {"Content-Type": "application/json", "User-Agent": "conflict-detection/1.0"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    url = base.rstrip("/") + "/chat/completions"

    for attempt in range(max_attempts):
        request = urllib.request.Request(
            url, json.dumps(payload).encode(), headers, method="POST"
        )
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                data = json.loads(response.read().decode())
            return data["choices"][0]["message"]["content"], name
        except urllib.error.HTTPError as error:
            body = error.read().decode(errors="replace")
            if error.code == 400 and "response_format" in payload:
                payload.pop("response_format")  # this model has no JSON mode
                continue
            if error.code == 429 or error.code >= 500:
                wait = _retry_after(error) or min(60, 5 * 2**attempt)
                print(f"  HTTP {error.code}, retrying in {wait:.0f}s")
                time.sleep(wait)
                continue
            raise RuntimeError(f"HTTP {error.code}: {body[:500]}")
        except urllib.error.URLError as error:
            print(f"  network error ({error.reason}), retrying")
            time.sleep(5)
    raise RuntimeError("Gave up after repeated errors.")
