"use client";

import { useState, useEffect } from "react";
import ImageUploader from "@/components/ImageUploader";
import HazardSelector from "@/components/HazardSelector";
import DIPResultCard from "@/components/DIPResultCard";
import LoadingSpinner from "@/components/LoadingSpinner";
import { detectHazard } from "@/lib/api";
import type { DIPResult } from "@/lib/types";

interface LocationData {
  states: Record<string, { cities: string[]; lat: number; lon: number }>;
}

export default function HomePage() {
  const [hazardType, setHazardType] = useState<string>("heatwave");
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [imagePreview, setImagePreview] = useState<string>("");
  const [result, setResult] = useState<DIPResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [demoLoading, setDemoLoading] = useState(false);
  const [error, setError] = useState<string>("");
  const [selectedState, setSelectedState] = useState<string>("Maharashtra");
  const [selectedCity, setSelectedCity] = useState<string>("Mumbai");
  const [states, setStates] = useState<string[]>([]);
  const [cities, setCities] = useState<string[]>([]);
  const [locationData, setLocationData] = useState<LocationData | null>(null);

  // Load location data
  useEffect(() => {
    const loadLocations = async () => {
      try {
        const response = await fetch("/india_locations.json");
        const data = await response.json();
        setLocationData(data);
        const stateList = Object.keys(data.states).sort();
        setStates(stateList);
        setSelectedState(stateList[0]);
        setCities(data.states[stateList[0]]?.cities || []);
        setSelectedCity(data.states[stateList[0]]?.cities[0] || "");
      } catch (err) {
        console.error("Failed to load location data:", err);
      }
    };
    loadLocations();
  }, []);

  // Update cities when state changes
  const handleStateChange = (state: string) => {
    setSelectedState(state);
    if (locationData) {
      const citiesList = locationData.states[state]?.cities || [];
      setCities(citiesList);
      setSelectedCity(citiesList[0] || "");
    }
  };

  const handleImageSelect = (file: File, preview: string) => {
    setImageFile(file);
    setImagePreview(preview);
    setResult(null);
    setError("");
  };

  // Fetch demo image from our Next.js API route (no external fetch)
  const handleLoadDemo = async () => {
    setDemoLoading(true);
    setError("");
    setResult(null);
    try {
      const res = await fetch(`/api/demo-image?hazard=${hazardType}`);
      if (!res.ok) throw new Error("Demo image generation failed");
      const blob = await res.blob();
      const file = new File([blob], `demo_${hazardType}.png`, { type: "image/png" });
      const preview = URL.createObjectURL(blob);
      setImageFile(file);
      setImagePreview(preview);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to load demo image");
    } finally {
      setDemoLoading(false);
    }
  };

  const handleAnalyze = async () => {
    if (!imageFile) return;
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const data = await detectHazard(hazardType, imageFile);
      setResult(data);
    } catch (err: unknown) {
      const msg = err instanceof Error
        ? err.message
        : "Analysis failed. Make sure the FastAPI server is running on port 8000.";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  // When hazard type changes, clear old demo image
  const handleHazardChange = (h: string) => {
    setHazardType(h);
    setResult(null);
    setError("");
  };

  return (
    <div className="space-y-8">
      {/* Page Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">🛰️ Image Analysis</h1>
        <p className="mt-1 text-gray-500">
          Upload a satellite image or use a demo image to detect climate hazards.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left Panel — Controls */}
        <div className="lg:col-span-1 space-y-5">

          {/* Hazard Selector */}
          <div className="bg-white border border-gray-200 rounded-2xl p-6 shadow-sm">
            <h2 className="text-lg font-semibold text-gray-800 mb-4">1. Select Hazard Type</h2>
            <HazardSelector value={hazardType} onChange={handleHazardChange} />
          </div>

          {/* Location Selector */}
          <div className="bg-white border border-gray-200 rounded-2xl p-6 shadow-sm space-y-4">
            <h2 className="text-lg font-semibold text-gray-800 mb-4">2. Select Location</h2>
            
            {/* State Selector */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">State</label>
              <select
                value={selectedState}
                onChange={(e) => handleStateChange(e.target.value)}
                className="w-full border border-gray-300 rounded-xl px-4 py-2.5 text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white"
              >
                {states.map((state) => (
                  <option key={state} value={state}>{state}</option>
                ))}
              </select>
            </div>

            {/* City Selector */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">City</label>
              <select
                value={selectedCity}
                onChange={(e) => setSelectedCity(e.target.value)}
                className="w-full border border-gray-300 rounded-xl px-4 py-2.5 text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white"
              >
                {cities.map((city) => (
                  <option key={city} value={city}>{city}</option>
                ))}
              </select>
            </div>

            {/* Display selected location info */}
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-3 mt-3">
              <p className="text-sm text-blue-800">
                <span className="font-semibold">📍 Selected Area:</span> {selectedCity}, {selectedState}
              </p>
            </div>
          </div>

          {/* Upload or Demo */}
          <div className="bg-white border border-gray-200 rounded-2xl p-6 shadow-sm space-y-4">
            <h2 className="text-lg font-semibold text-gray-800">3. Provide Image</h2>

            <ImageUploader onImageSelect={handleImageSelect} />

            {/* Divider */}
            <div className="flex items-center gap-3">
              <div className="flex-1 h-px bg-gray-200" />
              <span className="text-xs text-gray-400 font-medium">OR</span>
              <div className="flex-1 h-px bg-gray-200" />
            </div>

            {/* Demo Image Button */}
            <button
              onClick={handleLoadDemo}
              disabled={demoLoading}
              className="w-full py-2.5 px-4 border-2 border-dashed border-blue-300 hover:border-blue-500 hover:bg-blue-50 disabled:opacity-50 disabled:cursor-not-allowed text-blue-600 font-medium rounded-xl transition-all flex items-center justify-center gap-2 text-sm"
            >
              {demoLoading ? (
                <><LoadingSpinner size="sm" /> Generating demo...</>
              ) : (
                <>🎲 Use Demo {hazardType.charAt(0).toUpperCase() + hazardType.slice(1)} Image</>
              )}
            </button>
            <p className="text-xs text-gray-400 text-center">
              Generates a synthetic satellite image — no upload needed
            </p>
          </div>

          {/* Analyze Button */}
          <button
            onClick={handleAnalyze}
            disabled={!imageFile || loading}
            className="w-full py-3 px-6 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed text-white font-semibold rounded-xl transition-colors duration-200 flex items-center justify-center gap-2 text-base"
          >
            {loading ? (
              <><LoadingSpinner size="sm" /> Analyzing...</>
            ) : (
              <>▶ Run Analysis</>
            )}
          </button>

          {/* Error */}
          {error && (
            <div className="bg-red-50 border border-red-200 rounded-xl p-4 text-red-700 text-sm space-y-1">
              <p className="font-semibold">⚠️ Error</p>
              <p>{error}</p>
              {error.toLowerCase().includes("fetch") || error.toLowerCase().includes("failed") ? (
                <p className="text-xs text-red-500 mt-1">
                  Make sure the FastAPI server is running on port 8000.
                </p>
              ) : null}
            </div>
          )}
        </div>

        {/* Right Panel — Preview + Results */}
        <div className="lg:col-span-2 space-y-6">

          {/* Image Preview */}
          {imagePreview && (
            <div className="bg-white border border-gray-200 rounded-2xl p-6 shadow-sm">
              <div className="flex items-center justify-between mb-3">
                <h2 className="text-lg font-semibold text-gray-800">Input Image</h2>
                <span className="text-xs bg-gray-100 text-gray-500 px-3 py-1 rounded-full capitalize">
                  {hazardType}
                </span>
              </div>
              <img
                src={imagePreview}
                alt="Satellite image for analysis"
                className="w-full max-h-72 object-contain rounded-xl border border-gray-100 bg-gray-50"
              />
            </div>
          )}

          {/* Loading State */}
          {loading && (
            <div className="bg-white border border-gray-200 rounded-2xl p-12 shadow-sm flex flex-col items-center gap-4">
              <LoadingSpinner size="lg" />
              <p className="text-gray-600 font-medium">Running {hazardType} detection...</p>
              <p className="text-gray-400 text-sm">Processing image with OpenCV algorithms</p>
            </div>
          )}

          {/* Result */}
          {result && !loading && (
            <DIPResultCard result={result} hazardType={hazardType} />
          )}

          {/* Empty State */}
          {!imagePreview && !loading && !result && (
            <div className="bg-gray-50 border-2 border-dashed border-gray-200 rounded-2xl p-16 flex flex-col items-center justify-center text-center">
              <div className="text-6xl mb-4">🌍</div>
              <p className="text-gray-500 font-semibold text-lg">No image selected</p>
              <p className="text-gray-400 text-sm mt-1">
                Upload a satellite image or click <span className="text-blue-500 font-medium">Use Demo Image</span>
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
