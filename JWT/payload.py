from datetime import datetime, timedelta, timezone
from uuid import uuid4

now = datetime.now(timezone.utc)

payload = {
    "iss": "https://api.todoapp.com",
    "sub": "101",
    "aud": "todo-api",
    "iat": int(now.timestamp()),
    "nbf": int(now.timestamp()),
    "exp": int(
        (now + timedelta(minutes=15)).timestamp()
    ),
    "jti": str(uuid4()),
    "username": "Darshan",
    "role": "admin",
    "https://api.todoapp.com/claims/department": "Engineering"
}

print(dict(payload))
