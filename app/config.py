from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str= "HS256"
    ACCESS_TOKEN_EXPIRE: int= "30"
    PAYHERE_MERCHENT_ID: int
    PAYHERE_MERCHENT_SECRT: str
    PAYHER_SANDBOX: bool =True

settings = Settings()