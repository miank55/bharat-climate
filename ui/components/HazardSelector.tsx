const HAZARDS = [
  { value: "heatwave", label: "Heatwave", icon: "🌡️", color: "border-red-300 bg-red-50 text-red-700 hover:bg-red-100" },
  { value: "drought",  label: "Drought",  icon: "🏜️", color: "border-orange-300 bg-orange-50 text-orange-700 hover:bg-orange-100" },
  { value: "flood",    label: "Flood",    icon: "🌊", color: "border-blue-300 bg-blue-50 text-blue-700 hover:bg-blue-100" },
  { value: "cyclone",  label: "Cyclone",  icon: "🌀", color: "border-purple-300 bg-purple-50 text-purple-700 hover:bg-purple-100" },
];

interface Props {
  value: string;
  onChange: (v: string) => void;
}

export default function HazardSelector({ value, onChange }: Props) {
  return (
    <div className="grid grid-cols-2 gap-2">
      {HAZARDS.map((h) => (
        <button
          key={h.value}
          onClick={() => onChange(h.value)}
          className={`flex flex-col items-center gap-1 py-3 px-2 border-2 rounded-xl text-sm font-medium transition-all ${
            value === h.value
              ? `${h.color} border-opacity-100 shadow-sm scale-[1.02]`
              : "border-gray-200 bg-white text-gray-500 hover:border-gray-300 hover:bg-gray-50"
          }`}
        >
          <span className="text-xl">{h.icon}</span>
          <span>{h.label}</span>
        </button>
      ))}
    </div>
  );
}
