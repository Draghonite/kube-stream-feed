import os
import json
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import List
from confluent_kafka import Producer

import sqlalchemy
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# --- Database Setup ---
SQLALCHEMY_DATABASE_URL = os.environ.get("DATABASE_URL")
engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- ORM Model ---
class Post(Base):
    __tablename__ = "posts"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, index=True)
    content = Column(String)
    statusLevel = Column(String, default="INFO")

Base.metadata.create_all(bind=engine)

# --- Kafka Producer Setup for Confluent Cloud ---
kafka_config = {
    'bootstrap.servers': os.environ.get("KAFKA_BOOTSTRAP_SERVERS"),
    'sasl.mechanisms': 'PLAIN',
    'security.protocol': 'SASL_SSL',
    'sasl.username': os.environ.get("KAFKA_API_KEY"),
    'sasl.password': os.environ.get("KAFKA_API_SECRET"),
}
producer = Producer(kafka_config)

# --- FastAPI App ---
app = FastAPI()

# --- CORS Middleware ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Pydantic Models ---
class PostCreate(BaseModel):
    username: str
    content: str
    statusLevel: str

class PostDisplay(BaseModel):
    id: int
    username: str
    content: str
    statusLevel: str

    class Config:
        from_attributes = True

# --- Dependency ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- API Endpoints ---
@app.post("/posts/", response_model=PostDisplay, status_code=201)
def create_post(post: PostCreate, db: Session = Depends(get_db)):
    new_post = Post(
        username=post.username,
        content=post.content,
        statusLevel=post.statusLevel
    )
    db.add(new_post)
    db.commit()
    db.refresh(new_post)

    message_value = json.dumps({
        'id': new_post.id,
        'username': new_post.username,
        'content': new_post.content,
        'statusLevel': new_post.statusLevel
    }).encode('utf-8')

    producer.produce('posts_topic', value=message_value)
    producer.flush()

    return new_post

@app.get("/posts/", response_model=List[PostDisplay])
def get_all_posts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    posts = db.query(Post).offset(skip).limit(limit).all()
    return posts
