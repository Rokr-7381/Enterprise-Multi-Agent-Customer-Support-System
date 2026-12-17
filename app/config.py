from app import tls  # noqa: F401  (must run before any SSL context or HTTP client is created)

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    azure_openai_api_key: str = ''
    azure_openai_endpoint: str = ''
    azure_openai_api_version: str = '2024-10-21'
    azure_openai_chat_deployment: str = 'gpt-5-mini'
    azure_openai_embed_deployment: str = 'text-embedding-3-small'
    pinecone_api_key:str = ''
    pinecone_index: str = "enterprise-multi-agent"
    pinecone_cloud: str= 'aws' 
    pinecone_region: str = "us-east-1"
    database_url: str = '' 
    rius_api_key: str = ''
    rius_service_name: str = 'enterprise-multi-agent'
    rius_capture_content: bool = False
    enable_nemo: bool = True
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')
    
settings = Settings()