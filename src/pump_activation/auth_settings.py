from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr
import datetime as dt
from functools import lru_cache



class AuthSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    client_id: str
    client_secret_hash: SecretStr 
    signing_key: SecretStr 
    issuer: str
    audience: str 
    token_lifetime: dt.timedelta = dt.timedelta(hours=28)


@lru_cache
def get_settings():
    return AuthSettings()