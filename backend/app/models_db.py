from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, DateTime, ForeignKey, Text, Float, JSON, Boolean
)
from sqlalchemy.orm import relationship
from app.db import Base


class Job(Base):
    __tablename__ = "jobs"
    id = Column(String, primary_key=True)
    status = Column(String, nullable=False, default="pending")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    error = Column(Text)
    n_docs = Column(Integer, default=0)
    n_clusters = Column(Integer, default=0)

    documents = relationship("Document", back_populates="job", cascade="all,delete")
    stages = relationship("Stage", back_populates="job", cascade="all,delete")
    pairs = relationship("RelevancePair", back_populates="job", cascade="all,delete")
    clusters = relationship("Cluster", back_populates="job", cascade="all,delete")


class Document(Base):
    __tablename__ = "documents"
    id = Column(String, primary_key=True)
    job_id = Column(String, ForeignKey("jobs.id"), nullable=False, index=True)
    filename = Column(String, nullable=False)
    mime = Column(String, nullable=False)
    n_pages = Column(Integer, default=0)
    n_words = Column(Integer, default=0)
    parse_status = Column(String, default="pending")
    parse_error = Column(Text)
    job = relationship("Job", back_populates="documents")


class Stage(Base):
    __tablename__ = "stages"
    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String, ForeignKey("jobs.id"), nullable=False, index=True)
    stage = Column(String, nullable=False)
    status = Column(String, nullable=False, default="pending")
    started_at = Column(DateTime)
    finished_at = Column(DateTime)
    detail = Column(Text)
    job = relationship("Job", back_populates="stages")


class RelevancePair(Base):
    __tablename__ = "relevance_pairs"
    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String, ForeignKey("jobs.id"), nullable=False, index=True)
    doc_a = Column(String, nullable=False)
    doc_b = Column(String, nullable=False)
    m1_score = Column(Float, nullable=False)
    m2_score = Column(Float, nullable=False)
    m3_score = Column(Float, nullable=False)
    votes_same = Column(Integer, nullable=False)
    final_same = Column(Boolean, nullable=False)
    weighted_score = Column(Float, nullable=False)
    job = relationship("Job", back_populates="pairs")


class Cluster(Base):
    __tablename__ = "clusters"
    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String, ForeignKey("jobs.id"), nullable=False, index=True)
    label = Column(String, nullable=False)
    members_json = Column(JSON, nullable=False)
    extractive_sentences = Column(JSON)
    abstractive_text = Column(Text)
    word_count = Column(Integer)
    job = relationship("Job", back_populates="clusters")


class ChatMessage(Base):
    __tablename__ = "chat_messages"
    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String, ForeignKey("jobs.id"), nullable=False, index=True)
    role = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    citations_json = Column(JSON)
    generator = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class EvalRun(Base):
    __tablename__ = "eval_runs"
    id = Column(String, primary_key=True)
    dataset_name = Column(String, nullable=False)
    started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    finished_at = Column(DateTime)
    status = Column(String, default="running")
    results_json = Column(JSON)
