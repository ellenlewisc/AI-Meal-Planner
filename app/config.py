from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    ollama_host: str = "http://localhost:11434"
    chat_model: str = "llama3.2:3b"
    embed_model: str = "nomic-embed-text"

    chroma_host: str = "localhost"
    chroma_port: int = 8001
    collection_name: str = "recipes"

    top_k: int = 4


settings = Settings()
