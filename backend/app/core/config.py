from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    database_url: str
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 480

    first_admin_email: str = "admin@sena.edu.co"
    first_admin_password: str = "changeme"
    first_almacen_email: str = "almacen@sena.edu.co"
    first_almacen_password: str = "changeme"
    first_instructor_email: str = "instructor@sena.edu.co"
    first_instructor_password: str = "changeme"

    postgres_user: str = "inventory_user"
    postgres_password: str = "changeme"
    postgres_db: str = "inventory_db"


settings = Settings()
