import bcrypt
import jwt
from fastapi import HTTPException, status, Form, Depends
from datetime import datetime, timezone, timedelta

# Key used to encode/decode JWT tokens, generated with "openssl rand -hex 32" on Linux
SECRET_KEY = "0e331d402588986c23d8757276a3d6e57ae73c61fca673b66249a08985d2eac7"
ALGORITHM = "HS256"
# changed from 30 for testing expiry 08:14 10/12/2025
ACCESS_TOKEN_EXPIRE_MINUTES = 1

def hash_password(password: str) -> str:
    # A salt allows for two exact passwords to have different hashes
    salt = bcrypt.gensalt()
    # Convert password into bytes
    password_bytes = password.encode("utf-8")
    # Generate a password hash in bytes, password must be supplied in bytes
    password_hash_bytes = bcrypt.hashpw(password_bytes, salt)
    # Convert password hash from bytes to string
    password_hash = password_hash_bytes.decode("utf-8")
    return password_hash

def verify_password(plain_password: str, hashed_password: str) -> bool:
    # plain_password bytes corresponds to hashed password bytes -> True
    # plain_password bytes does not correspond to hashed password bytes -> False
    plain_password_bytes = plain_password.encode("utf-8")
    hashed_password_bytes = hashed_password.encode("utf-8")
    return bcrypt.checkpw(plain_password_bytes, hashed_password_bytes)

def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    # Sets token expiry to expires_delta minutes after present, or 15 minutes by default
    expire = datetime.now(timezone.utc) + (timedelta(minutes=expires_delta or 15))
    to_encode.update({"exp": expire})
    # Return the JWT token
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_access_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    # If token is invalid, raise 401 status code
    except jwt.PyJWTError:
        # 08:08 10/12/2025

        # raise HTTPException(
        #     status_code=status.HTTP_401_UNAUTHORIZED,
        #     detail="Could not validate credentials"
        # )

        return False

# Only run this code if auth.py is executed directly, not imported as module
# REMOVE THIS IN PRODUCTION, ONLY USED FOR TESTING
if __name__ == "__main__":
    # Test generating hash and verifying password hash functions
    hello_pw_hash = hash_password("hello")
    print(f'"hello" matches {hello_pw_hash}: {str(verify_password("hello", hello_pw_hash)).upper()}')
    print(f'"wrongpw" matches {hello_pw_hash}: {str(verify_password("wrongpw", hello_pw_hash)).upper()}')

