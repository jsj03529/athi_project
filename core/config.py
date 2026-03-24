# /core/config.py

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # .env 파일에 있는 변수 이름과 똑같이 적어줍니다.
    DB_USER: str
    DB_PASSWORD: str
    DB_HOST: str
    DB_PORT: int
    DB_NAME: str

    # .env 파일을 읽어오라는 설정
    model_config = SettingsConfigDict(env_file=".env")

    # DB 접속 URL을 자동으로 만들어주는 프로퍼티
    @property
    def DATABASE_URL(self) -> str:
        return f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

# 이 settings 객체를 다른 파일에서 import 해서 사용합니다.
settings = Settings()
print(settings)
