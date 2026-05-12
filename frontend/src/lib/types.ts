export type StageName = "parsing" | "relevance" | "clustering" | "summarizing" | "indexing";

export interface Stage {
  stage: StageName;
  status: "pending" | "running" | "done" | "failed";
  started_at: string | null;
  finished_at: string | null;
  detail: string | null;
}

export interface DocumentMeta {
  id: string;
  filename: string;
  mime: string;
  n_pages: number;
  n_words: number;
  parse_status: "pending" | "ok" | "failed";
  parse_error: string | null;
}

export interface Job {
  id: string;
  status: "pending" | "running" | "ready" | "failed";
  created_at: string;
  updated_at: string;
  error: string | null;
  n_docs: number;
  n_clusters: number;
  stages: Stage[];
  documents: DocumentMeta[];
}

export interface RelevancePair {
  doc_a: string;
  doc_b: string;
  m1_score: number;
  m2_score: number;
  m3_score: number;
  votes_same: number;
  final_same: boolean;
  weighted_score: number;
}

export interface Summary {
  cluster_id: number;
  label: string;
  members: string[];
  extractive_sentences: string[];
  abstractive_text: string;
  word_count: number;
}

export interface DocStats {
  doc_id: string;
  filename: string;
  n_words: number;
  n_sentences: number;
  top_keywords: string[];
  language: string | null;
  file_size_bytes: number;
}

export interface JobResult {
  job: Job;
  pairs: RelevancePair[];
  summaries: Summary[];
  doc_stats: DocStats[];
}

export interface Generator { id: string; label: string; available: boolean; }

export interface ChatCitation { doc_id: string; page: number | null; chunk_text: string; }
export interface ChatAnswer { answer: string; citations: ChatCitation[]; generator: string; }

export interface EvalResult {
  id: string;
  dataset_name: string;
  status: "running" | "done" | "failed";
  rouge1: number | null;
  rouge2: number | null;
  rougeL: number | null;
  per_doc: { id: string; rouge1: number; rouge2: number; rougeL: number }[] | null;
}
