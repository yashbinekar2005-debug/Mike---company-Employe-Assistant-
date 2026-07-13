import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

# -------- Backend: Ollama (local, tried first) --------

class OllamaBackend:
    def __init__(self):
        self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
        self.model = os.getenv("OLLAMA_MODEL", "llama3.2")

    def available(self) -> bool:
        try:
            r = requests.get(f"{self.base_url}/api/tags", timeout=2)
            return r.status_code == 200
        except Exception:
            return False

    def generate(self, system, messages, max_tokens=1024):
        response = requests.post(
            f"{self.base_url}/api/chat",
            json={
                "model": self.model,
                "messages": [{"role": "system", "content": system}] + messages,
                "stream": False,
                "options": {"num_predict": max_tokens},
            },
            timeout=120,
        )
        response.raise_for_status()
        return response.json()["message"]["content"]

    def generate_json(self, system, messages, max_tokens=256):
        s = system + "\n\nRespond with ONLY valid JSON. No markdown fences, no preamble."
        raw = self.generate(s, messages, max_tokens)
        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[-1]
            raw = raw.rsplit("```", 1)[0]
        return json.loads(raw.strip())


# -------- Backend: Anthropic Claude --------

class AnthropicBackend:
    def __init__(self):
        import anthropic
        key = os.getenv("ANTHROPIC_API_KEY")
        self.client = anthropic.Anthropic(api_key=key) if key else None
        self.model = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")

    def available(self) -> bool:
        return self.client is not None

    def generate(self, system, messages, max_tokens=1024):
        response = self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            system=system,
            messages=messages,
        )
        return response.content[0].text

    def generate_json(self, system, messages, max_tokens=256):
        raw = self.generate(system, messages, max_tokens)
        return json.loads(raw)


# -------- Backend: Google Gemini --------

class GeminiBackend:
    def __init__(self):
        import google.genai as genai
        key = os.getenv("GEMINI_API_KEY")
        self.client = genai.Client(api_key=key) if key else None
        self.model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

    def available(self) -> bool:
        return self.client is not None

    def generate(self, system, messages, max_tokens=1024):
        prompt = system + "\n\n" + messages[-1]["content"]
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config={"max_output_tokens": max_tokens},
        )
        return response.text

    def generate_json(self, system, messages, max_tokens=256):
        s = system + "\n\nRespond with ONLY valid JSON. No markdown fences."
        prompt = s + "\n\n" + messages[-1]["content"]
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config={"max_output_tokens": max_tokens, "response_mime_type": "application/json"},
        )
        return json.loads(response.text)


# -------- Backend: OpenAI (ChatGPT) --------

class OpenAIBackend:
    def __init__(self, base_url=None, api_key_var="OPENAI_API_KEY", model_var="OPENAI_MODEL", default_model="gpt-4o"):
        import openai
        key = os.getenv(api_key_var)
        if not key:
            self.client = None
            return
        kwargs = {"api_key": key}
        if base_url:
            kwargs["base_url"] = base_url
        self.client = openai.OpenAI(**kwargs)
        self.model = os.getenv(model_var, default_model)

    def available(self) -> bool:
        return self.client is not None

    def generate(self, system, messages, max_tokens=1024):
        response = self.client.chat.completions.create(
            model=self.model,
            max_tokens=max_tokens,
            messages=[{"role": "system", "content": system}] + messages,
        )
        return response.choices[0].message.content

    def generate_json(self, system, messages, max_tokens=256):
        s = system + "\n\nRespond with ONLY valid JSON. No markdown fences."
        response = self.client.chat.completions.create(
            model=self.model,
            max_tokens=max_tokens,
            response_format={"type": "json_object"},
            messages=[{"role": "system", "content": s}] + messages,
        )
        return json.loads(response.choices[0].message.content)


# -------- Backend: xAI Grok (OpenAI-compatible) --------

class GrokBackend(OpenAIBackend):
    def __init__(self):
        super().__init__(
            base_url="https://api.x.ai/v1",
            api_key_var="GROK_API_KEY",
            model_var="GROK_MODEL",
            default_model="grok-2-latest",
        )


