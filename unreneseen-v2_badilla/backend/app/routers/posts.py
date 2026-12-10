from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlmodel import Session, select, func

from ..database import get_session
from ..deps import get_current_user
from ..models import Like, Post, User
from ..schemas import PostIn, PostOut

router = APIRouter(prefix="/api/posts", tags=["Posts"])


def to_out(post: Post, me: User, session: Session) -> PostOut:
    author = session.get(User, post.user_id)
    likes = session.exec(select(func.count()).select_from(Like).where(Like.post_id == post.id)).one()
    mine = session.get(Like, (me.id, post.id)) is not None
    return PostOut(
        id=post.id, text=post.text, created_at=post.created_at,
        by=author.username, name=author.name, likes=likes, liked_by_me=mine,
        can_delete=(post.user_id == me.id or me.role == "admin"),
    )


def get_post_or_404(post_id: int, session: Session) -> Post:
    post = session.get(Post, post_id)
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found.")
    return post


@router.get("", response_model=list[PostOut], summary="Read the feed (newest first)")
def feed(user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    posts = session.exec(select(Post).order_by(Post.id.desc())).all()
    return [to_out(p, user, session) for p in posts]


@router.post("", response_model=PostOut, status_code=status.HTTP_201_CREATED, summary="Write a post")
def create_post(data: PostIn, user: User = Depends(get_current_user),
                session: Session = Depends(get_session)):
    post = Post(user_id=user.id, text=data.text)
    session.add(post)
    session.commit()
    session.refresh(post)
    return to_out(post, user, session)


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a post")
def delete_post(post_id: int, user: User = Depends(get_current_user),
                session: Session = Depends(get_session)):
    """**Authorization rule:** only the author or an admin can delete a post (otherwise 403)."""
    post = get_post_or_404(post_id, session)
    if post.user_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="You can only delete your own posts.")
    for like in session.exec(select(Like).where(Like.post_id == post.id)).all():
        session.delete(like)
    session.delete(post)
    session.commit()
    return Response(status_code=204)


@router.post("/{post_id}/like", response_model=PostOut, summary="Like or unlike a post")
def toggle_like(post_id: int, user: User = Depends(get_current_user),
                session: Session = Depends(get_session)):
    """Toggles your like. One like per person per post."""
    post = get_post_or_404(post_id, session)
    like = session.get(Like, (user.id, post.id))
    if like:
        session.delete(like)
    else:
        session.add(Like(user_id=user.id, post_id=post.id))
    session.commit()
    return to_out(post, user, session)
