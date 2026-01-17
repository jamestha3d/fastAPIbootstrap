import secrets

SECRET_KEY_LENGTH = 16
def generate_secret_key(length: int = SECRET_KEY_LENGTH) -> str:
    return secrets.token_hex(length)

# SECRET_KEY = generate_secret_key()
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30