import axios from "axios";
import type {
  Job, JobResult, ChatAnswer, Generator, EvalResult,
} from "./types";

const BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000";
export const api = axios.create({ baseURL: `${BASE}/api` });

export async function uploadJob(files: File[]): Promise<string> {
  const form = new FormData();
  for (const f of files) form.append("files", f);
  const r = await api.post<{ job_id: string }>("/jobs", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return r.data.job_id;
}

export async function getJob(id: string): Promise<Job> {
  return (await api.get(`/jobs/${id}`)).data;
}

export async function listJobs(): Promise<Job[]> {
  return (await api.get("/jobs")).data;
}

export async function deleteJob(id: string): Promise<void> {
  await api.delete(`/jobs/${id}`);
}

export async function getResult(id: string): Promise<JobResult> {
  return (await api.get(`/jobs/${id}/result`)).data;
}

export async function listGenerators(): Promise<Generator[]> {
  return (await api.get("/generators")).data;
}

export async function chat(
  id: string, question: string, generator: string,
): Promise<ChatAnswer> {
  return (await api.post(`/jobs/${id}/chat`, { question, generator })).data;
}

export async function listMessages(id: string) {
  return (await api.get(`/jobs/${id}/messages`)).data;
}

export async function listDatasets(): Promise<string[]> {
  return (await api.get("/eval/datasets/list")).data;
}

export async function runEval(dataset_name: string): Promise<string> {
  return (await api.post<{ id: string }>("/eval/run", { dataset_name })).data.id;
}

export async function getEval(id: string): Promise<EvalResult> {
  return (await api.get(`/eval/${id}`)).data;
}
