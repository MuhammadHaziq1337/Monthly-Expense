import httpx
from fastapi import Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError, jwk
from jose.utils import base64url_decode
from functools import lru_cache
import json
from core.config import get_settings
from core.exceptions import AuthenticationError

security = HTTPBearer()
settings = get_settings()

# Cache for JWKS keys
_jwks_cache: dict = {}


class AuthenticatedUser:
    def __init__(self, user_id: str, email: str):
        self.user_id = user_id
        self.email = email


def get_jwks_url() -> str:
    """Get the JWKS URL for the Supabase project."""
    # Supabase JWKS endpoint
    return f"{settings.supabase_url}/auth/v1/.well-known/jwks.json"


async def fetch_jwks() -> dict:
    """Fetch JWKS from Supabase."""
    global _jwks_cache
    
    if _jwks_cache:
        return _jwks_cache
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(get_jwks_url())
            response.raise_for_status()
            _jwks_cache = response.json()
            return _jwks_cache
    except Exception as e:
        raise AuthenticationError(f"Failed to fetch JWKS: {str(e)}")


def get_signing_key(token: str, jwks: dict) -> dict:
    """Get the signing key from JWKS that matches the token's kid."""
    try:
        header = jwt.get_unverified_header(token)
        kid = header.get("kid")
        alg = header.get("alg")
        
        if not kid:
            # If no kid, try the first key
            if jwks.get("keys"):
                return jwks["keys"][0]
            raise AuthenticationError("No signing keys available")
        
        for key in jwks.get("keys", []):
            if key.get("kid") == kid:
                return key
        
        raise AuthenticationError(f"Unable to find signing key for kid: {kid}")
    except JWTError as e:
        raise AuthenticationError(f"Invalid token header: {str(e)}")


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> AuthenticatedUser:
    token = credentials.credentials
    
    try:
        # Get token header to check algorithm
        header = jwt.get_unverified_header(token)
        alg = header.get("alg", "HS256")
        
        if alg in ["ES256", "ES384", "ES512", "RS256", "RS384", "RS512"]:
            # Asymmetric algorithm - use JWKS
            jwks = await fetch_jwks()
            signing_key = get_signing_key(token, jwks)
            
            # Convert JWK to PEM format for jose
            from jose.backends import ECKey
            key = jwk.construct(signing_key)
            
            payload = jwt.decode(
                token,
                key,
                algorithms=[alg],
                audience="authenticated"
            )
        else:
            # Symmetric algorithm (HS256) - use JWT secret
            payload = jwt.decode(
                token,
                settings.jwt_secret,
                algorithms=["HS256"],
                audience="authenticated",
                options={"verify_aud": True}
            )
        
        user_id = payload.get("sub")
        email = payload.get("email")
        
        if not user_id:
            raise AuthenticationError("Invalid token payload")
        
        return AuthenticatedUser(user_id=user_id, email=email)
    
    except JWTError as e:
        error_msg = str(e)
        raise AuthenticationError(f"Token validation failed: {error_msg}")
    except Exception as e:
        raise AuthenticationError(f"Authentication error: {str(e)}")
