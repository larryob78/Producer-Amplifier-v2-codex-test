"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { createProject, listProjects, type ProjectSummary } from "@/lib/api";

export default function Dashboard() {
  const [projects, setProjects] = useState<ProjectSummary[]>([]);
  const [name, setName] = useState("");
  const [creating, setCreating] = useState(false);

  useEffect(() => {
    listProjects().then(setProjects).catch(console.error);
  }, []);

  const handleCreate = async () => {
    if (!name.trim()) return;
    setCreating(true);
    try {
      const proj = await createProject(name, {
        goal: "grab_attention",
        platform: "tiktok",
        duration: 30,
        mood: "energetic",
      });
      setProjects((prev) => [proj, ...prev]);
      setName("");
    } finally {
      setCreating(false);
    }
  };

  return (
    <main className="min-h-screen bg-gray-950 text-white p-8">
      <h1 className="text-3xl font-bold mb-8">NapkinEdit</h1>

      <div className="flex gap-4 mb-8">
        <input
          className="bg-gray-800 border border-gray-700 rounded px-4 py-2 flex-1"
          placeholder="New project name..."
          value={name}
          onChange={(e) => setName(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleCreate()}
        />
        <button
          className="bg-blue-600 hover:bg-blue-500 px-6 py-2 rounded font-medium disabled:opacity-50"
          onClick={handleCreate}
          disabled={creating || !name.trim()}
        >
          {creating ? "Creating..." : "Create Project"}
        </button>
      </div>

      <div className="grid gap-4">
        {projects.map((p) => (
          <Link
            key={p.id}
            href={`/project/${p.id}`}
            className="block bg-gray-900 border border-gray-800 rounded-lg p-6 hover:border-blue-500 transition-colors"
          >
            <div className="flex justify-between items-center">
              <div>
                <h2 className="text-xl font-semibold">{p.name}</h2>
                <p className="text-gray-400 text-sm mt-1">
                  {p.brief.duration}s | {p.brief.platform} | {p.brief.mood}
                </p>
              </div>
              <div className="text-right text-sm text-gray-500">
                <p>{p.clip_count} clips</p>
                <p>{p.status}</p>
              </div>
            </div>
          </Link>
        ))}
        {projects.length === 0 && (
          <p className="text-gray-500 text-center py-12">No projects yet. Create one above.</p>
        )}
      </div>
    </main>
  );
}
