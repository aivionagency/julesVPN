from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    bot_token: str = "placeholder_token"
    database_url: str = "sqlite+aiosqlite:///vpnbot.db"
    bot_username: str = "your_vpn_bot"
    support_chat_id: int = 0
    admin_ids: List[int] = []
    tribute_topup_url: str = "https://tribute.example/placeholder"
    trial_days: int = 3
    referral_reward: int = 50
    referral_bonus: int = 30

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

config = Settings()
