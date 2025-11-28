"""MongoDB database connection."""
import re
from typing import Optional
from urllib.parse import quote_plus
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo.errors import ConnectionFailure

from app.config import settings


class MongoDB:
    """MongoDB database connection manager."""
    
    client: Optional[AsyncIOMotorClient] = None
    database: Optional[AsyncIOMotorDatabase] = None


mongodb = MongoDB()


def escape_mongodb_url(url: str) -> str:
    """Escape special characters in MongoDB connection string.
    
    Args:
        url: MongoDB connection URL
        
    Returns:
        URL with properly escaped special characters
    """
    # Parse MongoDB connection string and escape password
    if "://" not in url:
        return url
    
    parts = url.split("://", 1)
    scheme = parts[0]
    rest = parts[1]
    
    # Find the LAST @ which separates credentials from host
    # (password might contain @, so we need to find the rightmost @)
    last_at_index = rest.rfind("@")
    
    if last_at_index == -1:
        # No credentials, return as-is
        return url
    
    credentials_part = rest[:last_at_index]
    host_and_params = rest[last_at_index + 1:]
    
    # Split username and password (password might contain : so use split with maxsplit=1)
    if ":" in credentials_part:
        username_password = credentials_part.split(":", 1)
        username = username_password[0]
        password = username_password[1]
        
        # Check if password is already URL-encoded (contains % followed by hex digits)
        # If so, don't double-encode
        is_already_encoded = bool(re.search(r'%[0-9A-Fa-f]{2}', password))
        
        if is_already_encoded:
            # Already encoded, return as-is
            return url
        
        # URL encode both username and password
        encoded_username = quote_plus(username)
        encoded_password = quote_plus(password)
        
        encoded_credentials = f"{encoded_username}:{encoded_password}"
        return f"{scheme}://{encoded_credentials}@{host_and_params}"
    
    # No password, just username - check if already encoded
    if re.search(r'%[0-9A-Fa-f]{2}', credentials_part):
        return url
    
    encoded_username = quote_plus(credentials_part)
    return f"{scheme}://{encoded_username}@{host_and_params}"


async def connect_to_mongo() -> None:
    """Connect to MongoDB."""
    from app.utils.logger import logger
    
    try:
        # Escape special characters in connection URL
        original_url = settings.mongodb_url
        escaped_url = escape_mongodb_url(original_url)
        
        # Log the escape (without showing full password)
        if original_url != escaped_url:
            logger.info("MongoDB URL password encoded for special characters")
        
        mongodb.client = AsyncIOMotorClient(
            escaped_url,
            serverSelectionTimeoutMS=10000  # Increased timeout
        )
        mongodb.database = mongodb.client[settings.mongodb_db_name]
        
        # Test connection
        await mongodb.client.admin.command("ping")
        
        logger.info("MongoDB connection established successfully")
        
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Failed to connect to MongoDB: {error_msg}")
        
        # Check if it's a password encoding issue
        if "must be escaped" in error_msg or "RFC 3986" in error_msg:
            logger.error(
                "Password contains special characters that need URL encoding. "
                "Please update your .env file - see MONGODB_PASSWORD_FIX.md"
            )
            # Try to show what the URL should look like
            try:
                if "://" in settings.mongodb_url:
                    parts = settings.mongodb_url.split("://", 1)
                    scheme = parts[0]
                    rest = parts[1]
                    last_at = rest.rfind("@")
                    if last_at > 0:
                        creds = rest[:last_at]
                        if ":" in creds:
                            user_pass = creds.split(":", 1)
                            encoded_pass = quote_plus(user_pass[1])
                            correct_url = f"{scheme}://{user_pass[0]}:{encoded_pass}@{rest[last_at+1:]}"
                            logger.info(f"Update MONGODB_URL in .env to use URL-encoded password")
            except Exception:
                pass
        
        logger.error("Please ensure MongoDB is running. See MONGODB_SETUP.md for instructions.")
        # Set to None so get_database can handle it
        mongodb.client = None
        mongodb.database = None


async def close_mongo_connection() -> None:
    """Close MongoDB connection."""
    if mongodb.client:
        mongodb.client.close()


async def get_database() -> AsyncIOMotorDatabase:
    """Get database instance.
    
    Returns:
        MongoDB database instance
        
    Raises:
        ConnectionFailure: If database is not connected
    """
    if mongodb.database is None:
        await connect_to_mongo()
    
    if mongodb.database is None:
        from pymongo.errors import ConnectionFailure
        raise ConnectionFailure(
            "MongoDB database is not available. "
            "Please check your connection string and ensure MongoDB is running."
        )
    
    return mongodb.database