# -------- Backend: Groq (OpenAI-compatible) --------

class GroqBackend(OpenAIBackend):
    def __init__(self):
        super().__init__(
            base_url="https://api.groq.com/openai/v1",
            api_key_var="GROQ_API_KEY",
            model_var="GROQ_MODEL",
            default_model="llama3-8b-8192",
        )


# -------- Router with auto-fallback & dynamic config --------

class Router:
    """Tries providers in priority order: local first, then cloud. Supports dynamic reload."""

    def __init__(self):
        self.providers = []
        self._active_name = None
        self._load_providers()

    def _load_providers(self):
        self.providers = []

        try:
            from api_config import load_config, get_selected_provider, get_provider_config

            cfg = load_config()
            selected = get_selected_provider()

            provider_cfg = cfg.get("providers", {})

            env_map = {
                "groq": ("GROQ_API_KEY", "GROQ_MODEL"),
                "openai": ("OPENAI_API_KEY", "OPENAI_MODEL"),
                "gemini": ("GEMINI_API_KEY", "GEMINI_MODEL"),
                "anthropic": ("ANTHROPIC_API_KEY", "ANTHROPIC_MODEL"),
                "ollama": ("OLLAMA_BASE_URL", "OLLAMA_MODEL"),
            }

            for pname, (key_var, model_var) in env_map.items():
                pcfg = provider_cfg.get(pname, {})
                if pcfg.get("api_key"):
                    os.environ[key_var] = pcfg["api_key"]
                if pcfg.get("model"):
                    os.environ[model_var] = pcfg["model"]
                if pname == "ollama":
                    if pcfg.get("base_url"):
                        os.environ["OLLAMA_BASE_URL"] = pcfg["base_url"]

            candidates = [
                ("Ollama", OllamaBackend()),
                ("Anthropic", AnthropicBackend()),
                ("Gemini", GeminiBackend()),
                ("OpenAI", OpenAIBackend()),
                ("Grok", GrokBackend()),
                ("Groq", GroqBackend()),
            ]

            if selected and selected != "auto":
                for name, backend in candidates:
                    if name.lower() == selected.lower() and backend.available():
                        self.providers.append((name, backend))
                        print(f"LLM: {name} selected (forced)")
                        break
                if not self.providers:
                    print(f"WARNING: Selected provider '{selected}' not available.")
                return

            for name, backend in candidates:
                if backend.available():
                    self.providers.append((name, backend))
                    print(f"LLM: {name} available")

            if not self.providers:
                print("WARNING: No LLM providers configured. RAG queries will fail.")
        except ImportError:
            self._load_providers_fallback()

    def _load_providers_fallback(self):
        candidates = [
            ("Ollama", OllamaBackend()),
            ("Anthropic", AnthropicBackend()),
            ("Gemini", GeminiBackend()),
            ("OpenAI", OpenAIBackend()),
            ("Grok", GrokBackend()),
            ("Groq", GroqBackend()),
        ]
        for name, backend in candidates:
            if backend.available():
                self.providers.append((name, backend))
                print(f"LLM: {name} available")
        if not self.providers:
            print("WARNING: No LLM providers configured. RAG queries will fail.")

    def reload(self):
        self._load_providers()

    def _try_all(self, method, system, messages, max_tokens):
        errors = []
        for name, backend in self.providers:
            try:
                result = getattr(backend, method)(system, messages, max_tokens)
                if len(self.providers) > 1:
                    result = f"[{name}] {result}"
                return result
            except Exception as e:
                errors.append(f"{name}: {e}")
                continue
        raise RuntimeError(
            f"All LLM providers failed. Tried: {'; '.join(errors)}"
        )

    def generate(self, system, messages, max_tokens=1024):
        return self._try_all("generate", system, messages, max_tokens)

    def generate_json(self, system, messages, max_tokens=256):
        return self._try_all("generate_json", system, messages, max_tokens)


# Singleton instance
_router = None

def get_llm():
    global _router
    if _router is None:
        _router = Router()
    return _router

def reload_llm():
    global _router
    if _router is None:
        _router = Router()
    else:
        _router.reload()
    return _router
