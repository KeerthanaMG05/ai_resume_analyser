"""Application configuration using environment variables."""

from functools import lru_cache
from pathlib import Path
from typing import List, Union

from dotenv import load_dotenv
from pydantic import Field, computed_field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class Settings(BaseSettings):
    project_name: str = Field("AI Resume Analyzer", env="PROJECT_NAME")
    environment: str = Field("development", env="ENVIRONMENT")
    secret_key: str = Field("change-me", env="SECRET_KEY")
    algorithm: str = Field("HS256", env="JWT_ALGORITHM")
    access_token_expire_minutes: int = Field(60, env="ACCESS_TOKEN_EXPIRE_MINUTES")

    database_url: str = Field(
        "postgresql://postgres:kee123@localhost:5432/ai_resume_db",
        env="DATABASE_URL",
    )

    mongo_uri: str = Field("mongodb://localhost:27017", env="MONGO_URI")
    mongo_db: str = Field("resume_analyzer", env="MONGO_DB")
    redis_url: str = Field("redis://localhost:6379/0", env="REDIS_URL")

    aws_access_key_id: str = Field("local", env="AWS_ACCESS_KEY_ID")
    aws_secret_access_key: str = Field("local", env="AWS_SECRET_ACCESS_KEY")
    s3_bucket_name: str = Field("resume-analyzer-dev", env="S3_BUCKET_NAME")
    s3_region: str = Field("us-east-1", env="S3_REGION")

    frontend_base_url: str = Field("http://localhost:5173", env="FRONTEND_BASE_URL")

    razorpay_key_id: str = Field("rzp_test_key", env="RAZORPAY_KEY_ID")
    razorpay_key_secret: str = Field("rzp_test_secret", env="RAZORPAY_KEY_SECRET")
    stripe_secret_key: str = Field("sk_test_key", env="STRIPE_SECRET_KEY")
    stripe_publishable_key: str = Field("pk_test_key", env="STRIPE_PUBLISHABLE_KEY")
    stripe_webhook_secret: str = Field("whsec_test", env="STRIPE_WEBHOOK_SECRET")
    upi_merchant_vpa: str = Field("8073573291@ptyes", env="UPI_MERCHANT_VPA")
    upi_merchant_name: str = Field("Keerthana", env="UPI_MERCHANT_NAME")
    payment_currency: str = Field("INR", env="PAYMENT_CURRENCY")

    # Internal field to store the raw value from env
    allowed_origins_raw: Union[str, List[str], None] = Field(
        default="http://localhost:5173",
        alias="ALLOWED_ORIGINS",
        exclude=True
    )

    @field_validator("allowed_origins_raw", mode="before")
    @classmethod
    def _parse_origins(cls, value: Union[str, List[str], None]) -> List[str]:
        if value is None:
            return ["http://localhost:5173"]
        if isinstance(value, str):
            if not value.strip():
                return ["http://localhost:5173"]
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        if isinstance(value, list):
            return value
        return ["http://localhost:5173"]

    @computed_field
    @property
    def allowed_origins(self) -> List[str]:
        if isinstance(self.allowed_origins_raw, list):
            return self.allowed_origins_raw
        return self._parse_origins(self.allowed_origins_raw)

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

