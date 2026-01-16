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

export default api;
