from datetime import datetime
from pydantic import BaseModel


class StageOut(BaseModel):
    stage: str
    status: str
    started_at: datetime | None = None
    finished_at: datetime | None = None
    detail: str | None = None


class DocumentOut(BaseModel):
    id: str
    filename: str
    mime: str
    n_pages: int
    n_words: int
    parse_status: str
    parse_error: str | None = None


class JobOut(BaseModel):
    id: str
    status: str
    created_at: datetime
    updated_at: datetime
    error: str | None = None
    n_docs: int
    n_clusters: int
    stages: list[StageOut]
    documents: list[DocumentOut]


class RelevancePairOut(BaseModel):
    doc_a: str
    doc_b: str
    m1_score: float
    m2_score: float
    m3_score: float
    votes_same: int
    final_same: bool
    weighted_score: float


class SummaryOut(BaseModel):
    cluster_id: int
    label: str
    members: list[str]
    extractive_sentences: list[str]
    abstractive_text: str
    word_count: int


class DocStats(BaseModel):
    doc_id: str
    filename: str
    n_words: int
    n_sentences: int
    top_keywords: list[str]
    language: str | None = None
    file_size_bytes: int


class JobResult(BaseModel):
    job: JobOut
    pairs: list[RelevancePairOut]
    summaries: list[SummaryOut]
    doc_stats: list[DocStats]


class ChatCitation(BaseModel):
    doc_id: str
    page: int | None = None
    chunk_text: str


class ChatAnswer(BaseModel):
    answer: str
    citations: list[ChatCitation]
    generator: str


class EvalResult(BaseModel):
    id: str
    dataset_name: str
    status: str
    rouge1: float | None = None
    rouge2: float | None = None
    rougeL: float | None = None
    per_doc: list[dict] | None = None
