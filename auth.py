from fastapi import APIRouter, Depends, Form, HTTPException, status
from sqlalchemy.orm import Session
from dependencies import get_db
from models import User, Role
from response_models import UserRegister, TokenResponse
from security import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse)
def register(data: UserRegister, db: Session = Depends(get_db)):
    if db.query(User).filter(User.name == data.name).first():
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Пользователь уже существует")
    role = db.query(Role).filter(Role.name == data.role).first()
    if role is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Роль не найдена")
    user = User(
        name=data.name,
        hashed_password=hash_password(data.password),
        role_id=role.id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token(str(user.id), role.name)
    return TokenResponse(access_token=token)


@router.post("/login", response_model=TokenResponse)
def login(
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.name == username).first()
    if user is None or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Неверный логин или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenResponse(access_token=create_access_token(str(user.id), user.role.name))