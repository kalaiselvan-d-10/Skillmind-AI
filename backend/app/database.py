from typing import Optional
from fastapi import HTTPException
from supabase import create_client, Client
from app.config import settings

_client: Optional[Client] = None


def _validate_supabase_config(admin: bool = False) -> None:
    required = (
        ("SUPABASE_URL", settings.SUPABASE_URL),
        (
            "SUPABASE_SERVICE_KEY",
            settings.SUPABASE_SERVICE_KEY,
        ) if admin else (
            "SUPABASE_KEY",
            settings.SUPABASE_KEY,
        ),
    )
    missing = [name for name, value in required if not value]
    if missing:
        raise HTTPException(
            status_code=500,
            detail=f"Missing backend environment variable: {', '.join(missing)}",
        )


def get_supabase() -> Client:
    """Get or create the Supabase client instance."""
    global _client
    _validate_supabase_config()
    if _client is None:
        try:
            _client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
        except Exception as exc:
            raise HTTPException(
                status_code=500,
                detail=f"Supabase client initialization failed: {str(exc)}",
            )
    return _client


def get_admin_supabase() -> Client:
    """Get a Supabase client with service role (admin) privileges."""
    _validate_supabase_config(admin=True)
    try:
        return create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Supabase admin client initialization failed: {str(exc)}",
        )
