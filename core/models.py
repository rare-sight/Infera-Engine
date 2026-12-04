import json
import os
from contextvars import ContextVar

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage
from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, ValidationError

DEFAULT_OPENROUTER_MODEL = "openai/gpt-oss-120b"
_openrouter_model: ContextVar[str] = ContextVar(
    "openrouter_model", default=DEFAULT_OPENROUTER_MODEL
)
_use_local_low_power: ContextVar[bool] = ContextVar("use_local_low_power", default=False)
_local_model: ContextVar[str] = ContextVar("local_model", default="qwen3:8b")


def configure_models(
    openrouter_model: str = DEFAULT_OPENROUTER_MODEL,
    use_local_low_power: bool = False,
    local_model: str = "qwen3:8b",
) -> None:
    """Configure model routing for the current Streamlit run."""
    _openrouter_model.set(openrouter_model)
    _use_local_low_power.set(use_local_low_power)
    _local_model.set(local_model)


def get_openrouter_llm() -> ChatOpenAI:
    """Return the OpenRouter model selected for the current run."""
    model = _openrouter_model.get()
    options = {
        "model": model,
        "temperature": 0.2,
        "api_key": os.getenv("OPENROUTER_API_KEY"),
        "base_url": "https://openrouter.ai/api/v1",
        "timeout": 120,
        "max_retries": 2,
    }
    if model.startswith("openai/gpt-oss-"):
        options["reasoning_effort"] = "low"
    return ChatOpenAI(**options)


def invoke_model(
    llm: BaseChatModel,
    prompt: str,
    max_output_tokens: int,
):
    """Invoke a remote or local model with its provider's output-token option."""
    token_option = "num_predict" if isinstance(llm, ChatOllama) else "max_tokens"
    return llm.bind(**{token_option: max_output_tokens}).invoke([HumanMessage(content=prompt)])


def invoke_structured_model(
    llm: BaseChatModel,
    schema: type[BaseModel],
    prompt: str,
    max_output_tokens: int,
):
    schema_json = json.dumps(schema.model_json_schema(), separators=(",", ":"))
    request = (
        f"{prompt}\n\nReturn exactly one JSON object matching this schema. "
        "Do not include Markdown or surrounding prose.\n"
        f"JSON schema: {schema_json}"
    )

    attempt_output_tokens = max_output_tokens
    for attempt in range(2):
        response = invoke_model(llm, request, attempt_output_tokens)
        content = response.content
        if isinstance(content, list):
            content = "".join(
                block.get("text", "") if isinstance(block, dict) else str(block)
                for block in content
            )

        try:
            text = str(content).strip()
            if text.startswith("```"):
                text = text.split("\n", 1)[-1]
                if text.endswith("```"):
                    text = text[:-3].strip()

            try:
                data = json.loads(text)
            except json.JSONDecodeError as parse_error:
                decoder = json.JSONDecoder()
                start = text.find("{")
                if start < 0:
                    raise ValueError(
                        "Model response did not contain a JSON object."
                    ) from parse_error
                if start == 0:
                    raise parse_error
                data, _ = decoder.raw_decode(text[start:])

            return schema.model_validate(data)
        except (json.JSONDecodeError, ValidationError, ValueError) as error:
            if attempt == 1:
                finish_reason = response.response_metadata.get("finish_reason")
                response_excerpt = str(content)[:500] or "<empty response>"
                raise ValueError(
                    f"{schema.__name__} response was not valid JSON matching its "
                    f"schema after 2 attempts. Last parse error: {error}. "
                    f"Finish reason: {finish_reason or 'unknown'}. "
                    f"Response excerpt: {response_excerpt}"
                ) from error

            request = (
                "The previous response was invalid"
                + (
                    " and was truncated at the output limit."
                    if response.response_metadata.get("finish_reason") == "length"
                    else "."
                )
                + " Return one complete valid JSON object matching the schema. "
                "Do not include Markdown or prose.\n"
                f"Validation error: {str(error)[:1000]}\n"
                f"Original task: {prompt[:1800]}\n"
                f"JSON schema: {schema_json}"
            )
            if response.response_metadata.get("finish_reason") == "length":
                attempt_output_tokens = max_output_tokens + 400

    raise RuntimeError("Structured response attempts ended unexpectedly.")


def get_low_power_llm():
    """Use Ollama for lower-cost stages only when the user enables it."""
    if not _use_local_low_power.get():
        return get_openrouter_llm()

    return ChatOllama(
        model=_local_model.get(),
        base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        temperature=0.3,
    )
