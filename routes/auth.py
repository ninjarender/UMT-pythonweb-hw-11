"""Authentication routes: register, login, email verification."""

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    HTTPException,
    Request,
    status,
)
from sqlalchemy.orm import Session

from database import get_db
from models import User
from schemas import TokenResponse, UserCreate, UserLogin, UserResponse
from services.auth import (
    create_access_token,
    create_email_token,
    decode_token,
    hash_password,
    verify_password,
)
from services.email import send_verification_email

router = APIRouter(prefix="/auth", tags=["auth"])

_409_CONFLICT = {
    409: {
        "description": "User with this email already exists",
        "content": {
            "application/json": {
                "example": {"detail": "User with this email already exists"}
            }
        },
    }
}

_401_UNAUTHORIZED = {
    401: {
        "description": "Invalid credentials",
        "content": {
            "application/json": {
                "example": {"detail": "Invalid email or password"}
            }
        },
    }
}


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    responses={**_409_CONFLICT},
)
async def register(
    body: UserCreate,
    background_tasks: BackgroundTasks,
    request: Request,
    db: Session = Depends(get_db),
):
    """Register a new user and send a verification email."""
    existing = db.query(User).filter(User.email == body.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this email already exists",
        )

    user = User(
        email=body.email,
        hashed_password=hash_password(body.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_email_token({"sub": user.email})
    base_url = str(request.base_url)
    background_tasks.add_task(
        send_verification_email, user.email, token, base_url
    )

    return user


@router.post(
    "/login",
    response_model=TokenResponse,
    responses={**_401_UNAUTHORIZED},
)
def login(body: UserLogin, db: Session = Depends(get_db)):
    """Authenticate a user and return a JWT access token."""
    user = db.query(User).filter(User.email == body.email).first()
    if not user or not verify_password(body.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    access_token = create_access_token({"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/verify/{token}")
def verify_email(token: str, db: Session = Depends(get_db)):
    """Verify a user's email address using the token sent by email."""
    email = decode_token(token)
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired verification token",
        )

    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if user.is_verified:
        return {"message": "Email is already verified"}

    user.is_verified = True
    db.commit()
    return {"message": "Email verified successfully"}
