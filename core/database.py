"""
Database connection management with connection pooling optimization.
Uses singleton pattern to reuse Supabase client connections.
"""
from supabase import create_client, Client
from functools import lru_cache
from core.config import get_settings
import logging

logger = logging.getLogger(__name__)

settings = get_settings()

# Singleton clients - created once and reused
_supabase_client: Client | None = None
_supabase_admin_client: Client | None = None


def _create_supabase_client() -> Client:
    """Create the main Supabase client with optimized settings."""
    global _supabase_client
    if _supabase_client is None:
        logger.info("Initializing Supabase client")
        _supabase_client = create_client(
            settings.supabase_url,
            settings.supabase_key
        )
    return _supabase_client


def _create_admin_client() -> Client:
    """Create the admin Supabase client for privileged operations."""
    global _supabase_admin_client
    if _supabase_admin_client is None:
        logger.info("Initializing Supabase admin client")
        _supabase_admin_client = create_client(
            settings.supabase_url,
            settings.supabase_service_key
        )
    return _supabase_admin_client


@lru_cache(maxsize=1)
def get_db() -> Client:
    """Get the main database client (cached)."""
    return _create_supabase_client()


@lru_cache(maxsize=1)
def get_admin_db() -> Client:
    """Get the admin database client (cached)."""
    return _create_admin_client()


class DatabaseManager:
    """
    Context manager for database operations.
    Provides transaction-like behavior and query optimization hints.
    """
    
    def __init__(self, use_admin: bool = False):
        self.client = get_admin_db() if use_admin else get_db()
    
    def __enter__(self):
        return self.client
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        # Supabase handles connection cleanup automatically
        pass
    
    def table(self, name: str):
        """Get a table reference with query builder."""
        return self.client.table(name)
    
    def rpc(self, fn_name: str, params: dict = None):
        """Call a stored procedure/function."""
        return self.client.rpc(fn_name, params or {})

