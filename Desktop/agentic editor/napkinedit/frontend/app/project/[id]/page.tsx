"use client";

import { useEffect, useState, useCallback } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import {
  uploadClip,
  listClips,
  generateSpec,
  renderEdit,
  type ClipMetadata,
  type EditSpec,
} from "@/lib/api";

export default function ProjectWorkspace() {
  const { id } = useParams<{ id: string }>();
  const [clips, setClips] = useState<ClipMetadata[]>([]);
  const [spec, setSpec] = useState<EditSpec | null>(null);
  const [renderResult, setRenderResult] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [rendering, setRendering] = useState(false);

  useEffect(() => {
    listClips(id).then(setClips).catch(console.error);
  }, [id]);

  const handleUpload = useCallback(
    async (e: React.ChangeEvent<HTMLInputElement>) => {
      const files = e.target.files;
      if (!files) return;
      setUploading(true);
      try {
        for (const file of Array.from(files)) {
          const meta = await uploadClip(id, file);
          setClips((prev) => [...prev, meta]);
        }
      } finally {
        setUploading(false);
      }
    },
    [id]
  );

  const handleGenerate = async () => {
    setGenerating(true);
    try {
      const s = await generateSpec(id);
      setSpec(s);
    } finally {
      setGenerating(false);
    }
  };

  const handleRender = async () => {
    setRendering(true);
    try {
      const result = await renderEdit(id);
      setRenderResult(result.output_path);
    } finally {
      setRendering(false);
    }
  };

  return (
    <main className="min-h-screen bg-gray-950 text-white p-8">
      <Link href="/" className="text-blue-400 hover:text-blue-300 text-sm mb-4 inline-block">
        &larr; Back to Dashboard
      </Link>
      <h1 className="text-2xl font-bold mb-6">Project: {id}</h1>

      {/* Upload Section */}
      <section className="mb-8">
        <h2 className="text-lg font-semibold mb-3">Clips</h2>
        <label className="inline-block bg-gray-800 border border-gray-700 rounded px-4 py-2 cursor-pointer hover:bg-gray-700">
          {uploading ? "Uploading..." : "Upload Clips"}
          <input type="file" accept="video/*" multiple className="hidden" onChange={handleUpload} />
        </label>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mt-4">
          {clips.map((c, i) => (
            <div key={i} className="bg-gray-900 border border-gray-800 rounded p-3 text-sm">
              <p className="font-medium truncate">{c.filename}</p>
              <p className="text-gray-400">{c.duration_seconds}s | {c.width}x{c.height}</p>
              <div className="flex gap-1 mt-1">
                {c.dominant_colors.map((color, j) => (
                  <div key={j} className="w-4 h-4 rounded" style={{ backgroundColor: color }} />
                ))}
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* EditSpec Section */}
      <section className="mb-8">
        <h2 className="text-lg font-semibold mb-3">Edit Spec</h2>
        <button
          className="bg-purple-600 hover:bg-purple-500 px-6 py-2 rounded font-medium disabled:opacity-50"
          onClick={handleGenerate}
          disabled={generating || clips.length === 0}
        >
          {generating ? "Generating..." : "Generate EditSpec"}
        </button>
        {spec && (
          <pre className="bg-gray-900 border border-gray-800 rounded p-4 mt-4 text-xs overflow-auto max-h-96">
            {JSON.stringify(spec, null, 2)}
          </pre>
        )}
      </section>

      {/* Render Section */}
      <section className="mb-8">
        <h2 className="text-lg font-semibold mb-3">Render</h2>
        <button
          className="bg-green-600 hover:bg-green-500 px-6 py-2 rounded font-medium disabled:opacity-50"
          onClick={handleRender}
          disabled={rendering || !spec}
        >
          {rendering ? "Rendering..." : "Render Edit"}
        </button>
        {renderResult && (
          <p className="text-green-400 mt-3 text-sm">Rendered to: {renderResult}</p>
        )}
      </section>
    </main>
  );
}
