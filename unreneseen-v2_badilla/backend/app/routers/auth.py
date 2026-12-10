from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select, func

from ..database import get_session
from ..models import User
from ..schemas import SignupIn, Token, UserOut
from ..security import create_token, hash_password, verify_password

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/signup", response_model=UserOut, status_code=status.HTTP_201_CREATED,
             summary="Create an account")
def signup(data: SignupIn, session: Session = Depends(get_session)):
    """Create a new account. The **first** account ever created becomes the `admin`."""
    if session.exec(select(User).where(User.username == data.username)).first():
        raise HTTPException(status_code=409, detail="That username is already taken.")
    first = session.exec(select(func.count()).select_from(User)).one() == 0
    user = User(
        username=data.username,
        name=data.display_name or data.username,
        password_hash=hash_password(data.password),
        role="admin" if first else "user",
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return UserOut(id=user.id, username=user.username, name=user.name, bio=user.bio, role=user.role)


@router.post("/login", response_model=Token, summary="Log in and get a JWT")
def login(form: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
    """Send `username` and `password` as form data. Returns a Bearer token (JWT).

    Use it in the header: `Authorization: Bearer <token>`.
    In this page, click **Authorize** (top right) and fill in the same form.
    """
    user = session.exec(select(User).where(User.username == form.username.strip().lower())).first()
    if user is None or not verify_password(form.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Wrong username or password.",
                            headers={"WWW-Authenticate": "Bearer"})
    return Token(access_token=create_token(user.username, user.role))
