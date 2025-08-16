from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
import os

app = FastAPI(title="LawVriksh Blog Management System", version="1.0.0")

# JWT Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Security
security = HTTPBearer()

# Authentication Models


class UserCreate(BaseModel):
    username: str
    password: str


class UserLogin(BaseModel):
    username: str
    password: str


class User(BaseModel):
    id: int
    username: str
    password: str
    is_active: bool = True


class Token(BaseModel):
    access_token: str
    token_type: str

# Pydantic Models


class BlogPostBase(BaseModel):
    title: str
    content: str
    author: str


class BlogPostCreate(BlogPostBase):
    pass


class BlogPostUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    author: Optional[str] = None


class BlogPost(BlogPostBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# In-memory storage
blog_posts_db = []
next_id = 1
comment_id = 1
user_id = 1

# User storage
users_db = []

# Like storage - track which users have liked which posts
# Structure: {post_id: set(user_ids)}
post_likes = {}

# Comment storage - track comments for each post
# Structure: {post_id: [Comment]}
post_comments = {}


def get_next_id():
    global next_id
    current_id = next_id
    next_id += 1
    return current_id


def get_next_comment_id():
    global comment_id
    current_id = comment_id
    comment_id += 1
    return current_id


def get_next_user_id():
    global user_id
    current_id = user_id
    user_id += 1
    return current_id

# Authentication utilities


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password):
    return pwd_context.hash(password)


def get_user_by_username(username: str):
    for user in users_db:
        if user.username == username:
            return user
    return None


def authenticate_user(username: str, password: str):
    user = get_user_by_username(username)
    if not user:
        return False
    if not verify_password(password, user.password):
        return False
    return user


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = get_user_by_username(username=username)
    if user is None:
        raise credentials_exception
    return user


@app.get("/")
def root():
    return {"message": "Welcome to LawVriksh Blog Management System"}

# Authentication Endpoints


@app.post("/api/auth/register", response_model=dict)
def register_user(user: UserCreate):
    """Register a new user"""
    # Check if user already exists
    if get_user_by_username(user.username):
        raise HTTPException(
            status_code=400,
            detail="Username already registered"
        )

    # Create new user
    hashed_password = get_password_hash(user.password)
    new_user = User(
        id=get_next_user_id(),
        username=user.username,
        password=hashed_password
    )
    users_db.append(new_user)

    return {"message": "User registered successfully", "username": user.username}


@app.post("/api/auth/login", response_model=Token)
def login_user(user: UserLogin):
    """Login user and return access token"""
    authenticated_user = authenticate_user(user.username, user.password)
    if not authenticated_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": authenticated_user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

# CRUD Endpoints


@app.post("/api/posts", response_model=BlogPost)
def create_blog_post(post: BlogPostCreate, current_user: User = Depends(get_current_user)):
    """Create a new blog post (Authentication Required)"""
    current_time = datetime.now()
    new_post = BlogPost(
        id=get_next_id(),
        title=post.title,
        content=post.content,
        author=post.author,
        created_at=current_time,
        updated_at=current_time
    )
    blog_posts_db.append(new_post)
    return new_post


@app.get("/api/posts", response_model=List[BlogPost])
def get_all_blog_posts():
    """Get all blog posts"""
    return blog_posts_db


@app.get("/api/posts/{post_id}", response_model=BlogPost)
def get_blog_post(post_id: int):
    """Get a single blog post by ID"""
    for post in blog_posts_db:
        if post.id == post_id:
            return post
    raise HTTPException(status_code=404, detail="Blog post not found")


@app.put("/api/posts/{post_id}", response_model=BlogPost)
def update_blog_post(post_id: int, post_update: BlogPostUpdate, current_user: User = Depends(get_current_user)):
    """Update a blog post by ID (Authentication Required)"""
    for i, post in enumerate(blog_posts_db):
        if post.id == post_id:
            # Create updated post data
            update_data = post_update.dict(exclude_unset=True)
            if not update_data:
                raise HTTPException(
                    status_code=400, detail="No fields provided for update")

            # Update the post
            updated_post_data = post.dict()
            updated_post_data.update(update_data)
            updated_post_data["updated_at"] = datetime.now()

            updated_post = BlogPost(**updated_post_data)
            blog_posts_db[i] = updated_post
            return updated_post

    raise HTTPException(status_code=404, detail="Blog post not found")


