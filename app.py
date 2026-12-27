"""Flask interface for the conversational AI assistant."""

import logging
import time

from flask import Flask, jsonify, render_template, request
from langchain_core.exceptions import OutputParserException
from pydantic import ValidationError

import config
from model import generate_response

logger = logging.getLogger(__name__)


def create_app(response_service=generate_response) -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 256 * 1024

    @app.get("/")
    def index():
        return render_template("index.html", demo_mode=config.DEMO_MODE)

    @app.post("/generate")
    def generate():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(error="Send a JSON object with message and model."), 400
        message = data.get("message")
        model_name = data.get("model")
        if not isinstance(message, str) or not message.strip() or len(message) > 4000:
            return jsonify(error="Enter a message of up to 4,000 characters."), 400
        if not isinstance(model_name, str) or model_name not in config.MODEL_IDS:
            return jsonify(error="Select Llama, Granite, or Mistral."), 400
        history = data.get("history", [])
        if not isinstance(history, list) or len(history) > 12:
            return jsonify(error="Invalid conversation history."), 400
        for index, turn in enumerate(history):
            expected_role = "user" if index % 2 == 0 else "assistant"
            if (not isinstance(turn, dict) or turn.get("role") != expected_role
                    or not isinstance(turn.get("content"), str)
                    or not turn["content"].strip() or len(turn["content"]) > 4000):
                return jsonify(error="Invalid conversation history."), 400
        if len(history) % 2:
            return jsonify(error="Invalid conversation history."), 400

        started = time.perf_counter()
        try:
            result = response_service(model_name, message.strip(), history)
        except (OutputParserException, ValidationError):
            logger.warning("Model response did not match the output schema.")
            return jsonify(error="The model returned an invalid response. Try again."), 502
        except Exception as error:
            logger.error("Model request failed (%s).", type(error).__name__)
            return jsonify(error="Could not reach the model. Check your watsonx configuration."), 503
        return jsonify(**result, model=model_name, duration=round(time.perf_counter() - started, 3))

    @app.errorhandler(413)
    def too_large(_error):
        return jsonify(error="Request is too large."), 413

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
