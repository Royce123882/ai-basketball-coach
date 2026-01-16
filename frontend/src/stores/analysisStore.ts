import { create } from 'zustand';
import { Video, Analysis, Possession, Summary } from '@/lib/api';

interface AnalysisState {
  // Current video
  video: Video | null;
  setVideo: (video: Video | null) => void;

  // Current analysis
  analysis: Analysis | null;
  setAnalysis: (analysis: Analysis | null) => void;

  // Summary
  summary: Summary | null;
  setSummary: (summary: Summary | null) => void;

  // Video player state
  currentTime: number;
  setCurrentTime: (time: number) => void;

  // Selected possession
  selectedPossession: Possession | null;
  setSelectedPossession: (possession: Possession | null) => void;

  // Upload state
  uploadProgress: number;
  setUploadProgress: (progress: number) => void;
  isUploading: boolean;
  setIsUploading: (isUploading: boolean) => void;

  // Analysis polling
  isPolling: boolean;
  setIsPolling: (isPolling: boolean) => void;

  // Reset state
  reset: () => void;
}

const initialState = {
  video: null,
  analysis: null,
  summary: null,
  currentTime: 0,
  selectedPossession: null,
  uploadProgress: 0,
  isUploading: false,
  isPolling: false,
};

export const useAnalysisStore = create<AnalysisState>((set) => ({
  ...initialState,

  setVideo: (video) => set({ video }),
  setAnalysis: (analysis) => set({ analysis }),
  setSummary: (summary) => set({ summary }),
  setCurrentTime: (currentTime) => set({ currentTime }),
  setSelectedPossession: (selectedPossession) => set({ selectedPossession }),
  setUploadProgress: (uploadProgress) => set({ uploadProgress }),
  setIsUploading: (isUploading) => set({ isUploading }),
  setIsPolling: (isPolling) => set({ isPolling }),

  reset: () => set(initialState),
}));
