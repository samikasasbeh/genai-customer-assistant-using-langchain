# AI Assistant (using LangChain, Flask and watsonx.ai)

A conversational web assistant with a clean chat interface. Select Llama, Granite, or Mistral, ask a question, and continue the conversation with context. LangChain connects the Flask application to IBM watsonx.ai and validates structured model responses.

## Application screenshots

These screenshots were captured from the running application in local demo mode.

### Welcome screen

![AI Assistant welcome screen with model picker and message composer](docs/screenshots/welcome.png)

### Chat conversation

![AI Assistant conversation showing the user message, assistant reply, model label and clear chat control](docs/screenshots/conversation.png)

## What's included

| Feature | Description | Files |
| --- | --- | --- |
| Chat interface | Welcome screen, model picker, message composer, chat bubbles, timestamps and clear chat | [templates](templates), [static](static) |
| Flask API | Serves the interface and validates chat requests at `POST /generate` | [app.py](app.py) |
| Model configuration | Configurable Llama, Granite and Mistral IDs and watsonx.ai connection settings | [config.py](config.py) |
| LangChain integration | Chat prompts, conversation history, model initialization and JSON response validation | [model.py](model.py) |
| Model comparison | Runs the same prompt through each configured model | [llm_test.py](llm_test.py) |
| Offline tests | Checks request validation, prompt formatting and response validation | [tests](tests) |

## How it works

![Flow from browser to Flask, LangChain, watsonx.ai and JSON validation](docs/workflow.svg)

1. The browser sends the selected model, message and recent conversation history to `POST /generate`.
2. Flask validates the request and passes it to the response service.
3. LangChain formats the system and conversation messages with JSON format instructions.
4. The selected watsonx.ai chat model generates a response.
5. `JsonOutputParser` parses the output and Pydantic validates its structure.
6. The browser displays the assistant's reply, model name and elapsed time.

The structured response contains `summary`, `sentiment`, `response` and `next_step` for validation and comparison. The chat interface displays the `response` as the assistant's message. The browser retains up to six completed exchanges until the chat is cleared or the page is refreshed.

## Run locally

Use Python 3.11 or newer. From the project directory, create a virtual environment and install the dependencies.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

### Try the interface without credentials

Set `DEMO_MODE=1` in `.env`, then start the app.

```bash
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). Demo mode provides labeled local sample replies for greetings and the Canada capital example. Other messages explain that a live connection is needed. Demo mode makes no IBM API calls.

If port 5000 is already in use, start Flask on another port with `python -m flask --app app run --port 5010` and open [http://127.0.0.1:5010](http://127.0.0.1:5010).

### Connect to watsonx.ai

Set `DEMO_MODE=0` in `.env` and supply `WATSONX_API_KEY`, `WATSONX_PROJECT_ID` and `WATSONX_URL`. The example endpoint is for US South. Use the region and project available to your account. Keep `.env` private.

Model availability varies by region and account. Override `LLAMA_MODEL_ID`, `GRANITE_MODEL_ID` and `MISTRAL_MODEL_ID` in `.env` if needed.

```bash
python app.py
```

Live requests send the message and recent chat history to IBM watsonx.ai and may incur usage charges. Avoid entering sensitive information without appropriate authorization.

## API example

```bash
curl -X POST http://127.0.0.1:5000/generate \
  -H 'Content-Type: application/json' \
  -d '{"model":"granite","message":"What is the capital of Canada?","history":[]}'
```

The JSON response includes `response`, `summary`, `sentiment`, `next_step`, `model` and `duration` in seconds. History, when supplied, must alternate user and assistant messages and contain at most six completed exchanges.

## Compare models

```bash
python llm_test.py --message "What is the capital of Canada? Share one fact."
```

This calls each configured model separately and prints its validated response and elapsed time. With demo mode enabled, it uses local samples. The command exits with a nonzero status if any model fails.

## Tests

```bash
python -m unittest discover -s tests -v
```

Tests use a scripted model and Flask's test client. They require no API credentials or network access.

## Deployment notes

The included Flask server is for local development. A public deployment needs a production server, authentication, rate limiting, secure secret management and appropriate privacy controls.

## References

- [LangChain ChatWatsonx integration](https://docs.langchain.com/oss/python/integrations/chat/ibm_watsonx)
- [LangChain prompt templates](https://reference.langchain.com/python/langchain_core/prompts/chat/ChatPromptTemplate)
- [LangChain JsonOutputParser](https://reference.langchain.com/python/langchain-core/output_parsers/json/JsonOutputParser)
- [IBM watsonx.ai Python SDK](https://ibm.github.io/ibm-watsonx-ai/)
