"use client";

import { useEffect, useState } from "react";
import LoadingSpinner from "@/components/LoadingSpinner";
import { getTemperatureModelStatus, predictTemperature } from "@/lib/api";
import type {
  TemperatureModelStatus,
  TemperaturePredictionResult,
} from "@/lib/types";

export default function TemperaturePage() {
  const today = new Date();
  const tomorrow = new Date(today);
  tomorrow.setDate(today.getDate() + 1);

  const [status, setStatus] = useState<TemperatureModelStatus | null>(null);
  const [result, setResult] = useState<TemperaturePredictionResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [form, setForm] = useState({
    target_date: tomorrow.toISOString().slice(0, 10),
    latitude: 19.5,
    longitude: 73.8,
    tmax_c: 31,
    tmin_c: 18,
    tmax_lag1: 30,
    tmin_lag1: 17.5,
  });

  useEffect(() => {
    getTemperatureModelStatus()
      .then(setStatus)
      .catch((err: unknown) =>
        setError(err instanceof Error ? err.message : "Model status unavailable")
      );
  }, []);

  const updateNumber = (key: keyof typeof form, value: string) => {
    setForm((current) => ({ ...current, [key]: Number(value) }));
  };

  const handleSubmit = async () => {
    setLoading(true);
    setError("");
    setResult(null);
    try {
      setResult(await predictTemperature(form));
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Prediction failed");
    } finally {
      setLoading(false);
    }
  };

  const fields: Array<{ key: keyof typeof form; label: string; step?: string }> = [
    { key: "target_date", label: "Target date" },
    { key: "latitude", label: "Latitude", step: "0.1" },
    { key: "longitude", label: "Longitude", step: "0.1" },
    { key: "tmax_c", label: "Current Tmax (°C)", step: "0.1" },
    { key: "tmin_c", label: "Current Tmin (°C)", step: "0.1" },
    { key: "tmax_lag1", label: "Previous-day Tmax (°C)", step: "0.1" },
    { key: "tmin_lag1", label: "Previous-day Tmin (°C)", step: "0.1" },
  ];

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">🌡️ Experimental Temperature Prediction</h1>
        <p className="mt-1 text-gray-500">
          Kaggle-trained Tmax and Tmin models for the India gridded-temperature context.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="bg-white border border-gray-200 rounded-2xl p-6 shadow-sm space-y-4">
          <h2 className="text-lg font-semibold text-gray-800">Model status</h2>
          {status ? (
            <div className={`rounded-xl p-4 ${status.available ? "bg-green-50 border border-green-200" : "bg-red-50 border border-red-200"}`}>
              <p className={`font-semibold ${status.available ? "text-green-700" : "text-red-700"}`}>
                {status.available ? "Models available" : "Models unavailable"}
              </p>
              {status.model_type && <p className="text-sm text-gray-600 mt-1">{status.model_type}</p>}
              {status.forecast_horizon && <p className="text-sm text-gray-600">{status.forecast_horizon}</p>}
              {status.error && <p className="text-sm text-red-700 mt-2">{status.error}</p>}
            </div>
          ) : (
            <LoadingSpinner size="sm" />
          )}
        </div>

        <div className="lg:col-span-2 bg-white border border-gray-200 rounded-2xl p-6 shadow-sm">
          <h2 className="text-lg font-semibold text-gray-800 mb-4">Prediction inputs</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {fields.map(({ key, label, step }) => (
              <label key={key} className="block">
                <span className="block text-sm font-medium text-gray-700 mb-1">{label}</span>
                <input
                  type={key === "target_date" ? "date" : "number"}
                  step={step}
                  value={form[key]}
                  onChange={(event) =>
                    key === "target_date"
                      ? setForm((current) => ({ ...current, target_date: event.target.value }))
                      : updateNumber(key, event.target.value)
                  }
                  className="w-full border border-gray-300 rounded-xl px-4 py-2.5 text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </label>
            ))}
          </div>
          <button
            onClick={handleSubmit}
            disabled={loading || !status?.available}
            className="mt-5 w-full sm:w-auto px-8 py-2.5 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 text-white font-semibold rounded-xl"
          >
            {loading ? <span className="flex items-center gap-2"><LoadingSpinner size="sm" /> Predicting...</span> : "Generate experimental prediction"}
          </button>
        </div>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-xl p-4 text-red-700 text-sm">{error}</div>
      )}

      {result && (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="bg-red-50 border border-red-200 rounded-2xl p-6 text-center">
            <p className="text-sm font-semibold text-red-700">Experimental Tmax</p>
            <p className="text-4xl font-bold text-red-800 mt-2">{result.tmax_c.toFixed(2)} °C</p>
          </div>
          <div className="bg-blue-50 border border-blue-200 rounded-2xl p-6 text-center">
            <p className="text-sm font-semibold text-blue-700">Experimental Tmin</p>
            <p className="text-4xl font-bold text-blue-800 mt-2">{result.tmin_c.toFixed(2)} °C</p>
          </div>
          <div className="sm:col-span-2 bg-amber-50 border border-amber-200 rounded-2xl p-5">
            <h3 className="font-semibold text-amber-900">Limitations</h3>
            <ul className="mt-2 list-disc pl-5 text-sm text-amber-800 space-y-1">
              {result.limitations.map((item) => <li key={item}>{item}</li>)}
            </ul>
          </div>
        </div>
      )}
    </div>
  );
}
