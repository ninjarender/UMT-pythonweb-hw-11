"""User profile routes: get current user, update avatar."""

import os

import cloudinary
import cloudinary.uploader
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, File, Request, UploadFile
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.orm import Session

from database import get_db
from models import User
from schemas import UserResponse
from services.auth import get_current_user

load_dotenv()

cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
)

limiter = Limiter(key_func=get_remote_address)
router = APIRouter(prefix="/users", tags=["users"])

_401_UNAUTHORIZED = {
    401: {
        "description": "Not authenticated",
        "content": {
            "application/json": {
                "example": {"detail": "Could not validate credentials"}
            }
        },
    }
}


@router.get("/me", response_model=UserResponse, responses={**_401_UNAUTHORIZED})
@limiter.limit("10/minute")
def get_me(
    request: Request,
    current_user: User = Depends(get_current_user),
):
    """Return the currently authenticated user's profile (rate limited: 10/min)."""
    return current_user


@router.patch(
    "/me/avatar",
    response_model=UserResponse,
    responses={**_401_UNAUTHORIZED},
)
async def update_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upload a new avatar to Cloudinary and update the user's profile."""
    result = cloudinary.uploader.upload(
        file.file,
        public_id=f"contacts_app/avatars/user_{current_user.id}",
        overwrite=True,
        folder="",
    )
    current_user.avatar_url = result["secure_url"]
    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return current_user
