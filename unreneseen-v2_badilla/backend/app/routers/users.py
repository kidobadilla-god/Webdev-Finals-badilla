from fastapi import APIRouter, Depends, Response, status
from sqlmodel import Session, select, func

from ..database import get_session
from ..deps import get_current_user, require_admin
from ..models import Like, Post, User
from ..schemas import ProfileUpdate, UserOut

router = APIRouter(prefix="/api", tags=["Users"])


def to_out(user: User, session: Session) -> UserOut:
    count = session.exec(select(func.count()).select_from(Post).where(Post.user_id == user.id)).one()
    return UserOut(id=user.id, username=user.username, name=user.name, bio=user.bio,
                   role=user.role, post_count=count)


def remove_user(user: User, session: Session):
    """Delete a user with their posts, their likes, and the likes on their posts."""
    post_ids = [p.id for p in session.exec(select(Post).where(Post.user_id == user.id)).all()]
    for like in session.exec(select(Like).where(Like.user_id == user.id)).all():
        session.delete(like)
    if post_ids:
        for like in session.exec(select(Like).where(Like.post_id.in_(post_ids))).all():
            session.delete(like)
        for post in session.exec(select(Post).where(Post.id.in_(post_ids))).all():
            session.delete(post)
    session.delete(user)
    session.commit()


@router.get("/users/me", response_model=UserOut, summary="Get my profile")
def read_me(user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    return to_out(user, session)


@router.put("/users/me", response_model=UserOut, summary="Edit my profile")
def update_me(data: ProfileUpdate, user: User = Depends(get_current_user),
              session: Session = Depends(get_session)):
    user.name = data.name
    user.bio = data.bio
    session.add(user)
    session.commit()
    session.refresh(user)
    return to_out(user, session)


@router.delete("/users/me", status_code=status.HTTP_204_NO_CONTENT, summary="Delete my account")
def delete_me(user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    """Removes your account, your posts and your likes."""
    remove_user(user, session)
    return Response(status_code=204)


# ---- admin only ----

@router.get("/admin/users", response_model=list[UserOut], tags=["Admin"],
            summary="List all users (admin)")
def list_users(admin: User = Depends(require_admin), session: Session = Depends(get_session)):
    return [to_out(u, session) for u in session.exec(select(User).order_by(User.id)).all()]


@router.delete("/admin/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Admin"],
               summary="Delete any user (admin)")
def admin_delete_user(user_id: int, admin: User = Depends(require_admin),
                      session: Session = Depends(get_session)):
    from fastapi import HTTPException
    target = session.get(User, user_id)
    if target is None:
        raise HTTPException(status_code=404, detail="User not found.")
    if target.id == admin.id:
        raise HTTPException(status_code=400, detail="Use DELETE /api/users/me to delete yourself.")
    remove_user(target, session)
    return Response(status_code=204)