@app.delete("/api/posts/{post_id}")
def delete_blog_post(post_id: int, current_user: User = Depends(get_current_user)):
    """Delete a blog post by ID (Authentication Required)"""
    for i, post in enumerate(blog_posts_db):
        if post.id == post_id:
            deleted_post = blog_posts_db.pop(i)
            # Clean up likes and comments when post is deleted
            if post_id in post_likes:
                del post_likes[post_id]
            if post_id in post_comments:
                del post_comments[post_id]
            return {"message": f"Blog post '{deleted_post.title}' has been deleted successfully"}

    raise HTTPException(status_code=404, detail="Blog post not found")

# Like Functionality


class LikeRequest(BaseModel):
    user_id: str


class CommentCreate(BaseModel):
    user_id: str
    content: str


class Comment(BaseModel):
    id: int
    post_id: int
    user_id: str
    content: str
    created_at: datetime


@app.post("/api/posts/{post_id}/like")
def like_blog_post(post_id: int, like_request: LikeRequest, current_user: User = Depends(get_current_user)):
    """Like a blog post (Authentication Required)"""
    # Check if post exists
    post_exists = any(post.id == post_id for post in blog_posts_db)
    if not post_exists:
        raise HTTPException(status_code=404, detail="Blog post not found")

    # Initialize likes set for this post if it doesn't exist
    if post_id not in post_likes:
        post_likes[post_id] = set()

    # Check if user already liked this post
    if like_request.user_id in post_likes[post_id]:
        raise HTTPException(
            status_code=400,
            detail="User has already liked this post"
        )

    # Add like
    post_likes[post_id].add(like_request.user_id)

    return {
        "message": "Post liked successfully",
        "post_id": post_id,
        "user_id": like_request.user_id,
        "total_likes": len(post_likes[post_id])
    }


@app.get("/api/posts/{post_id}/likes")
def get_post_likes(post_id: int):
    """Get the number of likes for a blog post"""
    # Check if post exists
    post_exists = any(post.id == post_id for post in blog_posts_db)
    if not post_exists:
        raise HTTPException(status_code=404, detail="Blog post not found")

    # Get likes count
    likes_count = len(post_likes.get(post_id, set()))

    return {
        "post_id": post_id,
        "total_likes": likes_count,
        "liked_by": list(post_likes.get(post_id, set()))
    }

# Comment Functionality


@app.post("/api/posts/{post_id}/comment", response_model=Comment)
def add_comment_to_post(post_id: int, comment: CommentCreate, current_user: User = Depends(get_current_user)):
    """Add a comment to a blog post (Authentication Required)"""
    # Check if post exists
    post_exists = any(post.id == post_id for post in blog_posts_db)
    if not post_exists:
        raise HTTPException(status_code=404, detail="Blog post not found")

    # Initialize comments list for this post if it doesn't exist
    if post_id not in post_comments:
        post_comments[post_id] = []

    # Create new comment
    new_comment = Comment(
        id=get_next_comment_id(),
        post_id=post_id,
        user_id=comment.user_id,
        content=comment.content,
        created_at=datetime.now()
    )

    # Add comment to the post
    post_comments[post_id].append(new_comment)

    return new_comment


@app.get("/api/posts/{post_id}/comments", response_model=List[Comment])
def get_post_comments(post_id: int):
    """Get all comments for a blog post"""
    # Check if post exists
    post_exists = any(post.id == post_id for post in blog_posts_db)
    if not post_exists:
        raise HTTPException(status_code=404, detail="Blog post not found")

    # Get comments for the post
    comments = post_comments.get(post_id, [])

    return comments
