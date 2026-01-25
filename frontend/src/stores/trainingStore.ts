import { create } from 'zustand';
import { PlayerProfile, TrainingPlan, TrainingPlanSummary, WeeklyProgress, Drill } from '@/lib/api';

interface TrainingState {
  // Current player profile
  profile: PlayerProfile | null;
  setProfile: (profile: PlayerProfile | null) => void;

  // All profiles list
  profiles: PlayerProfile[];
  setProfiles: (profiles: PlayerProfile[]) => void;

  // Current training plan
  currentPlan: TrainingPlan | null;
  setCurrentPlan: (plan: TrainingPlan | null) => void;

  // Plan summaries list
  planSummaries: TrainingPlanSummary[];
  setPlanSummaries: (summaries: TrainingPlanSummary[]) => void;

  // Weekly progress
  progress: WeeklyProgress | null;
  setProgress: (progress: WeeklyProgress | null) => void;

  // Drill library
  drills: Drill[];
  setDrills: (drills: Drill[]) => void;

  // Selected training day (for detail view)
  selectedDayIndex: number | null;
  setSelectedDayIndex: (index: number | null) => void;

  // Loading states
  isLoadingProfile: boolean;
  setIsLoadingProfile: (loading: boolean) => void;
  isLoadingPlan: boolean;
  setIsLoadingPlan: (loading: boolean) => void;
  isGeneratingPlan: boolean;
  setIsGeneratingPlan: (generating: boolean) => void;

  // Plan generation polling
  isPolling: boolean;
  setIsPolling: (polling: boolean) => void;

  // Reset state
  reset: () => void;
}

const initialState = {
  profile: null,
  profiles: [],
  currentPlan: null,
  planSummaries: [],
  progress: null,
  drills: [],
  selectedDayIndex: null,
  isLoadingProfile: false,
  isLoadingPlan: false,
  isGeneratingPlan: false,
  isPolling: false,
};

export const useTrainingStore = create<TrainingState>((set) => ({
  ...initialState,

  setProfile: (profile) => set({ profile }),
  setProfiles: (profiles) => set({ profiles }),
  setCurrentPlan: (currentPlan) => set({ currentPlan }),
  setPlanSummaries: (planSummaries) => set({ planSummaries }),
  setProgress: (progress) => set({ progress }),
  setDrills: (drills) => set({ drills }),
  setSelectedDayIndex: (selectedDayIndex) => set({ selectedDayIndex }),
  setIsLoadingProfile: (isLoadingProfile) => set({ isLoadingProfile }),
  setIsLoadingPlan: (isLoadingPlan) => set({ isLoadingPlan }),
  setIsGeneratingPlan: (isGeneratingPlan) => set({ isGeneratingPlan }),
  setIsPolling: (isPolling) => set({ isPolling }),

  reset: () => set(initialState),
}));
