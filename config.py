"""Model and connection settings. Secrets are read from the environment."""

import os

from dotenv import load_dotenv

load_dotenv()

MODEL_IDS = {
    "llama": os.getenv("LLAMA_MODEL_ID", "meta-llama/llama-4-maverick-17b-128e-instruct-fp8"),
    "granite": os.getenv("GRANITE_MODEL_ID", "ibm/granite-4-h-small"),
    "mistral": os.getenv("MISTRAL_MODEL_ID", "mistralai/mistral-small-3-1-24b-instruct-2503"),
}
WATSONX_URL = os.getenv("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
WATSONX_PROJECT_ID = os.getenv("WATSONX_PROJECT_ID", "")
CHAT_PARAMS = {"max_tokens": 512, "temperature": 0}
DEMO_MODE = os.getenv("DEMO_MODE", "").lower() in {"1", "true", "yes"}
