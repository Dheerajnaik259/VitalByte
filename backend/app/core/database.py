"""
Supabase client wrapper using httpx for REST API calls.
This replaces direct PostgreSQL connections — faster to set up for hackathon.
"""
import httpx
from app.core.config import get_settings

settings = get_settings()

SUPABASE_REST_URL = f"{settings.SUPABASE_URL}/rest/v1"
HEADERS = {
    "apikey": settings.SUPABASE_SERVICE_ROLE_KEY,
    "Authorization": f"Bearer {settings.SUPABASE_SERVICE_ROLE_KEY}",
    "Content-Type": "application/json",
    "Prefer": "return=representation",
}


def get_client() -> httpx.AsyncClient:
    """Get an httpx async client configured for Supabase."""
    return httpx.AsyncClient(
        base_url=SUPABASE_REST_URL,
        headers=HEADERS,
        timeout=30.0,
    )


async def supabase_request(method: str, table: str, **kwargs) -> dict | list:
    """
    Make a request to Supabase PostgREST.
    
    Args:
        method: HTTP method (GET, POST, PATCH, DELETE)
        table: Table name
        **kwargs: Additional args passed to httpx (params, json, headers, etc.)
    
    Returns:
        Parsed JSON response
    """
    async with get_client() as client:
        response = await client.request(method, f"/{table}", **kwargs)
        response.raise_for_status()
        if response.status_code == 204:
            return {}
        return response.json()


async def init_db():
    """Verify database connection by querying a simple table."""
    try:
        async with get_client() as client:
            resp = await client.get("/blood_banks", params={"select": "id", "limit": "1"})
            resp.raise_for_status()
        print("[OK] Supabase connection verified!")
    except Exception as e:
        print(f"[WARN] Supabase connection check failed: {e}")
        print("   Tables may need to be created. Run schema.sql in Supabase SQL Editor.")
