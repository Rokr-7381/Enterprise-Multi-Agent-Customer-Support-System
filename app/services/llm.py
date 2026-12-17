from functools import lru_cache
from langchain_openai import AzureChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from app.config import settings

@lru_cache(maxsize=1)
def chat_model():
    if not settings.azure_openai_api_key or not settings.azure_openai_endpoint:
        raise ValueError("Set AZURE_OPENAI_API_KEY and AZURE_OPENAI_ENDPOINT in .env")
    return AzureChatOpenAI(
        azure_deployment=settings.azure_openai_chat_deployment,
        model=settings.azure_openai_chat_deployment,
        azure_endpoint=settings.azure_openai_endpoint,
        api_key=settings.azure_openai_api_key,
        api_version=settings.azure_openai_api_version,
        disabled_params={"max_tokens": None},
    )

def respond(system, question):
    output = chat_model().invoke([SystemMessage(content=system), HumanMessage(content=question)])
    content = getattr(output, 'content', output)
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(x.get('text', '') for x in content if isinstance(x, dict)).strip()
    return str(content)
    