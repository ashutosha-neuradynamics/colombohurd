from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql://user:password@localhost/colombohurd"
    openai_api_key: str = ""
    google_calendar_client_id: str = ""
    google_calendar_client_secret: str = ""
    secret_key: str = "dev-secret-key-change-in-production"
    environment: str = "development"
    document_storage_path: str = "./storage/documents"
    internal_notification_emails: str = "admin@colombohurdlaw.com"
    smtp_sender_email: str = ""
    smtp_sender_password: str = ""
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

