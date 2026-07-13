import os
import json

CONFIG_FILE = os.path.join(os.path.dirname(__file__), "config.json")

DEFAULT_CONFIG = {
    "selected_provider": "auto",
    "providers": {
        "ollama": {"api_key": "", "base_url": "http://localhost:11434", "model": "llama3.2"},
        "groq": {"api_key": "", "model": "llama3-8b-8192"},
        "openai": {"api_key": "", "model": "gpt-4o"},
        "gemini": {"api_key": "", "model": "gemini-2.0-flash"},
        "anthropic": {"api_key": "", "model": "claude-sonnet-4-20250514"},
    }
}

def load_config():
    if not os.path.exists(CONFIG_FILE):
        save_config(DEFAULT_CONFIG)
        return dict(DEFAULT_CONFIG)
    with open(CONFIG_FILE, "r") as f:
        return json.load(f)

def save_config(config):
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=2)

def get_selected_provider():
    return load_config().get("selected_provider", "auto")

def set_selected_provider(provider):
    config = load_config()
    config["selected_provider"] = provider
    save_config(config)

def get_provider_config(provider_name):
    return load_config().get("providers", {}).get(provider_name, {})

def set_provider_config(provider_name, data):
    config = load_config()
    if "providers" not in config:
        config["providers"] = {}
    config["providers"][provider_name] = data
    save_config(config)
