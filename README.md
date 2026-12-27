# GenAI Customer Assistant (using LangChain, Flask and watsonx.ai)

A small web application for drafting customer support replies. Choose Llama, Granite, or Mistral, submit a customer message, and review the structured response and recommended next step.

## What's included

| Feature | What it does | Files |
| --- | --- | --- |
| Flask web app | Serves the interface and accepts JSON requests at `/generate`. | [app.py](app.py) |
| Model configuration | Keeps model IDs, endpoint settings and generation parameters together. | [config.py](config.py) |
| watsonx.ai integration | Initializes the selected `ChatWatsonx` model when needed. | [model.py](model.py) |
| Prompt templates | Uses system and user messages with model-specific guidance and JSON format instructions. | [model.py](model.py) |
| Structured output | Parses JSON and validates the summary, sentiment, reply and next step with Pydantic. | [model.py](model.py) |
| Model comparison | Runs the same message through each configured model from the command line. | [llm_test.py](llm_test.py) |
| Web interface | Provides model selection, request history, loading feedback and response cards. | [templates](templates), [static](static) |
| Offline checks | Tests the Flask routes, prompt chain and response schema without API credentials. | [tests](tests) |

## Architecture

![Browser request flows through Flask, LangChain, watsonx.ai and JSON validation](docs/workflow.svg)

1. The browser sends a message and model name to `POST /generate`.
2. Flask validates the request and selects the configured model.
3. LangChain formats the system and user messages, including the JSON schema instructions.
4. The selected watsonx.ai chat model generates a response.
5. `JsonOutputParser` parses the response. Pydantic validates the fields and sentiment range.
6. Flask returns the result and elapsed time to the browser.

The chat models receive native system and user roles through `ChatPromptTemplate`. The provider handles each model's chat formatting. Each request is independent and the displayed history stays in the current browser page.

## Run locally

Use Python 3.11 or newer. From the project directory, create and activate a virtual environment and install the dependencies.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

### Try the interface without credentials

Set `DEMO_MODE=1` in `.env`, then run

```bash
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). Demo mode returns a labeled, fixed local response and does not call IBM models.

### Connect to watsonx.ai

Set `DEMO_MODE=0` in `.env` and supply your own values for `WATSONX_API_KEY`, `WATSONX_PROJECT_ID`, and `WATSONX_URL`. Keep `.env` private. The example endpoint is for US South. Use the URL for your provisioned region and a project you can access.

Model availability varies by region and account. You can override `LLAMA_MODEL_ID`, `GRANITE_MODEL_ID`, and `MISTRAL_MODEL_ID` in `.env` with IDs available to your project.

```bash
python app.py
```

Live requests send the customer message to IBM watsonx.ai and may incur usage charges. Avoid entering sensitive customer data without appropriate authorization.

## Example request

```bash
curl -X POST http://127.0.0.1:5000/generate \
  -H 'Content-Type: application/json' \
  -d '{"model":"granite","message":"My delivery is late. Can you help?"}'
```

An illustrative response contains

```json
{
  "summary": "The customer reports a late delivery.",
  "sentiment": 30,
  "response": "I can help you check the delivery status.",
  "next_step": "Look up the order and confirm the latest tracking update.",
  "model": "granite",
  "duration": 1.2
}
```

Sentiment ranges from 0 to 100 and is a model estimate. The suggested next step is for a human representative to review.

## Compare models

```bash
python llm_test.py --message "What is the capital of Canada? Share one fact."
```

This calls each configured model separately and prints its validated response and elapsed time. The command exits with a nonzero status if any model fails.

## Tests

```bash
python -m unittest discover -s tests -v
```

The tests use a scripted model and Flask's test client. They run without network access or credentials.

## Project scope

The app drafts responses and recommendations. It does not access customer accounts, change orders or perform support actions. The Flask server is intended for local development. A public deployment needs authentication, rate limiting, secure secret management and a production server.

## References

- [LangChain ChatWatsonx integration](https://docs.langchain.com/oss/python/integrations/chat/ibm_watsonx)
- [LangChain prompt templates](https://docs.langchain.com/oss/python/langchain/overview)
- [LangChain JsonOutputParser](https://reference.langchain.com/python/langchain-core/output_parsers/json/JsonOutputParser)
- [IBM watsonx.ai Python SDK](https://ibm.github.io/ibm-watsonx-ai/)
