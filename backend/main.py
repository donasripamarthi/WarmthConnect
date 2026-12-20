
import os
import jwt

from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pwdlib import PasswordHash

from backend.models import UserCreate, UserLogin
from backend.storage import save_item, get_all_items, get_item

from backend.donation import router as donation_router
from backend.requests import router as requests_router
from backend.matching import router as matching_router
from backend.distribution import router as distribution_router
from backend.uploads import router as uploads_router


app = FastAPI(
    title="WarmthConnect API",
    description="Community-assisted winter donation and distribution platform",
    version="1.1.0"
)


# AUTHENTICATION CONFIGURATION
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

password_hash = PasswordHash.recommended()
security = HTTPBearer()


def get_secret_key():
    if not JWT_SECRET_KEY:
        raise HTTPException(
            status_code=500,
            detail="JWT secret key is not configured"
        )
    return JWT_SECRET_KEY


def clean_item(item):
    return {
        key: value
        for key, value in item.items()
        if key not in ("PK", "SK", "entity_type", "password_hash")
    }


def create_access_token(user):
    expiration = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": user["user_id"],
        "role": user["role"],
        "exp": expiration
    }

    return jwt.encode(
        payload,
        get_secret_key(),
        algorithm=JWT_ALGORITHM
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            get_secret_key(),
            algorithms=[JWT_ALGORITHM]
        )

        user_id = payload.get("sub")

        if not user_id:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token"
            )

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    user = get_item(f"USER#{user_id}", "PROFILE")

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User account not found"
        )

    return user


@app.get("/")
def home():
    return {
        "message": "Welcome to WarmthConnect API",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


# USER REGISTRATION
@app.post("/users")
def register_user(data: UserCreate):

    email = str(data.email).lower().strip()

    # Check whether email is already registered
    existing_users = get_all_items("USER")

    for existing_user in existing_users:
         existing_email = existing_user.get("email")

         if existing_email and existing_email.lower() == email:
            raise HTTPException(
               status_code=409,
               detail="Email is already registered"
        )

    user = {
        "entity_type": "USER",
        "user_id": str(uuid4()),
        "name": data.name,
        "role": data.role,
        "location": data.location,
        "email": email,
        "password_hash": password_hash.hash(data.password),
        "organization_name": data.organization_name
    }

    save_item(
        f"USER#{user['user_id']}",
        "PROFILE",
        user
    )

    return {
        "message": "User registered successfully",
        "user": clean_item(user)
    }


# USER LOGIN
@app.post("/auth/login")
def login_user(data: UserLogin):

    email = str(data.email).lower().strip()

    users = get_all_items("USER")

    user = next(
        (
            item for item in users
            if item.get("email", "").lower() == email
        ),
        None
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    stored_hash = user.get("password_hash")

    if not stored_hash or not password_hash.verify(
        data.password,
        stored_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_access_token(user)

    return {
        "message": "Login successful",
        "access_token": token,
        "token_type": "bearer",
        "user": clean_item(user)
    }


# GET LOGGED-IN USER PROFILE
@app.get("/auth/me")
def get_my_profile(
    current_user: dict = Depends(get_current_user)
):
    return {
        "message": "Authenticated user profile",
        "user": clean_item(current_user)
    }


# GET ALL USERS
@app.get("/users")
def get_users():

    users = get_all_items("USER")

    return [
        clean_item(user)
        for user in users
    ]


# EXISTING ROUTERS
app.include_router(donation_router)
app.include_router(requests_router)
app.include_router(matching_router)
app.include_router(distribution_router)
app.include_router(uploads_router)
