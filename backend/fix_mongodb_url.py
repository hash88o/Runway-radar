#!/usr/bin/env python3
"""Script to fix MongoDB connection string with special characters in password."""
from urllib.parse import quote_plus

# Your current connection string from .env
current_url = "mongodb+srv://light:Harsh@123@cluster0.uezhrio.mongodb.net/?appName=Cluster0"

print("Fixing MongoDB Connection String")
print("=" * 50)
print(f"Original URL: {current_url}")
print()

# Parse and encode
if "://" in current_url:
    parts = current_url.split("://", 1)
    scheme = parts[0]
    rest = parts[1]
    
    # Find last @ (separates credentials from host)
    last_at_index = rest.rfind("@")
    
    if last_at_index > 0:
        credentials = rest[:last_at_index]
        host_and_params = rest[last_at_index + 1:]
        
        if ":" in credentials:
            username_password = credentials.split(":", 1)
            username = username_password[0]
            password = username_password[1]
            
            # Encode password
            encoded_username = quote_plus(username)
            encoded_password = quote_plus(password)
            
            fixed_url = f"{scheme}://{encoded_username}:{encoded_password}@{host_and_params}"
            
            print(f"Username: {username}")
            print(f"Password: {password} (contains special characters)")
            print(f"Encoded password: {encoded_password}")
            print()
            print("=" * 50)
            print("FIXED URL (use this in your .env file):")
            print("=" * 50)
            print(fixed_url)
            print()
            print("Add this line to backend/.env:")
            print(f"MONGODB_URL={fixed_url}")
        else:
            print("No password found in connection string")
    else:
        print("No credentials found in connection string")
else:
    print("Invalid connection string format")
