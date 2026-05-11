import type { DIPResult } from "@/lib/types";

interface Props {
  result: DIPResult;
  hazardType: string;
}

const HAZARD_COLORS: Record<string, { bg: string; text: string; bar: string }> = {
  heatwave: { bg: "bg-red-50 border-red-200",   text: "text-red-700",    bar: "bg-red-500" },
  drought:  { bg: "bg-orange-50 border-orange-200", text: "text-orange-700", bar: "bg-orange-500" },
  flood:    { bg: "bg-blue-50 border-blue-200",  text: "text-blue-700",   bar: "bg-blue-500" },
  cyclone:  { bg: "bg-purple-50 border-purple-200", text: "text-purple-700", bar: "bg-purple-500" },
};

const HAZARD_ICONS: Record<string, string> = {
  heatwave: "🌡️", drought: "🏜️", flood: "🌊", cyclone: "🌀",
};

export default function DIPResultCard({ result, hazardType }: Props) {
  const colors = HAZARD_COLORS[hazardType] ?? HAZARD_COLORS.heatwave;
  const icon = HAZARD_ICONS[hazardType] ?? "⚠️";
  const confidence = result.confidence * 100;
  const risk = result.risk_score;

  return (
    <div className={`border rounded-2xl p-6 shadow-sm space-y-5 ${colors.bg}`}>
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <span className="text-4xl">{icon}</span>
          <div>
            <h3 className={`text-xl font-bold ${colors.text}`}>{result.classification}</h3>
            <p className="text-sm text-gray-500">
              {result.hazard_detected ? "⚠️ Hazard Detected" : "✅ No Hazard Detected"}
            </p>
          </div>
        </div>
        <span className={`px-3 py-1.5 rounded-full text-sm font-bold ${
          result.hazard_detected ? "bg-red-100 text-red-700" : "bg-green-100 text-green-700"
        }`}>
          {result.hazard_detected ? "DETECTED" : "CLEAR"}
        </span>
      </div>

      {/* Metrics */}
      <div className="grid grid-cols-2 gap-4">
        <div className="bg-white rounded-xl p-4 text-center shadow-sm">
          <div className={`text-3xl font-bold ${colors.text}`}>{confidence.toFixed(0)}%</div>
          <div className="text-xs text-gray-500 mt-1 font-medium">Confidence</div>
          <div className="w-full bg-gray-100 rounded-full h-2 mt-2">
            <div className={`h-2 rounded-full ${colors.bar}`} style={{ width: `${confidence}%` }} />
          </div>
        </div>
        <div className="bg-white rounded-xl p-4 text-center shadow-sm">
          <div className={`text-3xl font-bold ${colors.text}`}>{risk.toFixed(0)}</div>
          <div className="text-xs text-gray-500 mt-1 font-medium">Risk Score / 100</div>
          <div className="w-full bg-gray-100 rounded-full h-2 mt-2">
            <div className={`h-2 rounded-full ${colors.bar}`} style={{ width: `${risk}%` }} />
          </div>
        </div>
      </div>

      {/* Analysis Details */}
      {result.analysis && Object.keys(result.analysis).length > 0 && (
        <div className="bg-white rounded-xl p-4 shadow-sm">
          <h4 className="text-sm font-semibold text-gray-700 mb-3">📊 Analysis Details</h4>
          <div className="grid grid-cols-2 gap-x-6 gap-y-1.5">
            {Object.entries(result.analysis)
              .filter(([, v]) => !Array.isArray(v))
              .map(([key, value]) => (
                <div key={key} className="flex justify-between text-xs">
                  <span className="text-gray-500 capitalize">{key.replace(/_/g, " ")}</span>
                  <span className="font-medium text-gray-700">{String(value)}</span>
                </div>
              ))}
          </div>
        </div>
      )}
    </div>
  );
}
