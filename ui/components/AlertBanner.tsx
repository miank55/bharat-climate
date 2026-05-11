interface Props {
  level: string;
  score: number;
  district: string;
  hazardType: string;
}

const LEVEL_CONFIG: Record<string, { bg: string; border: string; text: string; icon: string; label: string }> = {
  RED:    { bg: "bg-red-50",    border: "border-red-500",    text: "text-red-800",    icon: "🚨", label: "EXTREME RISK" },
  ORANGE: { bg: "bg-orange-50", border: "border-orange-500", text: "text-orange-800", icon: "⚠️", label: "HIGH RISK" },
  YELLOW: { bg: "bg-yellow-50", border: "border-yellow-500", text: "text-yellow-800", icon: "⚡", label: "MODERATE RISK" },
  GREEN:  { bg: "bg-green-50",  border: "border-green-500",  text: "text-green-800",  icon: "✅", label: "LOW RISK" },
};

export default function AlertBanner({ level, score, district, hazardType }: Props) {
  const cfg = LEVEL_CONFIG[level] ?? LEVEL_CONFIG.GREEN;

  return (
    <div className={`border-l-4 rounded-2xl p-6 shadow-sm ${cfg.bg} ${cfg.border}`}>
      <div className="flex items-center justify-between flex-wrap gap-4">
        <div className="flex items-center gap-4">
          <span className="text-4xl">{cfg.icon}</span>
          <div>
            <div className={`text-xs font-bold uppercase tracking-widest ${cfg.text} opacity-70`}>
              Alert Level
            </div>
            <div className={`text-2xl font-bold ${cfg.text}`}>
              {level} — {cfg.label}
            </div>
            <div className="text-sm text-gray-600 mt-0.5">
              {hazardType.toUpperCase()} · {district}
            </div>
          </div>
        </div>
        <div className="text-right">
          <div className={`text-4xl font-bold ${cfg.text}`}>{score.toFixed(0)}</div>
          <div className="text-xs text-gray-500 font-medium">Composite Risk / 100</div>
        </div>
      </div>
    </div>
  );
}
