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

// Training Planner Types
export type Position = 'point_guard' | 'shooting_guard' | 'small_forward' | 'power_forward' | 'center' | 'wing' | 'big';
export type SkillLevel = 'beginner' | 'intermediate' | 'advanced' | 'competitive';
export type TrainingGoal = 'shooting' | 'ball_handling' | 'defense' | 'conditioning' | 'court_vision' | 'finishing' | 'rebounding';
export type PlanStatus = 'generating' | 'active' | 'completed' | 'archived' | 'error';
export type DrillCategory = 'shooting' | 'ball_handling' | 'defense' | 'conditioning' | 'footwork' | 'finishing' | 'passing' | 'rebounding';
export type DrillDifficulty = 'beginner' | 'intermediate' | 'advanced';

export interface PlayerProfile {
  id: number;
  name: string;
  position: Position;
  skill_level: SkillLevel;
  primary_goals: string[];
  training_days_per_week: number;
  minutes_per_session: number;
  height_inches: number | null;
  weight_lbs: number | null;
  created_at: string;
  updated_at: string;
}

export interface PlayerProfileCreate {
  name: string;
  position: Position;
  skill_level?: SkillLevel;
  primary_goals?: TrainingGoal[];
  training_days_per_week?: number;
  minutes_per_session?: number;
  height_inches?: number;
  weight_lbs?: number;
}

export interface Drill {
  id: number;
  name: string;
  description: string;
  instructions: string;
  category: DrillCategory;
  difficulty: DrillDifficulty;
  min_duration_minutes: number;
  max_duration_minutes: number;
  equipment_needed: string[] | null;
  space_required: string | null;
  coaching_cue: string | null;
  easier_variation: string | null;
  harder_variation: string | null;
  targets_skills: string[] | null;
}

export interface PlannedDrill {
  id: number;
  drill_id: number;
  order_index: number;
  planned_duration_minutes: number;
  planned_sets: number | null;
  planned_reps: number | null;
  reason: string | null;
  is_completed: boolean;
  completed_at: string | null;
  actual_duration_minutes: number | null;
  difficulty_rating: number | null;
  player_notes: string | null;
  drill: Drill;
}

export interface TrainingDay {
  id: number;
  day_of_week: number;
  date: string;
  focus_area: string | null;
  is_rest_day: boolean;
  is_game_day: boolean;
  planned_duration_minutes: number;
  actual_duration_minutes: number | null;
  is_completed: boolean;
  completed_at: string | null;
  notes: string | null;
  planned_drills: PlannedDrill[];
}

export interface TrainingDayWithPlan extends TrainingDay {
  plan_id: number;
  plan_name: string;
  plan_focus_theme: string | null;
}

export interface TrainingPlan {
  id: number;
  player_id: number;
  name: string;
  week_start: string;
  week_end: string;
  focus_theme: string | null;
  status: PlanStatus;
  total_duration_minutes: number;
  primary_skills: string[] | null;
  game_film_insights: string[] | null;
  created_at: string;
  completed_at: string | null;
  error_message: string | null;
  training_days: TrainingDay[];
}

export interface TrainingPlanSummary {
  id: number;
  name: string;
  week_start: string;
  week_end: string;
  focus_theme: string | null;
  status: PlanStatus;
  total_duration_minutes: number;
  days_completed: number;
  total_days: number;
  created_at: string;
}

