# MongoDB Password URL Encoding Fix

## The Problem

Your MongoDB connection string contains special characters in the password (`Harsh@123`). The `@` symbol conflicts with the `@` that separates credentials from the hostname in the connection string.

## The Solution

The password needs to be URL-encoded. The `@` symbol should be encoded as `%40`.

## Update Your .env File

**Current (incorrect):**
```env
MONGODB_URL=mongodb+srv://light:Harsh@123@cluster0.uezhrio.mongodb.net/?appName=Cluster0
```

**Option 1: URL-encode the password manually**
```env
MONGODB_URL=mongodb+srv://light:Harsh%40123@cluster0.uezhrio.mongodb.net/?appName=Cluster0
```

**Option 2: Use Python to generate the correct URL**

```python
from urllib.parse import quote_plus

username = "light"
password = "Harsh@123"
cluster = "cluster0.uezhrio.mongodb.net"
db_name = "sme_analytics"

# Encode password
encoded_password = quote_plus(password)

# Build connection string
connection_string = f"mongodb+srv://{username}:{encoded_password}@{cluster}/{db_name}?retryWrites=true&w=majority"

print(connection_string)
```

**Option 3: Update password in MongoDB Atlas (Recommended)**

1. Go to MongoDB Atlas
2. Database Access → Edit user
3. Change password to one without special characters (e.g., `Harsh123` or `Harsh_123`)
4. Update your `.env` file with the new password

## Quick Fix Script

Run this to generate the correct connection string:

```powershell
python -c "from urllib.parse import quote_plus; password = 'Harsh@123'; print(f'Encoded: {quote_plus(password)}')"
```

Then update your `.env`:
```env
MONGODB_URL=mongodb+srv://light:Harsh%40123@cluster0.uezhrio.mongodb.net/?appName=Cluster0
```

## Special Characters That Need Encoding

- `@` → `%40`
- `:` → `%3A`
- `/` → `%2F`
- `?` → `%3F`
- `#` → `%23`
- `[` → `%5B`
- `]` → `%5D`

## Verification

After updating, restart your server and check the logs. You should see:
```
INFO: MongoDB connection established successfully
```

Instead of:
```
ERROR: Failed to connect to MongoDB: Username and password must be escaped...
```

## Alternative: Update Code (Already Done)

I've updated the code to automatically escape passwords, but it's still better to have the correct URL in your `.env` file.
