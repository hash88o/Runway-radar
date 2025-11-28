"""Security utilities for input sanitization and validation."""
import re
from pathlib import Path
from typing import Any
from urllib.parse import quote


def sanitize_filename(filename: str) -> str:
    """Sanitize filename to prevent path traversal and other attacks.
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename safe for storage
    """
    if not filename:
        return "upload"
    
    # Remove path components
    filename = Path(filename).name
    
    # Remove any remaining path separators
    filename = filename.replace("/", "_").replace("\\", "_")
    
    # Remove null bytes
    filename = filename.replace("\x00", "")
    
    # Allow only alphanumeric, dots, dashes, and underscores
    filename = re.sub(r"[^a-zA-Z0-9._-]", "_", filename)
    
    # Limit length
    filename = filename[:255]
    
    return filename or "upload"


def validate_file_extension(filename: str, allowed_extensions: list[str]) -> bool:
    """Validate file extension against whitelist.
    
    Args:
        filename: Filename to validate
        allowed_extensions: List of allowed extensions (e.g., ['.csv', '.pdf'])
        
    Returns:
        True if extension is allowed, False otherwise
    """
    if not filename:
        return False
    
    ext = Path(filename).suffix.lower()
    return ext in [e.lower() for e in allowed_extensions]


def sanitize_string(value: Any) -> str:
    """Sanitize string input to prevent injection attacks.
    
    Args:
        value: Input value to sanitize
        
    Returns:
        Sanitized string
    """
    if not isinstance(value, str):
        value = str(value)
    
    # Remove null bytes
    value = value.replace("\x00", "")
    
    # Remove control characters except newline and tab
    value = re.sub(r"[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F]", "", value)
    
    return value.strip()


def sanitize_csv_cell(cell_value: Any) -> str:
    """Sanitize CSV cell to prevent CSV injection.
    
    Args:
        cell_value: Cell value that might contain formulas
        
    Returns:
        Sanitized cell value
    """
    if not isinstance(cell_value, str):
        cell_value = str(cell_value)
    
    # Detect and handle CSV injection attempts
    dangerous_chars = ["=", "+", "-", "@", "\t", "\r"]
    
    if cell_value and cell_value[0] in dangerous_chars:
        # Prefix with single quote to disable formula interpretation
        cell_value = "'" + cell_value
    
    return sanitize_string(cell_value)


def prevent_path_traversal(file_path: str, base_directory: str) -> Path:
    """Prevent path traversal attacks by ensuring file is within base directory.
    
    Args:
        file_path: Relative file path
        base_directory: Base directory that file must be within
        
    Returns:
        Resolved Path object
        
    Raises:
        ValueError: If path traversal is detected
    """
    base = Path(base_directory).resolve()
    file_path_clean = sanitize_filename(file_path)
    full_path = (base / file_path_clean).resolve()
    
    if not str(full_path).startswith(str(base)):
        raise ValueError("Path traversal detected")
    
    return full_path
