interface Props {
  state: string;
  hazard: string;
  score: number;
  events: number;
  level: string;
}

const HAZARD_ICONS: Record<string, string> = {
  heatwave: "🌡️", drought: "🏜️", flood: "🌊", cyclone: "🌀",
};

export default function RiskCard({ state, hazard, score, events, level }: Props) {
  const levelConfig = {
    HIGH:     { color: "text-red-600",    bg: "bg-red-50 border-red-200",    bar: "bg-red-500",    badge: "bg-red-100 text-red-700" },
    MODERATE: { color: "text-yellow-600", bg: "bg-yellow-50 border-yellow-200", bar: "bg-yellow-500", badge: "bg-yellow-100 text-yellow-700" },
    LOW:      { color: "text-green-600",  bg: "bg-green-50 border-green-200",  bar: "bg-green-500",  badge: "bg-green-100 text-green-700" },
  }[level] ?? { color: "text-gray-600", bg: "bg-gray-50 border-gray-200", bar: "bg-gray-400", badge: "bg-gray-100 text-gray-700" };

  return (
    <div className={`border rounded-2xl p-6 shadow-sm ${levelConfig.bg}`}>
      <div className="flex items-start justify-between mb-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-3xl">{HAZARD_ICONS[hazard] ?? "⚠️"}</span>
            <div>
              <h3 className="text-xl font-bold text-gray-900">{state}</h3>
              <p className="text-sm text-gray-500 capitalize">{hazard} Risk Assessment</p>
            </div>
          </div>
        </div>
        <span className={`px-3 py-1.5 rounded-full text-sm font-bold ${levelConfig.badge}`}>
          {level}
        </span>
      </div>

      {/* Score gauge */}
      <div className="mb-4">
        <div className="flex justify-between text-sm mb-1.5">
          <span className="text-gray-500 font-medium">Risk Score</span>
          <span className={`font-bold text-lg ${levelConfig.color}`}>{score}/100</span>
        </div>
        <div className="w-full bg-white rounded-full h-4 shadow-inner border border-gray-100">
          <div
            className={`h-4 rounded-full transition-all duration-500 ${levelConfig.bar}`}
            style={{ width: `${score}%` }}
          />
        </div>
      </div>

      <div className="flex gap-4 text-sm text-gray-600">
        <div className="bg-white rounded-xl px-4 py-2 shadow-sm border border-gray-100 text-center flex-1">
          <div className={`text-2xl font-bold ${levelConfig.color}`}>{events}</div>
          <div className="text-xs text-gray-400">Historical Events</div>
        </div>
        <div className="bg-white rounded-xl px-4 py-2 shadow-sm border border-gray-100 text-center flex-1">
          <div className={`text-2xl font-bold ${levelConfig.color}`}>{score}%</div>
          <div className="text-xs text-gray-400">Vulnerability</div>
        </div>
      </div>
    </div>
  );
}
