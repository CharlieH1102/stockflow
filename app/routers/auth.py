from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.dependencies import get_current_user
from app.database import get_db
from app.models import User
from app.schemas import UserCreate, UserResponse, Token
from app.security import (
    hash_password,
    verify_password,
    create_access_token
)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post( 
    "/register",
    status_code=201,
    response_model=UserResponse
)
def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    new_user = User(
        username=user_data.username,
        password_hash=hash_password(user_data.password),
        role="customer"
    )

    try:
        db.add(new_user)
        db.commit()

    except IntegrityError as error:
        db.rollback()

        if error.orig.sqlstate == "23505":
            raise HTTPException(
                status_code=409,
                detail="Username already exists"
            )

        raise

    db.refresh(new_user)

    return new_user    

@router.post("/login", response_model=Token)
def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    if len(form_data.password) > 128:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    statement = select(User).where(
        User.username == form_data.username
    )

    user = db.scalars(statement).first()

    if user is None:
        verify_password(form_data.password, DUMMY_HASH)
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    if not verify_password(
        form_data.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    access_token = create_access_token(user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: User = Depends(get_current_user)
):
    return current_user

DUMMY_HASH = hash_password("DummyPasswordForVerification")