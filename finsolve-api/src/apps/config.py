from pydantic_settings import  BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    groq_api_key: str
    groq_model: str = "openai/gpt-oss-20b"
    sqlite_db_path: str = ".data/finance_agent.db"
    embedding_model: str = "all-MiniLM-L6-v2"
    collection_name: str = "finsolve_collection"
    project_name: str = "FinSolve Technologies"
    project_version: str = "1.0.0"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()
