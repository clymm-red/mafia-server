from pydantic_settings import SettingsConfigDict

from infrastructure.environment.base import BaseEnv


class LLMClient(BaseEnv):
    api_key: str
    base_url: str

    model_config = SettingsConfigDict(env_prefix="LLM_")
