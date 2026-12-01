from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="GA_", extra="ignore")

    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1"
    # Comma-separated origins allowed to call the API (Firebase Hosting URL, localhost...)
    cors_origins: str = "http://localhost:5000,http://localhost:8080"
    api_token: str = ""  # Optional shared secret; empty disables auth

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
