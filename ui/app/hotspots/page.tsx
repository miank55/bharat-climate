"use client";

import { useState } from "react";
import StateSelector from "@/components/StateSelector";
import RiskCard from "@/components/RiskCard";
import LoadingSpinner from "@/components/LoadingSpinner";
import { getEnso } from "@/lib/api";
import type { ENSOResult } from "@/lib/types";

const INDIA_STATES = [
  "Andhra Pradesh","Arunachal Pradesh","Assam","Bihar","Chhattisgarh",
  "Goa","Gujarat","Haryana","Himachal Pradesh","Jharkhand","Karnataka",
  "Kerala","Madhya Pradesh","Maharashtra","Manipur","Meghalaya","Mizoram",
  "Nagaland","Odisha","Punjab","Rajasthan","Sikkim","Tamil Nadu","Telangana",
  "Tripura","Uttar Pradesh","Uttarakhand","West Bengal","Delhi","Chandigarh",
  "Puducherry","Jammu and Kashmir","Ladakh","Andaman & Nicobar",
  "Dadra & Nagar Haveli","Lakshadweep",
];

const HAZARD_TYPES = ["heatwave", "drought", "flood", "cyclone"];

// Static risk data based on historical patterns
const STATE_RISK_DATA: Record<string, Record<string, { score: number; events: number; level: string }>> = {
  "Maharashtra":    { heatwave: { score: 70, events: 8, level: "HIGH" }, drought: { score: 65, events: 6, level: "HIGH" }, flood: { score: 50, events: 4, level: "MODERATE" }, cyclone: { score: 25, events: 1, level: "LOW" } },
  "Bihar":          { heatwave: { score: 50, events: 5, level: "MODERATE" }, drought: { score: 45, events: 3, level: "MODERATE" }, flood: { score: 80, events: 12, level: "HIGH" }, cyclone: { score: 20, events: 0, level: "LOW" } },
  "Tamil Nadu":     { heatwave: { score: 75, events: 9, level: "HIGH" }, drought: { score: 70, events: 7, level: "HIGH" }, flood: { score: 40, events: 4, level: "MODERATE" }, cyclone: { score: 55, events: 5, level: "MODERATE" } },
  "West Bengal":    { heatwave: { score: 45, events: 4, level: "MODERATE" }, drought: { score: 35, events: 2, level: "LOW" }, flood: { score: 75, events: 10, level: "HIGH" }, cyclone: { score: 50, events: 4, level: "MODERATE" } },
  "Odisha":         { heatwave: { score: 55, events: 5, level: "MODERATE" }, drought: { score: 40, events: 3, level: "MODERATE" }, flood: { score: 70, events: 9, level: "HIGH" }, cyclone: { score: 80, events: 8, level: "HIGH" } },
  "Rajasthan":      { heatwave: { score: 85, events: 12, level: "HIGH" }, drought: { score: 80, events: 10, level: "HIGH" }, flood: { score: 20, events: 1, level: "LOW" }, cyclone: { score: 10, events: 0, level: "LOW" } },
  "Uttar Pradesh":  { heatwave: { score: 80, events: 11, level: "HIGH" }, drought: { score: 50, events: 4, level: "MODERATE" }, flood: { score: 65, events: 8, level: "HIGH" }, cyclone: { score: 10, events: 0, level: "LOW" } },
  "Gujarat":        { heatwave: { score: 75, events: 9, level: "HIGH" }, drought: { score: 60, events: 6, level: "HIGH" }, flood: { score: 45, events: 4, level: "MODERATE" }, cyclone: { score: 60, events: 5, level: "HIGH" } },
  "Assam":          { heatwave: { score: 30, events: 2, level: "LOW" }, drought: { score: 25, events: 1, level: "LOW" }, flood: { score: 85, events: 14, level: "HIGH" }, cyclone: { score: 20, events: 1, level: "LOW" } },
  "Kerala":         { heatwave: { score: 35, events: 3, level: "LOW" }, drought: { score: 30, events: 2, level: "LOW" }, flood: { score: 75, events: 9, level: "HIGH" }, cyclone: { score: 40, events: 3, level: "MODERATE" } },
};

const DEFAULT_RISK = { score: 40, events: 3, level: "MODERATE" };

