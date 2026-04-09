from pydantic import Field
from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    db_url: str = Field(default="sqlite:///./data/app.db")
    bulk_upload_max_items: int = Field(default=1000)
    allow_external_network: bool = Field(default=False)
    data_residency: str = Field(default="IN")
    secret_key: str = Field(default="dev-secret")
    algorithm: str = Field(default="HS256")
    access_token_expire_minutes: int = Field(default=30)
    
    s3_endpoint: Optional[str] = Field(default=None) # for localstack or custom S3
    s3_access_key: Optional[str] = Field(default=None)
    s3_secret_key: Optional[str] = Field(default=None)
    s3_bucket: str = Field(default="ai-ats-resumes")
    s3_region: str = Field(default="ap-south-1") # Mumbai, India

    class Config:
        env_prefix = "ATS_"
        extra = "ignore"

settings = Settings()

os.makedirs("./data", exist_ok=True)
