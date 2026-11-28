from pydantic_settings import BaseSettings, SettingsConfigDict


class AISettings(BaseSettings):
    """AI 问答配置，密钥只保存在后端 .env，不下发到浏览器"""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    dashscope_api_key: str = ""
    dashscope_api_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
    dashscope_model: str = "qwen3-max-preview"


settings = AISettings()