export default function HotspotsPage() {
  const [selectedState, setSelectedState] = useState("Maharashtra");
  const [selectedHazard, setSelectedHazard] = useState("flood");
  const [enso, setEnso] = useState<ENSOResult | null>(null);
  const [ensoLoading, setEnsoLoading] = useState(false);
  const [compareStates, setCompareStates] = useState<string[]>(["Maharashtra", "Bihar", "Tamil Nadu"]);

  const getRisk = (state: string, hazard: string) => {
    return STATE_RISK_DATA[state]?.[hazard] ?? DEFAULT_RISK;
  };

  const fetchEnso = async () => {
    setEnsoLoading(true);
    try {
      const data = await getEnso();
      setEnso(data);
    } catch {
      // silently fail
    } finally {
      setEnsoLoading(false);
    }
  };

  const currentRisk = getRisk(selectedState, selectedHazard);

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">🗺️ Hotspot Map</h1>
        <p className="mt-1 text-gray-500">
          State-level risk assessment based on historical disaster patterns.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Controls */}
        <div className="space-y-6">
          <div className="bg-white border border-gray-200 rounded-2xl p-6 shadow-sm">
            <h2 className="text-lg font-semibold text-gray-800 mb-4">Select State</h2>
            <StateSelector
              states={INDIA_STATES}
              value={selectedState}
              onChange={setSelectedState}
            />
          </div>

          <div className="bg-white border border-gray-200 rounded-2xl p-6 shadow-sm">
            <h2 className="text-lg font-semibold text-gray-800 mb-3">Hazard Type</h2>
            <div className="grid grid-cols-2 gap-2">
              {HAZARD_TYPES.map((h) => (
                <button
                  key={h}
                  onClick={() => setSelectedHazard(h)}
                  className={`py-2 px-3 rounded-xl text-sm font-medium capitalize transition-colors ${
                    selectedHazard === h
                      ? "bg-blue-600 text-white"
                      : "bg-gray-100 text-gray-600 hover:bg-gray-200"
                  }`}
                >
                  {h === "heatwave" ? "🌡️" : h === "drought" ? "🏜️" : h === "flood" ? "🌊" : "🌀"} {h}
                </button>
              ))}
            </div>
          </div>

          {/* ENSO Widget */}
          <div className="bg-white border border-gray-200 rounded-2xl p-6 shadow-sm">
            <div className="flex items-center justify-between mb-3">
              <h2 className="text-lg font-semibold text-gray-800">📡 ENSO Status</h2>
              <button
                onClick={fetchEnso}
                disabled={ensoLoading}
                className="text-xs text-blue-600 hover:underline disabled:text-gray-400"
              >
                {ensoLoading ? "Loading..." : "Refresh"}
              </button>
            </div>
            {enso ? (
              <div className="space-y-2">
                <div className={`inline-flex items-center gap-2 px-3 py-1.5 rounded-full text-sm font-semibold ${
                  enso.phase === "EL_NINO" ? "bg-red-100 text-red-700" :
                  enso.phase === "LA_NINA" ? "bg-blue-100 text-blue-700" :
                  "bg-green-100 text-green-700"
                }`}>
                  {enso.phase === "EL_NINO" ? "🔴" : enso.phase === "LA_NINA" ? "🔵" : "🟢"}
                  {enso.phase.replace("_", " ")}
                </div>
                <p className="text-sm text-gray-500">ONI: <span className="font-semibold text-gray-700">{enso.oni_value}°C</span></p>
                <p className="text-xs text-gray-400 leading-relaxed">{enso.monsoon_impact}</p>
              </div>
            ) : (
              <button
                onClick={fetchEnso}
                className="w-full py-2 text-sm text-blue-600 border border-blue-200 rounded-xl hover:bg-blue-50 transition-colors"
              >
                Load ENSO Data
              </button>
            )}
          </div>
        </div>

        {/* Risk Display */}
        <div className="lg:col-span-2 space-y-6">
          <RiskCard
            state={selectedState}
            hazard={selectedHazard}
            score={currentRisk.score}
            events={currentRisk.events}
            level={currentRisk.level}
          />

          {/* All hazards for selected state */}
          <div className="bg-white border border-gray-200 rounded-2xl p-6 shadow-sm">
            <h3 className="text-lg font-semibold text-gray-800 mb-4">
              All Hazards — {selectedState}
            </h3>
            <div className="grid grid-cols-2 gap-4">
              {HAZARD_TYPES.map((h) => {
                const r = getRisk(selectedState, h);
                const color = r.level === "HIGH" ? "text-red-600 bg-red-50 border-red-200" :
                              r.level === "MODERATE" ? "text-yellow-600 bg-yellow-50 border-yellow-200" :
                              "text-green-600 bg-green-50 border-green-200";
                return (
                  <div key={h} className={`border rounded-xl p-4 ${color}`}>
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-semibold capitalize text-sm">
                        {h === "heatwave" ? "🌡️" : h === "drought" ? "🏜️" : h === "flood" ? "🌊" : "🌀"} {h}
                      </span>
                      <span className="text-xs font-bold">{r.level}</span>
                    </div>
                    <div className="w-full bg-white bg-opacity-60 rounded-full h-2 mb-1">
                      <div
                        className={`h-2 rounded-full ${r.level === "HIGH" ? "bg-red-500" : r.level === "MODERATE" ? "bg-yellow-500" : "bg-green-500"}`}
                        style={{ width: `${r.score}%` }}
                      />
                    </div>
                    <p className="text-xs mt-1">{r.score}/100 · {r.events} events</p>
                  </div>
                );
              })}
            </div>
          </div>

          {/* State Comparison */}
          <div className="bg-white border border-gray-200 rounded-2xl p-6 shadow-sm">
            <h3 className="text-lg font-semibold text-gray-800 mb-4">
              State Comparison — {selectedHazard}
            </h3>
            <div className="space-y-3">
              {compareStates.map((state) => {
                const r = getRisk(state, selectedHazard);
                return (
                  <div key={state} className="flex items-center gap-3">
                    <span className="w-36 text-sm text-gray-700 font-medium truncate">{state}</span>
                    <div className="flex-1 bg-gray-100 rounded-full h-3">
                      <div
                        className={`h-3 rounded-full transition-all ${
                          r.level === "HIGH" ? "bg-red-500" :
                          r.level === "MODERATE" ? "bg-yellow-500" : "bg-green-500"
                        }`}
                        style={{ width: `${r.score}%` }}
                      />
                    </div>
                    <span className="w-12 text-right text-sm font-semibold text-gray-600">{r.score}</span>
                    <span className={`text-xs font-bold w-20 text-right ${
                      r.level === "HIGH" ? "text-red-600" :
                      r.level === "MODERATE" ? "text-yellow-600" : "text-green-600"
                    }`}>{r.level}</span>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
