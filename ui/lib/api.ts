import type {
  DIPResult,
  ENSOResult,
  HistoricalEvent,
  AdvisoryResult,
  TemperatureModelStatus,
  TemperaturePredictionRequest,
  TemperaturePredictionResult,
} from "./types";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, options);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail ?? `Request failed: ${res.status}`);
  }
  return res.json();
}

/** Upload image file to a hazard detection endpoint */
export async function detectHazard(hazardType: string, file: File): Promise<DIPResult> {
  // Save file to reports dir via Next.js API route, then call FastAPI
  const formData = new FormData();
  formData.append("file", file);
  formData.append("hazard_type", hazardType);

  const res = await fetch("/api/detect", { method: "POST", body: formData });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ error: res.statusText }));
    throw new Error(err.error ?? `Detection failed: ${res.status}`);
  }
  return res.json();
}

/** Get current ENSO phase */
export async function getEnso(): Promise<ENSOResult> {
  return request<ENSOResult>("/enso");
}

/** Semantic search over historical events */
export async function searchHistory(
  query: string,
  nResults: number = 5,
  eventType?: string
): Promise<HistoricalEvent[]> {
  return request<HistoricalEvent[]>("/history", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      query,
      n_results: nResults,
      event_type: eventType ?? null,
    }),
  });
}

/** Generate full advisory report */
export async function generateAdvisory(
  file: File,
  hazardType: string,
  district: string,
  query?: string
): Promise<AdvisoryResult> {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("hazard_type", hazardType);
  formData.append("district", district);
  if (query) formData.append("query", query);

  const res = await fetch("/api/advisory", { method: "POST", body: formData });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ error: res.statusText }));
    throw new Error(err.error ?? `Advisory failed: ${res.status}`);
  }
  return res.json();
}

export async function getTemperatureModelStatus(): Promise<TemperatureModelStatus> {
  return request<TemperatureModelStatus>("/temperature/models");
}

export async function predictTemperature(
  payload: TemperaturePredictionRequest
): Promise<TemperaturePredictionResult> {
  return request<TemperaturePredictionResult>("/temperature/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}
