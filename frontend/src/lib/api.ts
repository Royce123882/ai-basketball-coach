import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
});

// Types
export interface Video {
  id: number;
  filename: string;
  original_filename: string;
  storage_path: string;
  status: 'uploading' | 'uploaded' | 'processing' | 'ready' | 'error';
  duration: number | null;
  width: number | null;
  height: number | null;
  fps: number | null;
  file_size: number | null;
  mime_type: string | null;
  upload_time: string;
  error_message: string | null;
}

export interface Feedback {
  id: number;
  observation: string;
  reason: string;
  alternative: string | null;
  confidence: number;
  is_positive: boolean;
  category: string | null;
}

export interface Possession {
  id: number;
  possession_type: 'offense' | 'defense' | 'transition' | 'dead_ball';
  start_time: number;
  end_time: number;
  vision_description: string | null;
  confidence: number;
  feedbacks: Feedback[];
}

export interface Analysis {
  id: number;
  video_id: number;
  status: 'pending' | 'extracting_frames' | 'analyzing_vision' | 'generating_feedback' | 'generating_summary' | 'completed' | 'error';
  progress: number;
  created_at: string;
  completed_at: string | null;
  error_message: string | null;
  possessions: Possession[];
}

export interface Summary {
  analysis_id: number;
  strengths: string[];
  improvements: string[];
  focus: string;
  total_possessions: number;
  positive_feedback_count: number;
  improvement_feedback_count: number;
}

// API Functions
export async function uploadVideo(file: File, onProgress?: (progress: number) => void): Promise<{ id: number; filename: string; status: string; message: string; stream_url: string }> {
  const formData = new FormData();
  formData.append('file', file);

  const response = await api.post('/api/videos/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    onUploadProgress: (progressEvent) => {
      if (onProgress && progressEvent.total) {
        const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total);
        onProgress(progress);
      }
    },
  });

  return response.data;
}

export async function getVideo(videoId: number): Promise<Video> {
  const response = await api.get(`/api/videos/${videoId}`);
  return response.data;
}

export async function getVideoStreamUrl(videoId: number): Promise<string> {
  const response = await api.get(`/api/videos/${videoId}/stream`);
  return response.data.url;
}

export async function startAnalysis(videoId: number): Promise<{ id: number; video_id: number; status: string; message: string }> {
  const response = await api.post(`/api/analysis/start/${videoId}`);
  return response.data;
}

export async function getAnalysis(analysisId: number): Promise<Analysis> {
  const response = await api.get(`/api/analysis/${analysisId}`);
  return response.data;
}

export async function getSummary(analysisId: number): Promise<Summary> {
  const response = await api.get(`/api/analysis/${analysisId}/summary`);
  return response.data;
}

export async function getAnalysesForVideo(videoId: number): Promise<{ video_id: number; analyses: Analysis[] }> {
  const response = await api.get(`/api/analysis/video/${videoId}`);
  return response.data;
}

export async function listVideos(skip = 0, limit = 20): Promise<{ videos: Video[]; total: number }> {
  const response = await api.get('/api/videos/', { params: { skip, limit } });
  return response.data;
}

export async function loadDemoVideo(): Promise<{ id: number; filename: string; status: string; message: string; stream_url: string }> {
  const response = await api.post('/api/videos/demo');
  return response.data;
}

// =============================================================================
// Shooting Coach Types (Option A)
// =============================================================================

export interface FormCheckpointScore {
  score: number | null;
  note: string | null;
}

export interface Shot {
  id: number;
  start_time: number;
  end_time: number;
  result: 'made' | 'missed_left' | 'missed_right' | 'missed_short' | 'missed_long' | 'missed_unknown' | 'unknown';
  shot_type: 'catch_and_shoot' | 'pull_up' | 'free_throw' | 'floater' | 'post_shot' | 'layup' | 'unknown';
  vision_description: string | null;
  confidence: number;
  stance_score: number | null;
  stance_note: string | null;
  elbow_alignment_score: number | null;
  elbow_alignment_note: string | null;
  release_point_score: number | null;
  release_point_note: string | null;
  follow_through_score: number | null;
  follow_through_note: string | null;
  balance_score: number | null;
  balance_note: string | null;
  rhythm_score: number | null;
  rhythm_note: string | null;
  overall_form_score: number | null;
  coaching_cue: string | null;
}

export interface DrillRecommendation {
  id: number;
  drill_name: string;
  drill_description: string;
  setup_instructions: string | null;
  addresses_issue: string;
  form_checkpoint: string | null;
  priority: number;
  reps_per_session: number;
  sessions_per_week: number;
  confidence: number;
}

export interface ShootingSession {
  id: number;
  video_id: number;
  status: 'pending' | 'extracting_frames' | 'analyzing_shots' | 'generating_feedback' | 'completed' | 'error';
  progress: number;
  created_at: string;
  completed_at: string | null;
  error_message: string | null;
  total_shots: number;
  shots_made: number;
  shooting_percentage: number | null;
  left_miss_count: number;
  right_miss_count: number;
  short_miss_count: number;
  long_miss_count: number;
  form_strengths: string[] | null;
  form_weaknesses: string[] | null;
  primary_focus: string | null;
  shots: Shot[];
  drill_recommendations: DrillRecommendation[];
}

export interface MissPatternAnalysis {
  total_misses: number;
  left_percentage: number;
  right_percentage: number;
  short_percentage: number;
  long_percentage: number;
  primary_miss_direction: string | null;
  pattern_confidence: number;
}

export interface ShootingReport {
  session_id: number;
  total_shots: number;
  shots_made: number;
  shooting_percentage: number;
  miss_pattern: MissPatternAnalysis;
  form_strengths: string[];
  form_weaknesses: string[];
  primary_focus: string;
  average_form_scores: {
    stance: FormCheckpointScore | null;
    elbow_alignment: FormCheckpointScore | null;
    release_point: FormCheckpointScore | null;
    follow_through: FormCheckpointScore | null;
    balance: FormCheckpointScore | null;
    rhythm: FormCheckpointScore | null;
  };
  coaching_cues: string[];
  top_drills: DrillRecommendation[];
}

export interface DrillLibraryItem {
  key: string;
  name: string;
  description: string;
  setup: string;
  checkpoints: string[];
  reps: number;
  frequency: string;
}

// =============================================================================
// Shooting Coach API Functions
// =============================================================================

export async function startShootingAnalysis(videoId: number): Promise<{ id: number; video_id: number; status: string; message: string }> {
  const response = await api.post(`/api/shooting/start/${videoId}`);
  return response.data;
}

export async function getShootingSession(sessionId: number): Promise<ShootingSession> {
  const response = await api.get(`/api/shooting/${sessionId}`);
  return response.data;
}

export async function getShootingReport(sessionId: number): Promise<ShootingReport> {
  const response = await api.get(`/api/shooting/${sessionId}/report`);
  return response.data;
}

export async function getShootingSessionsForVideo(videoId: number): Promise<{ video_id: number; sessions: ShootingSession[] }> {
  const response = await api.get(`/api/shooting/video/${videoId}/sessions`);
  return response.data;
}

export async function getDrillLibrary(): Promise<{ drills: DrillLibraryItem[] }> {
  const response = await api.get('/api/shooting/drills/library');
  return response.data;
}

export default api;