export interface WeeklyProgress {
  plan_id: number;
  week_start: string;
  week_end: string;
  total_planned_minutes: number;
  total_actual_minutes: number;
  days_completed: number;
  total_training_days: number;
  drills_completed: number;
  total_drills: number;
  completion_percentage: number;
  focus_area_breakdown: Record<string, number>;
  notes: string[];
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

// Training Planner API Functions

// Player Profiles
export async function createPlayerProfile(data: PlayerProfileCreate): Promise<PlayerProfile> {
  const response = await api.post('/api/training/profiles', data);
  return response.data;
}

export async function getPlayerProfile(profileId: number): Promise<PlayerProfile> {
  const response = await api.get(`/api/training/profiles/${profileId}`);
  return response.data;
}

export async function listPlayerProfiles(): Promise<PlayerProfile[]> {
  const response = await api.get('/api/training/profiles');
  return response.data;
}

export async function updatePlayerProfile(profileId: number, data: Partial<PlayerProfileCreate>): Promise<PlayerProfile> {
  const response = await api.patch(`/api/training/profiles/${profileId}`, data);
  return response.data;
}

export async function deletePlayerProfile(profileId: number): Promise<void> {
  await api.delete(`/api/training/profiles/${profileId}`);
}

// Training Plans
export async function createTrainingPlan(data: {
  player_id: number;
  week_start: string;
  focus_theme?: string;
  include_game_insights?: boolean;
}): Promise<{ id: number; player_id: number; status: PlanStatus; message: string }> {
  const response = await api.post('/api/training/plans', data);
  return response.data;
}

export async function getTrainingPlan(planId: number): Promise<TrainingPlan> {
  const response = await api.get(`/api/training/plans/${planId}`);
  return response.data;
}

export async function listTrainingPlans(playerId?: number, status?: PlanStatus): Promise<TrainingPlanSummary[]> {
  const params: Record<string, string | number> = {};
  if (playerId) params.player_id = playerId;
  if (status) params.status = status;
  const response = await api.get('/api/training/plans', { params });
  return response.data;
}

export async function deleteTrainingPlan(planId: number): Promise<void> {
  await api.delete(`/api/training/plans/${planId}`);
}

export async function getPlanProgress(planId: number): Promise<WeeklyProgress> {
  const response = await api.get(`/api/training/plans/${planId}/progress`);
  return response.data;
}

// Training Days
export async function getTrainingDay(dayId: number): Promise<TrainingDayWithPlan> {
  const response = await api.get(`/api/training/days/${dayId}`);
  return response.data;
}

export async function updateTrainingDay(dayId: number, data: {
  is_completed?: boolean;
  actual_duration_minutes?: number;
  notes?: string;
  is_game_day?: boolean;
}): Promise<TrainingDay> {
  const response = await api.patch(`/api/training/days/${dayId}`, data);
  return response.data;
}

// Planned Drills
export async function updatePlannedDrill(drillId: number, data: {
  is_completed?: boolean;
  actual_duration_minutes?: number;
  actual_sets?: number;
  actual_reps?: number;
  difficulty_rating?: number;
  player_notes?: string;
}): Promise<PlannedDrill> {
  const response = await api.patch(`/api/training/planned-drills/${drillId}`, data);
  return response.data;
}

// Drills Library
export async function listDrills(params?: {
  category?: DrillCategory;
  difficulty?: DrillDifficulty;
  search?: string;
}): Promise<Drill[]> {
  const response = await api.get('/api/training/drills', { params });
  return response.data;
}

export async function getDrill(drillId: number): Promise<Drill> {
  const response = await api.get(`/api/training/drills/${drillId}`);
  return response.data;
}

export async function seedDrills(): Promise<{ message: string; seeded: number; skipped: number }> {
  const response = await api.post('/api/training/drills/seed');
  return response.data;
}

// Export to Google Docs
export interface ExportInitResponse {
  authorization_url: string;
  message: string;
}

export interface ExportResultResponse {
  document_id: string;
  document_url: string;
  title: string;
  message: string;
}

export async function initGoogleDocsExport(planId: number): Promise<ExportInitResponse> {
  const response = await api.get(`/api/export/google-docs/init/${planId}`);
  return response.data;
}

export async function exportToGoogleDocs(
  planId: number,
  accessToken: string,
  refreshToken?: string
): Promise<ExportResultResponse> {
  const body: { access_token: string; refresh_token?: string } = { access_token: accessToken };
  if (refreshToken) {
    body.refresh_token = refreshToken;
  }
  const response = await api.post(`/api/export/google-docs/export/${planId}`, body);
  return response.data;
}

// Chat
export async function sendChatMessage(message: string, history?: { role: string; content: string }[]): Promise<{ reply: string }> {
  const response = await api.post('/api/chat/', { message, history });
  return response.data;
}

export default api;
