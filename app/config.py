# this is used so that the code is ready for production as well as it bypasses the os.getenv method which can wrongly accept the values 
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_hostname: str
    database_port: str
    database_password: str
    database_name: str
    database_username: str
    secret_key: str
    algorithm: str
    access_token_expire_minutes: int
    database_url :str
    secret_key_card:str

    class Config:
        env_file = ".env"


settings = Settings()

