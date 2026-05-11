"use client";

import { useState } from "react";
import { searchHistory } from "@/lib/api";
import type { HistoricalEvent } from "@/lib/types";
import LoadingSpinner from "@/components/LoadingSpinner";

const EVENT_TYPES = ["All", "Heatwave", "Flood", "Drought", "Cyclone"];

export default function HistoryPage() {
  const [query, setQuery] = useState("flood casualties India relief operations");
  const [eventType, setEventType] = useState("All");
  const [nResults, setNResults] = useState(5);
  const [results, setResults] = useState<HistoricalEvent[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [searched, setSearched] = useState(false);

  const handleSearch = async () => {
    if (!query.trim()) return;
    setLoading(true);
    setError("");
    setSearched(true);

    try {
      const data = await searchHistory(
        query,
        nResults,
        eventType === "All" ? undefined : eventType
      );
      setResults(data);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Search failed.";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  const similarityColor = (score: number) => {
    if (score >= 0.7) return "bg-green-100 text-green-700";
    if (score >= 0.4) return "bg-yellow-100 text-yellow-700";
    return "bg-gray-100 text-gray-600";
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">📚 Historical Events</h1>
        <p className="mt-1 text-gray-500">
          Semantically search the historical climate event database using natural language.
        </p>
      </div>

      {/* Search Panel */}
      <div className="bg-white border border-gray-200 rounded-2xl p-6 shadow-sm space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Search Query</label>
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSearch()}
            placeholder="e.g. flood casualties in Assam 2020"
            className="w-full border border-gray-300 rounded-xl px-4 py-2.5 text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Event Type Filter</label>
            <select
              value={eventType}
              onChange={(e) => setEventType(e.target.value)}
              className="w-full border border-gray-300 rounded-xl px-4 py-2.5 text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {EVENT_TYPES.map((t) => (
                <option key={t} value={t}>{t}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Number of Results: <span className="text-blue-600 font-semibold">{nResults}</span>
            </label>
            <input
              type="range"
              min={1}
              max={10}
              value={nResults}
              onChange={(e) => setNResults(Number(e.target.value))}
              className="w-full accent-blue-600"
            />
          </div>
        </div>

        <button
          onClick={handleSearch}
          disabled={loading || !query.trim()}
          className="w-full sm:w-auto px-8 py-2.5 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed text-white font-semibold rounded-xl transition-colors flex items-center gap-2"
        >
          {loading ? <><LoadingSpinner size="sm" /> Searching...</> : "🔎 Search"}
        </button>
      </div>

      {/* Error */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-xl p-4 text-red-700 text-sm">
          {error}
        </div>
      )}

      {/* Loading */}
      {loading && (
        <div className="flex justify-center py-12">
          <LoadingSpinner size="lg" />
        </div>
      )}

      {/* Results */}
      {!loading && searched && results.length === 0 && !error && (
        <div className="text-center py-12 text-gray-400">
          No results found. Try a different query.
        </div>
      )}

      {!loading && results.length > 0 && (
        <div className="space-y-4">
          <p className="text-sm text-gray-500 font-medium">
            Found <span className="text-blue-600 font-bold">{results.length}</span> relevant events
          </p>
          {results.map((res, i) => {
            const sim = res.similarity_score ?? 0;
            return (
              <div key={i} className="bg-white border border-gray-200 rounded-2xl p-6 shadow-sm hover:shadow-md transition-shadow">
                <div className="flex items-start justify-between gap-4 mb-3">
                  <div className="flex items-center gap-2">
                    <span className="text-lg font-bold text-gray-400">#{i + 1}</span>
                    <span className="font-semibold text-gray-800">
                      {String(res.metadata?.event_type ?? "Unknown")} Event
                    </span>
                    {res.metadata?.year != null && (
                      <span className="text-sm text-gray-500">({String(res.metadata.year)})</span>
                    )}
                  </div>
                  <span className={`text-xs font-bold px-2.5 py-1 rounded-full ${similarityColor(sim)}`}>
                    {(sim * 100).toFixed(0)}% match
                  </span>
                </div>

                {/* Similarity bar */}
                <div className="w-full bg-gray-100 rounded-full h-1.5 mb-3">
                  <div
                    className="bg-blue-500 h-1.5 rounded-full transition-all"
                    style={{ width: `${sim * 100}%` }}
                  />
                </div>

                <p className="text-gray-600 text-sm leading-relaxed">{res.text}</p>

                {res.metadata && Object.keys(res.metadata).length > 0 && (() => {
                  const m = res.metadata as Record<string, string>;
                  return (
                    <div className="mt-3 flex flex-wrap gap-2">
                      {m.source_file && (
                        <span className="text-xs bg-gray-100 text-gray-600 px-2 py-1 rounded-lg">
                          📄 {m.source_file}
                        </span>
                      )}
                      {m.event_type && (
                        <span className="text-xs bg-blue-50 text-blue-600 px-2 py-1 rounded-lg">
                          {m.event_type}
                        </span>
                      )}
                    </div>
                  );
                })()}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
