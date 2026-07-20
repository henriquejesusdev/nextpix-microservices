from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import current_admin, internal_key
from app.schemas.user import LoginRequest, TokenResponse, UserCreate, UserResponse
from app.services.user_service import UserService

router = APIRouter()
service = UserService()


@router.post("/users", response_model=UserResponse, status_code=201)
def create_user(data: UserCreate, db: Session = Depends(get_db)):
    return service.create(db, data)


@router.post(
    "/users/admin",
    response_model=UserResponse,
    status_code=201,
    dependencies=[Depends(internal_key)],
)
def create_admin(data: UserCreate, db: Session = Depends(get_db)):
    return service.create(db, data, role="ADMIN")


@router.get("/users", response_model=list[UserResponse], dependencies=[Depends(current_admin)])
def list_users(db: Session = Depends(get_db)):
    return service.list_users(db)


@router.post("/auth/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    return TokenResponse(access_token=service.login(db, data))
