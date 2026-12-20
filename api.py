import uvicorn
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from auth import router as auth_router
from config import DBSettings
from dependencies import get_current_user, get_db
from models import Role, User
from response_models import UserCreate, UserResponse

app = FastAPI(
    title="FastAPI + ORM + JWT",
    description="API для учёта пользователей и их ролей с JWT-авторизацией",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.include_router(auth_router)


def user_to_response(user: User) -> dict:
    return {
        "id": user.id,
        "name": user.name,
        "role": {"id": user.role.id, "name": user.role.name},
    }


@app.get("/users/{user_id}", response_model=UserResponse | None)
def get_user(user_id: int, current: User = Depends(get_current_user)):
    with DBSettings.get_session() as conn:
        user = conn.query(User).filter(User.id == user_id).first()
        if user is None:
            raise HTTPException(404, "Пользователь не найден")
        return user_to_response(user)


@app.post("/users", response_model=UserResponse | None)
def create_user(data: UserCreate, current: User = Depends(get_current_user)):
    if current.role.name != "admin":
        raise HTTPException(403, "Только администратор может создавать пользователей")
    with DBSettings.get_session() as conn:
        db_role = conn.query(Role).filter(Role.name == data.role).first()
        if db_role is None:
            raise HTTPException(400, "Роль не найдена")
        user = User(name=data.name, role_id=db_role.id, hashed_password="")
        conn.add(user)
        conn.commit()
        conn.refresh(user)
        return user_to_response(user)


@app.put("/users/{user_id}", response_model=UserResponse | None)
def update_user(user_id: int, name: str, role: str, current: User = Depends(get_current_user)):
    if current.role.name != "admin" and current.id != user_id:
        raise HTTPException(403, "Нет прав")
    with DBSettings.get_session() as conn:
        user = conn.query(User).filter(User.id == user_id).first()
        db_role = conn.query(Role).filter(Role.name == role).first()
        if user is None or db_role is None:
            raise HTTPException(404, "Пользователь или роль не найдены")
        user.name = name
        user.role_id = db_role.id
        conn.commit()
        conn.refresh(user)
        return user_to_response(user)


@app.delete("/users/{user_id}")
def delete_user(user_id: int, current: User = Depends(get_current_user)):
    if current.role.name != "admin":
        raise HTTPException(403, "Только администратор может удалять пользователей")
    with DBSettings.get_session() as conn:
        user = conn.query(User).filter(User.id == user_id).first()
        if user is None:
            raise HTTPException(404, "Пользователь не найден")
        conn.delete(user)
        conn.commit()
        return {"message": "Пользователь удалён", "id": user_id}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)