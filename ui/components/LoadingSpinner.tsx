interface Props {
  size?: "sm" | "md" | "lg";
}

export default function LoadingSpinner({ size = "md" }: Props) {
  const sizeClass = size === "sm" ? "w-4 h-4" : size === "lg" ? "w-10 h-10" : "w-6 h-6";
  return (
    <div
      className={`${sizeClass} border-2 border-gray-200 border-t-blue-600 rounded-full animate-spin`}
    />
  );
}
