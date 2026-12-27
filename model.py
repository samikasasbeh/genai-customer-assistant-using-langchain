"""LangChain prompts, watsonx model integration, and validated responses."""

from functools import lru_cache

from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnableLambda
from pydantic import BaseModel, ConfigDict, Field

import config


class AIResponse(BaseModel):
    """The response contract returned to the web application."""

    model_config = ConfigDict(extra="forbid")
    summary: str = Field(min_length=1, description="Brief summary of the user message")
    sentiment: int = Field(ge=0, le=100, description="Sentiment score from 0 to 100")
    response: str = Field(min_length=1, description="Helpful reply to the customer")
    next_step: str = Field(description="Optional suggested next action, or an empty string")


json_parser = JsonOutputParser(pydantic_object=AIResponse)

MODEL_GUIDANCE = {
    "llama": "Use clear, direct language.",
    "granite": "Be concise and practical.",
    "mistral": "Give a clear, helpful answer.",
}


def make_prompt(model_name: str) -> ChatPromptTemplate:
    """Use native chat roles so the provider can apply its model's chat format."""
    guidance = MODEL_GUIDANCE[model_name]
    return ChatPromptTemplate.from_messages([
        ("system", "You are a helpful AI assistant. Answer the user's questions and help "
         "with tasks. Do not invent facts or claim to have performed actions. "
         "Put your actual conversational answer in the response field. "
         "Use next_step for a useful suggestion when appropriate, otherwise an empty string. "
         + guidance + "\nReturn only JSON matching these instructions.\n{format_prompt}"),
        MessagesPlaceholder("history", optional=True),
        ("human", "{user_prompt}"),
    ]).partial(format_prompt=json_parser.get_format_instructions())


@lru_cache(maxsize=3)
def initialize_model(model_name: str):
    """Initialize only the selected model, using environment credentials."""
    from langchain_ibm import ChatWatsonx

    if not config.WATSONX_PROJECT_ID:
        raise RuntimeError("Set WATSONX_PROJECT_ID to connect to watsonx.ai.")
    return ChatWatsonx(
        model_id=config.MODEL_IDS[model_name],
        url=config.WATSONX_URL,
        project_id=config.WATSONX_PROJECT_ID,
        params=config.CHAT_PARAMS,
    )


def get_ai_response(model, model_name: str, user_prompt: str, history=None) -> dict:
    """Format the prompt, call the model, parse JSON, and validate the schema."""
    validate = RunnableLambda(lambda value: AIResponse.model_validate(value).model_dump())
    chain = make_prompt(model_name) | model | json_parser | validate
    return chain.invoke({"user_prompt": user_prompt, "history": history or []})


def generate_response(model_name: str, message: str, history=None) -> dict:
    """Generate a response using the selected model or an explicit local demo."""
    if config.DEMO_MODE:
        normalized = message.strip().lower().rstrip("!.?")
        if normalized in {"hello", "hi", "hey", "hello there"}:
            reply = "Hello! How can I assist you today?"
        elif normalized in {"how are you", "how you doing"}:
            reply = "I'm doing well, thanks for asking! How can I help you today?"
        elif "capital of canada" in normalized:
            reply = "Ottawa is the capital of Canada."
        else:
            reply = "This is a local demo. Connect watsonx.ai for a model-generated answer to your question."
        return AIResponse(
            summary=message[:140],
            sentiment=50,
            response=reply,
            next_step="",
        ).model_dump()
    return get_ai_response(initialize_model(model_name), model_name, message, history)
