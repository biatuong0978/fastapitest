from fastapi import Depends, HTTPException, APIRouter, Response
from .. import models, schemas, oauth2
from ..database import get_db
from sqlalchemy.orm import Session
from typing import List, Optional
from sqlalchemy import func


router = APIRouter(
    tags=["Posts"],
    prefix="/posts"
)


# @retry(stop=stop_after_attempt(5), wait=wait_exponential(multiplier=2, min=2, max=8))
# def connect_to_db():
#     try:
#         conn = psycopg2.connect(host='localhost', database='fastapi',
#                                 user='postgres', password='bearsieucapdz@',
#                                 cursor_factory=RealDictCursor)
#         cursor = conn.cursor()
#         print("Successfully connected to the database.")
#         return conn, cursor
#     except Exception as error:
#         print("Connecting to database failed.")
#         print("Error: ", error)


# conn, cursor = connect_to_db()


# @router.get("/")
@router.get("/", response_model=List[schemas.PostOut])
def get_posts(db: Session = Depends(get_db),
              limit: int = 10, skip: int = 0, search: Optional[str] = ""):
    # cursor.execute('SELECT * FROM posts')
    # posts = cursor.fetchall()
    # posts = db.query(models.Post).filter(
    #     models.Post.title.contains(search)).limit(limit).offset(skip).all()

    posts = db.query(models.Post,
                     func.count(models.Vote.post_id).label("votes")).join(
        models.Vote,
        models.Vote.post_id == models.Post.id,
        isouter=True).group_by(models.Post.id).filter(
        models.Post.title.contains(search)).limit(limit).offset(skip).all()

    return posts


@router.get("/{id}", response_model=schemas.PostOut)
def get_post(id: int, db: Session = Depends(get_db)):
    # cursor.execute('SELECT * FROM "Posts" WHERE id = %s', (str(id)))
    # post = cursor.fetchone()

    post = db.query(models.Post,
                    func.count(models.Vote.post_id).label("votes")).join(
        models.Vote,
        models.Vote.post_id == models.Post.id,
        isouter=True).group_by(models.Post.id).filter(models.Post.id == id).first()

    if not post:
        raise HTTPException(
            status_code=404, detail="Post with the given Id was not found.")

    return post


@router.post("/", response_model=schemas.Post)
def create_posts(post: schemas.PostCreate, db: Session = Depends(get_db),
                 current_user: schemas.TokenData = Depends(oauth2.get_current_user)):
    # cursor.execute('INSERT INTO "Posts" (title, content, published) VALUES (%s, %s, %s) RETURNING *',
    #                (post.title, post.content, post.published))
    # new_post = cursor.fetchone()
    # conn.commit()
    new_post = models.Post(author_id=current_user.id, **post.dict())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post


@router.delete("/{id}", status_code=204)
def delete_post(id: int, db: Session = Depends(get_db),
                current_user: schemas.TokenData = Depends(oauth2.get_current_user)):
    # cursor.execute('DELETE FROM "Posts" WHERE id = %s RETURNING *', (str(id)))
    # deleted_post = cursor.fetchone()
    # conn.commit()
    post = db.query(models.Post).filter(models.Post.id == id).first()

    if post is None:
        raise HTTPException(
            status_code=404, detail="Post with the given Id was not found.")

    if post.author_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Not authorized to perform requested action.")

    db.delete(post)
    db.commit()

    return Response(status_code=204)


@router.put("/{id}", response_model=schemas.Post)
def update_post(id: int, updated_post: schemas.PostCreate, db: Session = Depends(get_db),
                current_user: schemas.TokenData = Depends(oauth2.get_current_user)):
    # cursor.execute('UPDATE "Posts" SET title = %s, content = %s, published = %s WHERE id = %s RETURNING *',
    #                (post.title, post.content, post.published, str(id)))
    # updated_post = cursor.fetchone()
    # conn.commit()
    post_query = db.query(models.Post).filter(models.Post.id == id)

    post = post_query.first()

    if post is None:
        raise HTTPException(
            status_code=404, detail="Post with the given Id was not found.")

    if post.author_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Not authorized to perform requested action.")

    post_query.update(updated_post.dict())
    db.commit()

    return post_query.first()
