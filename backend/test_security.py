import os

os.environ["JWT_SECRET_KEY"] = "local_test_secret_key_change_this"

from app.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)

# Test password hashing
password = "MyTestPassword123"
hashed_password = hash_password(password)

assert hashed_password != password
assert verify_password(password, hashed_password)
assert not verify_password("WrongPassword", hashed_password)

# Test JWT creation and decoding
token = create_access_token({
    "sub": "admin@example.com",
    "role": "admin"
})

decoded = decode_access_token(token)

assert decoded["sub"] == "admin@example.com"
assert decoded["role"] == "admin"

print("Password hashing: PASSED")
print("Password verification: PASSED")
print("JWT token creation: PASSED")
print("JWT token decoding: PASSED")
