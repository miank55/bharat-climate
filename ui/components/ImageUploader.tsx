"use client";

import { useRef, useState } from "react";

interface Props {
  onImageSelect: (file: File, preview: string) => void;
  compact?: boolean;
}

export default function ImageUploader({ onImageSelect, compact = false }: Props) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);
  const [fileName, setFileName] = useState("");

  const handleFile = (file: File) => {
    if (!file) return;
    setFileName(file.name);
    const reader = new FileReader();
    reader.onload = (e) => {
      onImageSelect(file, e.target?.result as string);
    };
    reader.readAsDataURL(file);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  };

  return (
    <div
      onClick={() => inputRef.current?.click()}
      onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
      onDragLeave={() => setDragging(false)}
      onDrop={handleDrop}
      className={`border-2 border-dashed rounded-xl cursor-pointer transition-colors text-center
        ${dragging ? "border-blue-400 bg-blue-50" : "border-gray-300 hover:border-blue-400 hover:bg-gray-50"}
        ${compact ? "p-4" : "p-8"}`}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".jpg,.jpeg,.png,.tiff,.tif"
        className="hidden"
        onChange={(e) => { const f = e.target.files?.[0]; if (f) handleFile(f); }}
      />
      {fileName ? (
        <div className="space-y-1">
          <div className="text-2xl">✅</div>
          <p className="text-sm font-medium text-gray-700 truncate">{fileName}</p>
          <p className="text-xs text-gray-400">Click to change</p>
        </div>
      ) : (
        <div className="space-y-1">
          <div className="text-3xl">📁</div>
          <p className="text-sm font-medium text-gray-600">Drop image here or click to browse</p>
          <p className="text-xs text-gray-400">JPG, PNG, TIFF supported</p>
        </div>
      )}
    </div>
  );
}
