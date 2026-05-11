"use client";

import { useState } from "react";
import HazardSelector from "@/components/HazardSelector";
import ImageUploader from "@/components/ImageUploader";
import AlertBanner from "@/components/AlertBanner";
import LoadingSpinner from "@/components/LoadingSpinner";
import { generateAdvisory } from "@/lib/api";
import type { AdvisoryResult } from "@/lib/types";

const INDIA_STATES = [
  "Maharashtra","Bihar","Tamil Nadu","West Bengal","Odisha","Rajasthan",
  "Uttar Pradesh","Gujarat","Assam","Kerala","Karnataka","Madhya Pradesh",
  "Andhra Pradesh","Telangana","Punjab","Haryana","Delhi","Uttarakhand",
];

export default function AdvisoryPage() {
  const [hazardType, setHazardType] = useState("heatwave");
  const [district, setDistrict] = useState("Maharashtra");
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [imagePreview, setImagePreview] = useState("");
  const [result, setResult] = useState<AdvisoryResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [demoLoading, setDemoLoading] = useState(false);
  const [error, setError] = useState("");

  const handleLoadDemo = async () => {
    setDemoLoading(true);
    setError("");
    setResult(null);
    try {
      const res = await fetch(`/api/demo-image?hazard=${hazardType}`);
      if (!res.ok) throw new Error("Demo image generation failed");
      const blob = await res.blob();
      const file = new File([blob], `demo_${hazardType}.png`, { type: "image/png" });
      setImageFile(file);
      setImagePreview(URL.createObjectURL(blob));
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to load demo image");
    } finally {
      setDemoLoading(false);
    }
  };

  const handleImageSelect = (file: File, preview: string) => {
    setImageFile(file);
    setImagePreview(preview);
    setResult(null);
    setError("");
  };

  const handleGenerate = async () => {
    if (!imageFile) return;
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const data = await generateAdvisory(imageFile, hazardType, district);
      setResult(data);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Advisory generation failed.";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  const alertColors: Record<string, string> = {
    RED: "border-red-500 bg-red-50",
    ORANGE: "border-orange-500 bg-orange-50",
    YELLOW: "border-yellow-500 bg-yellow-50",
    GREEN: "border-green-500 bg-green-50",
  };

  const scoreColor = (score: number) =>
    score >= 75 ? "text-red-600" : score >= 50 ? "text-orange-600" : score >= 25 ? "text-yellow-600" : "text-green-600";

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">📋 Advisory Report</h1>
        <p className="mt-1 text-gray-500">
          Generate a full multi-source climate risk advisory fusing DIP, ENSO, geospatial, and RAG data.
        </p>
      </div>

      {/* Input Panel */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="bg-white border border-gray-200 rounded-2xl p-6 shadow-sm space-y-5">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Hazard Type</label>
            <HazardSelector value={hazardType} onChange={setHazardType} />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">District / State</label>
            <select
              value={district}
              onChange={(e) => setDistrict(e.target.value)}
              className="w-full border border-gray-300 rounded-xl px-4 py-2.5 text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {INDIA_STATES.map((s) => (
                <option key={s} value={s}>{s}</option>
              ))}
            </select>
          </div>

            <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Satellite Image</label>
            <ImageUploader onImageSelect={handleImageSelect} compact />
            <div className="flex items-center gap-2 my-2">
              <div className="flex-1 h-px bg-gray-200" />
              <span className="text-xs text-gray-400">OR</span>
              <div className="flex-1 h-px bg-gray-200" />
            </div>
            <button
              onClick={handleLoadDemo}
              disabled={demoLoading}
              className="w-full py-2 border-2 border-dashed border-blue-300 hover:border-blue-500 hover:bg-blue-50 disabled:opacity-50 text-blue-600 text-sm font-medium rounded-xl transition-all flex items-center justify-center gap-2"
            >
              {demoLoading ? <><LoadingSpinner size="sm" />Generating...</> : <>🎲 Use Demo Image</>}
            </button>
          </div>

          <button
            onClick={handleGenerate}
            disabled={!imageFile || loading}
            className="w-full py-3 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed text-white font-semibold rounded-xl transition-colors flex items-center justify-center gap-2"
          >
            {loading ? <><LoadingSpinner size="sm" /> Generating...</> : "📊 Generate Advisory"}
          </button>

          {error && (
            <div className="bg-red-50 border border-red-200 rounded-xl p-3 text-red-700 text-sm">
              {error}
            </div>
          )}
        </div>

        {/* Preview */}
        <div className="lg:col-span-2">
          {imagePreview ? (
            <div className="bg-white border border-gray-200 rounded-2xl p-6 shadow-sm h-full">
              <h3 className="text-sm font-medium text-gray-500 mb-3">Selected Image</h3>
              <img
                src={imagePreview}
                alt="Selected"
                className="w-full max-h-64 object-contain rounded-xl border border-gray-100"
              />
              <div className="mt-3 flex gap-3 text-sm text-gray-500">
                <span className="bg-gray-100 px-3 py-1 rounded-lg capitalize">⚠️ {hazardType}</span>
                <span className="bg-gray-100 px-3 py-1 rounded-lg">📍 {district}</span>
              </div>
            </div>
          ) : (
            <div className="bg-gray-50 border-2 border-dashed border-gray-200 rounded-2xl h-full min-h-48 flex items-center justify-center">
              <p className="text-gray-400 text-sm">Upload an image to get started</p>
            </div>
          )}
        </div>
      </div>

      {/* Loading */}
      {loading && (
        <div className="bg-white border border-gray-200 rounded-2xl p-12 shadow-sm flex flex-col items-center gap-4">
          <LoadingSpinner size="lg" />
          <p className="text-gray-500 font-medium">Running full advisory pipeline...</p>
          <p className="text-gray-400 text-sm">DIP → ENSO → Geospatial → RAG → Decision Engine</p>
        </div>
      )}

      {/* Results */}
      {result && !loading && (
        <div className="space-y-6">
          {/* Alert Banner */}
          <AlertBanner
            level={result.alert_level}
            score={result.risk_score_composite}
            district={result.district}
            hazardType={result.hazard_type}
          />

          {/* Advisory Text */}
          <div className={`border-l-4 rounded-2xl p-6 shadow-sm ${alertColors[result.alert_level] ?? "border-gray-300 bg-gray-50"}`}>
            <h3 className="text-lg font-semibold text-gray-800 mb-3">📢 Advisory</h3>
            <pre className="whitespace-pre-wrap text-sm text-gray-700 font-sans leading-relaxed">
              {result.advisory_text}
            </pre>
          </div>

          {/* Recommended Actions */}
          {result.recommended_actions?.length > 0 && (
            <div className="bg-white border border-gray-200 rounded-2xl p-6 shadow-sm">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">✅ Recommended Actions</h3>
              <ol className="space-y-2">
                {result.recommended_actions.map((action, i) => (
                  <li key={i} className="flex gap-3 text-sm text-gray-700">
                    <span className="flex-shrink-0 w-6 h-6 bg-blue-100 text-blue-700 rounded-full flex items-center justify-center font-bold text-xs">
                      {i + 1}
                    </span>
                    {action}
                  </li>
                ))}
              </ol>
            </div>
          )}

          {/* Component Scores */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            {[
              { label: "DIP Image Risk", value: result.dip_result?.risk_score ?? 0, icon: "🛰️" },
              { label: "Composite Score", value: result.risk_score_composite, icon: "📊" },
              { label: "Confidence", value: (result.dip_result?.confidence ?? 0) * 100, icon: "🎯" },
            ].map(({ label, value, icon }) => (
              <div key={label} className="bg-white border border-gray-200 rounded-2xl p-5 shadow-sm text-center">
                <div className="text-2xl mb-1">{icon}</div>
                <div className={`text-3xl font-bold ${scoreColor(value)}`}>{value.toFixed(0)}</div>
                <div className="text-sm text-gray-500 mt-1">{label}</div>
                <div className="w-full bg-gray-100 rounded-full h-2 mt-3">
                  <div
                    className={`h-2 rounded-full ${value >= 75 ? "bg-red-500" : value >= 50 ? "bg-orange-500" : value >= 25 ? "bg-yellow-500" : "bg-green-500"}`}
                    style={{ width: `${Math.min(value, 100)}%` }}
                  />
                </div>
              </div>
            ))}
          </div>

          {/* ENSO + Geospatial */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {result.enso_result && (
              <div className="bg-white border border-gray-200 rounded-2xl p-5 shadow-sm">
                <h4 className="font-semibold text-gray-700 mb-2">📡 ENSO Phase</h4>
                <div className={`inline-flex items-center gap-2 px-3 py-1.5 rounded-full text-sm font-semibold mb-2 ${
                  result.enso_result.phase === "EL_NINO" ? "bg-red-100 text-red-700" :
                  result.enso_result.phase === "LA_NINA" ? "bg-blue-100 text-blue-700" :
                  "bg-green-100 text-green-700"
                }`}>
                  {result.enso_result.phase.replace("_", " ")}
                </div>
                <p className="text-xs text-gray-500">{result.enso_result.monsoon_impact}</p>
              </div>
            )}

            {result.geospatial_result && (
              <div className="bg-white border border-gray-200 rounded-2xl p-5 shadow-sm">
                <h4 className="font-semibold text-gray-700 mb-2">📍 Geospatial Risk</h4>
                <div className="space-y-1 text-sm text-gray-600">
                  <p>Risk Level: <span className="font-semibold text-gray-800">{result.geospatial_result.risk_level}</span></p>
                  <p>Vulnerability: <span className="font-semibold text-gray-800">{result.geospatial_result.vulnerability_score}/100</span></p>
                  <p>Frequency: <span className="font-semibold text-gray-800">{result.geospatial_result.historical_frequency} events/decade</span></p>
                </div>
              </div>
            )}
          </div>

          {/* Historical Events */}
          {result.historical_events?.length > 0 && (
            <div className="bg-white border border-gray-200 rounded-2xl p-6 shadow-sm">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">📚 Historical Context</h3>
              <div className="space-y-3">
                {result.historical_events.map((ev, i) => (
                  <div key={i} className="bg-gray-50 rounded-xl p-4 text-sm text-gray-600">
                  <div className="flex items-center gap-2 mb-1">
                      <span className="font-semibold text-gray-700">
                        {String((ev.metadata as Record<string,string>)?.event_type ?? "Event")}{(ev.metadata as Record<string,string>)?.year ? ` (${(ev.metadata as Record<string,string>).year})` : ""}
                      </span>
                      {ev.similarity_score != null && (
                        <span className="text-xs bg-blue-100 text-blue-600 px-2 py-0.5 rounded-full">
                          {(ev.similarity_score * 100).toFixed(0)}% match
                        </span>
                      )}
                    </div>
                    <p className="leading-relaxed">{ev.text}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
