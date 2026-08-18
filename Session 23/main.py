from datetime import datetime, timedelta, timezone
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt

app = FastAPI()

SECRET_KEY = "training-secret-key"
ALGORITHM = "HS256"

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# Dữ liệu user
USERS = {
    "alice": {
        "username": "alice",
        "full_name": "Alice Nguyen",
        "role": "user",
        "is_active": True,
    },
    "bob": {
        "username": "bob",
        "full_name": "Bob Tran",
        "role": "user",
        "is_active": False,
    },
}

# Token để test
@app.get("/issue-token/{username}")
def issue_token(username: str, expired: bool = False):

    if username not in USERS:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=-5 if expired else 30
    )

    token = jwt.encode(
        {
            "sub": username,
            "exp": expires_at,
        },
        SECRET_KEY,
        algorithm=ALGORITHM,
    )

    return {
        "access_token": token,
        "token_type": "bearer",
    }

# Hàm cũ

# def get_current_user(token: str = Depends(oauth2_scheme)):
#     try:
#         # LỖI:
#         # get_unverified_claims() KHÔNG kiểm tra chữ ký
#         # và KHÔNG kiểm tra thời hạn token
#         payload = jwt.get_unverified_claims(token)
#
#     except Exception:
#         raise HTTPException(
#             status_code=status.HTTP_401_UNAUTHORIZED,
#             detail="Invalid token",
#         )
#
#     username = payload.get("sub")
#     user = USERS.get(username)
#
#     if user is None:
#         raise HTTPException(
#             status_code=status.HTTP_401_UNAUTHORIZED,
#             detail="User not found",
#         )
#
#     return user

def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        # Sửa 1:
        # Dùng jwt.decode() để kiểm tra:
        # - Chữ ký token
        # - SECRET_KEY
        # - Algorithm
        # - Thời hạn exp
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )
    except Exception:
        # Token sai hoặc hết hạn
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )

    # Sửa 2:
    # Lấy username từ trường sub
    username = payload.get("sub")
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token missing subject"
        )

    # Sửa 3:
    # Kiểm tra user có tồn tại không
    user = USERS.get(username)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )

    # Sửa 4:
    # Kiểm tra tài khoản có đang hoạt động không
    if not user["is_active"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is disabled"
        )
    return user

# api xem thông tin hiện tại
@app.get("/users/me")
def read_current_user(
    current_user: dict = Depends(get_current_user)
):
    return current_user