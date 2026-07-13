import os
import logging
from dotenv import load_dotenv

load_dotenv()

from flask import Flask, render_template, request, jsonify, session
import api_config
from llm import get_llm, reload_llm
from rag import query_rag, classify_intent
from handlers import handle_leave_balance, handle_apply_leave, handle_salary_slip, handle_health_insurance_video

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dashboard-secret-key-change-in-production")

LLM_PROVIDER_LABELS = {
    "ollama": "Ollama",
    "anthropic": "Anthropic",
    "gemini": "Gemini",
    "openai": "OpenAI",
    "groq": "Groq",
    "grok": "Grok",
}

@app.route("/")
def index():
    return render_template("dashboard.html")

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json()
    message = data.get("message", "").strip()
    if not message:
        return jsonify({"error": "Message is required"}), 400

    try:
        intent = classify_intent(message)
        logger.info(f"Dashboard chat - intent: {intent}, message: {message}")

        provider_name = None

        if intent == "leave_balance":
            user_id = session.get("user_id", 123456789)
            response = handle_leave_balance(user_id)
        elif intent == "apply_leave":
            user_id = session.get("user_id", 123456789)
            response = handle_apply_leave(user_id, message)
        elif intent == "salary_slip":
            user_id = session.get("user_id", 123456789)
            msg, file_path = handle_salary_slip(user_id)
            response = msg
        elif intent == "health_insurance_video":
            user_id = session.get("user_id", 123456789)
            msg, file_path = handle_health_insurance_video(user_id)
            response = msg
        else:
            try:
                response = query_rag(message)
                if response.startswith("["):
                    idx = response.index("]")
                    provider_name = response[1:idx]
                    response = response[idx+1:].strip()
            except RuntimeError as e:
                if "LLM" in str(e):
                    return jsonify({"error": "No AI provider available. Configure an API key in Settings."}), 503
                raise

        return jsonify({"response": response, "provider": provider_name})

    except Exception as e:
        logger.error(f"Chat error: {e}", exc_info=True)
        return jsonify({"error": f"Error: {str(e)}"}), 500

@app.route("/api/config", methods=["GET", "POST"])
def config():
    if request.method == "GET":
        cfg = api_config.load_config()
        llm = get_llm()
        provider_list = [name for name, _ in llm.providers] if hasattr(llm, 'providers') else []
        status = {
            "available": len(provider_list) > 0,
            "active_provider": provider_list[0] if provider_list else None,
            "message": "Ready" if provider_list else "No LLM providers configured"
        }
        return jsonify({**cfg, "llm_status": status})

    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid JSON"}), 400

    try:
        selected = data.get("selected_provider", "auto")
        api_config.set_selected_provider(selected)

        providers = data.get("providers", {})
        for name, cfg in providers.items():
            existing = api_config.get_provider_config(name)
            merged = {**existing, **{k: v for k, v in cfg.items() if v}}
            api_config.set_provider_config(name, merged)

        reload_llm()
        llm = get_llm()
        provider_list = [name for name, _ in llm.providers] if hasattr(llm, 'providers') else []
        status = {
            "available": len(provider_list) > 0,
            "active_provider": provider_list[0] if provider_list else None,
            "message": "Ready" if provider_list else "No LLM providers configured"
        }

        return jsonify({"success": True, "llm_status": status})

    except Exception as e:
        logger.error(f"Config save error: {e}", exc_info=True)
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    from ingestion import build_index

    os.makedirs("data/pdfs", exist_ok=True)
    os.makedirs("data/media", exist_ok=True)
    os.makedirs("chroma_db", exist_ok=True)

    logger.info("Building RAG index...")
    try:
        build_index()
        logger.info("RAG index built successfully")
    except Exception as e:
        logger.warning(f"Could not build index: {e}. Make sure PDFs are in data/pdfs/")

    host = os.getenv("DASHBOARD_HOST", "127.0.0.1")
    port = int(os.getenv("DASHBOARD_PORT", 5001))
    logger.info(f"Dashboard running on http://{host}:{port}")
    app.run(host=host, port=port, debug=True)
