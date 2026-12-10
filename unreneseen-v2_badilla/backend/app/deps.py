"""Dependencies that protect routes.

authentication = who are you?  -> get_current_user (reads the JWT)
authorization  = what may you do? -> require_admin, and the owner checks in the routers
"""
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session, select

from .database import get_session
from .models import User
from .security import decode_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_current_user(token: str = Depends(oauth2_scheme), session: Session = Depends(get_session)) -> User:
    error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Not logged in or the token expired.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        username = decode_token(token).get("sub")
    except jwt.PyJWTError:
        raise error
    user = session.exec(select(User).where(User.username == username)).first()
    if user is None:
        raise error
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    # role is read from the database, not from the token, so changes apply right away
    if user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only.")
    return user
