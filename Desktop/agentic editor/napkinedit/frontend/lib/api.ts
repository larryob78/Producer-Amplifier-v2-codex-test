const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface ProjectBrief {
  goal: string;
  platform: string;
  duration: number;
  mood: string;
}

export interface ProjectSummary {
  id: string;
  name: string;
  brief: ProjectBrief;
  created: string;
  status: string;
  clip_count: number;
}

export interface ClipMetadata {
  filename: string;
  duration_seconds: number;
  width: number;
  height: number;
  codec: string;
  frame_rate: number;
  avg_motion: number;
  dominant_colors: string[];
  scene_type: string;
}

export interface EditSpec {
  project_id: string;
  version: number;
  target_duration: number;
  aspect_ratios: string[];
  chosen_structure: string;
  hook_strategy: string;
  hook_window_seconds: number;
  pacing_curve: string;
  pacing_sections: { start: number; end: number; pace: string; asl: number }[];
  emotional_arc: string;
  music_arc: string;
  clip_assignments: { clip: string; role: string; time_range: [number, number] }[];
}

export async function createProject(name: string, brief: ProjectBrief): Promise<ProjectSummary> {
  const res = await fetch(`${API_BASE}/projects/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, brief }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function listProjects(): Promise<ProjectSummary[]> {
  const res = await fetch(`${API_BASE}/projects/`);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function uploadClip(projectId: string, file: File): Promise<ClipMetadata> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${API_BASE}/projects/${projectId}/clips`, {
    method: "POST",
    body: form,
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function listClips(projectId: string): Promise<ClipMetadata[]> {
  const res = await fetch(`${API_BASE}/projects/${projectId}/clips`);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function generateSpec(projectId: string): Promise<EditSpec> {
  const res = await fetch(`${API_BASE}/edit/${projectId}/generate-spec`, { method: "POST" });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function renderEdit(projectId: string): Promise<{ job_id: string; status: string; output_path: string | null }> {
  const res = await fetch(`${API_BASE}/edit/${projectId}/render`, { method: "POST" });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}
