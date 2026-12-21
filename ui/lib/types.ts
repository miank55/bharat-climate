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
  data_status?: "observed_file" | "unavailable";
  source?: string;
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

export interface TemperatureModelStatus {
  available: boolean;
  models_dir: string;
  model_type?: string;
  forecast_horizon?: string;
  features: string[];
  experimental: boolean;
  error?: string;
}

export interface TemperaturePredictionRequest {
  target_date: string;
  latitude: number;
  longitude: number;
  tmax_c: number;
  tmin_c: number;
  tmax_lag1: number;
  tmin_lag1: number;
}

export interface TemperaturePredictionResult {
  target_date: string;
  latitude: number;
  longitude: number;
  tmax_c: number;
  tmin_c: number;
  prediction_type: "experimental_ml_prediction";
  forecast_horizon: string;
  limitations: string[];
}
