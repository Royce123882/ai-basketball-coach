import { create } from 'zustand';
import { Video, ShootingSession, Shot, ShootingReport } from '@/lib/api';

interface ShootingState {
  // Current video
  video: Video | null;
  setVideo: (video: Video | null) => void;

  // Current shooting session
  session: ShootingSession | null;
  setSession: (session: ShootingSession | null) => void;

  // Shooting report
  report: ShootingReport | null;
  setReport: (report: ShootingReport | null) => void;

  // Video player state
  currentTime: number;
  setCurrentTime: (time: number) => void;

  // Selected shot
  selectedShot: Shot | null;
  setSelectedShot: (shot: Shot | null) => void;

  // Upload state
  uploadProgress: number;
  setUploadProgress: (progress: number) => void;
  isUploading: boolean;
  setIsUploading: (isUploading: boolean) => void;

  // Analysis polling
  isPolling: boolean;
  setIsPolling: (isPolling: boolean) => void;

  // View mode
  viewMode: 'timeline' | 'report' | 'drills';
  setViewMode: (mode: 'timeline' | 'report' | 'drills') => void;

  // Reset state
  reset: () => void;
}

const initialState = {
  video: null,
  session: null,
  report: null,
  currentTime: 0,
  selectedShot: null,
  uploadProgress: 0,
  isUploading: false,
  isPolling: false,
  viewMode: 'timeline' as const,
};

export const useShootingStore = create<ShootingState>((set) => ({
  ...initialState,

  setVideo: (video) => set({ video }),
  setSession: (session) => set({ session }),
  setReport: (report) => set({ report }),
  setCurrentTime: (currentTime) => set({ currentTime }),
  setSelectedShot: (selectedShot) => set({ selectedShot }),
  setUploadProgress: (uploadProgress) => set({ uploadProgress }),
  setIsUploading: (isUploading) => set({ isUploading }),
  setIsPolling: (isPolling) => set({ isPolling }),
  setViewMode: (viewMode) => set({ viewMode }),

  reset: () => set(initialState),
}));
