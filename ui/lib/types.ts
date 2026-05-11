export interface DIPResult {
  hazard_detected: boolean;
  classification: string;
  confidence: number;
  risk_score: number;
  analysis: Record<string, unknown>;
  output_image_path?: string;
}

export interface ENSOResult {
  phase: string;
  oni_value: number;
  year: number;
  monsoon_impact: string;
  description?: string;
}

export interface GeospatialResult {
  district: string;
  hazard_type: string;
  historical_frequency: number;
  risk_level: string;
  vulnerability_score: number;
}

export interface HistoricalEvent {
  text: string;
  metadata: Record<string, unknown>;
  similarity_score?: number;
}

export interface AdvisoryResult {
  district: string;
  hazard_type: string;
  alert_level: string;
  dip_result: DIPResult;
  enso_result: ENSOResult;
  geospatial_result: GeospatialResult;
  historical_events: HistoricalEvent[];
  advisory_text: string;
  recommended_actions: string[];
  risk_score_composite: number;
}
