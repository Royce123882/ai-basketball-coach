'use client';

import { useEffect, useState, useCallback } from 'react';
import { useParams, useRouter, useSearchParams } from 'next/navigation';
import Link from 'next/link';
import {
  getPlayerProfile,
  listTrainingPlans,
  createTrainingPlan,
  getTrainingPlan,
  deleteTrainingPlan,
  getPlanProgress,
  initGoogleDocsExport,
  TrainingPlan,
  TrainingPlanSummary,
  WeeklyProgress,
} from '@/lib/api';
import { useTrainingStore } from '@/stores/trainingStore';

const DAY_NAMES = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

export default function ProfileDetailPage() {
  const params = useParams();
  const router = useRouter();
  const searchParams = useSearchParams();
  const profileId = parseInt(params.profileId as string);
  const exportError = searchParams.get('export_error');

  const {
    profile,
    setProfile,
    currentPlan,
    setCurrentPlan,
    planSummaries,
    setPlanSummaries,
    progress,
    setProgress,
    isLoadingPlan,
    setIsLoadingPlan,
    isGeneratingPlan,
    setIsGeneratingPlan,
    isPolling,
    setIsPolling,
  } = useTrainingStore();

  const [error, setError] = useState<string | null>(null);
  const [showNewPlanForm, setShowNewPlanForm] = useState(false);
  const [focusTheme, setFocusTheme] = useState('');
  const [includeGameInsights, setIncludeGameInsights] = useState(true);
  const [isExporting, setIsExporting] = useState(false);

  // Get next Monday's date
  const getNextMonday = () => {
    const today = new Date();
    const dayOfWeek = today.getDay();
    const daysUntilMonday = dayOfWeek === 0 ? 1 : 8 - dayOfWeek;
    const nextMonday = new Date(today);
    nextMonday.setDate(today.getDate() + daysUntilMonday);
    return nextMonday.toISOString().split('T')[0];
  };

  const [weekStart, setWeekStart] = useState(getNextMonday());

  useEffect(() => {
    loadProfile();
    loadPlans();
  }, [profileId]);

  // Handle export error from URL params
  useEffect(() => {
    if (exportError) {
      setError(`Export failed: ${exportError}`);
      // Clean up the URL
      router.replace(`/training/${profileId}`);
    }
  }, [exportError, profileId, router]);

  // Poll for plan generation completion
  const pollPlanStatus = useCallback(async (planId: number) => {
    setIsPolling(true);
    const maxAttempts = 60; // 2 minutes max
    let attempts = 0;

    while (attempts < maxAttempts) {
      try {
        const plan = await getTrainingPlan(planId);

        if (plan.status === 'active' || plan.status === 'completed') {
          setCurrentPlan(plan);
          setIsGeneratingPlan(false);
          setIsPolling(false);

          // Load progress
          const progressData = await getPlanProgress(planId);
          setProgress(progressData);

          // Refresh plan summaries
          loadPlans();
          return;
        }

        if (plan.status === 'error') {
          setError(plan.error_message || 'Plan generation failed');
          setIsGeneratingPlan(false);
          setIsPolling(false);
          return;
        }

        // Still generating, wait and try again
        await new Promise((resolve) => setTimeout(resolve, 2000));
        attempts++;
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to check plan status');
        setIsGeneratingPlan(false);
        setIsPolling(false);
        return;
      }
    }

    setError('Plan generation timed out. Please try again.');
    setIsGeneratingPlan(false);
    setIsPolling(false);
  }, [setCurrentPlan, setProgress, setIsGeneratingPlan, setIsPolling]);

  async function loadProfile() {
    try {
      const data = await getPlayerProfile(profileId);
      setProfile(data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load profile');
    }
  }

  async function loadPlans() {
    try {
      const data = await listTrainingPlans(profileId);
      setPlanSummaries(data);

      // Load the most recent active plan if available
      const activePlan = data.find((p) => p.status === 'active');
      if (activePlan && !currentPlan) {
        await loadPlanDetails(activePlan.id);
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load training plans');
    }
  }

  async function loadPlanDetails(planId: number) {
    setIsLoadingPlan(true);
    try {
      const plan = await getTrainingPlan(planId);
      setCurrentPlan(plan);

      const progressData = await getPlanProgress(planId);
      setProgress(progressData);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load plan details');
    } finally {
      setIsLoadingPlan(false);
    }
  }

  async function handleCreatePlan(e: React.FormEvent) {
    e.preventDefault();
    setIsGeneratingPlan(true);
    setError(null);
    setShowNewPlanForm(false);

    try {
      const result = await createTrainingPlan({
        player_id: profileId,
        week_start: weekStart,
        focus_theme: focusTheme || undefined,
        include_game_insights: includeGameInsights,
      });

      // Start polling for completion
      pollPlanStatus(result.id);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create training plan');
      setIsGeneratingPlan(false);
    }
  }

  async function handleDeletePlan(planId: number) {
    if (!confirm('Are you sure you want to delete this training plan?')) {
      return;
    }

    try {
      await deleteTrainingPlan(planId);
      setPlanSummaries(planSummaries.filter((p) => p.id !== planId));
      if (currentPlan?.id === planId) {
        setCurrentPlan(null);
        setProgress(null);
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to delete plan');
    }
  }

  async function handleExportToGoogleDocs(planId: number) {
    setIsExporting(true);
    setError(null);

    try {
      const result = await initGoogleDocsExport(planId);
      // Redirect to Google OAuth
      window.location.href = result.authorization_url;
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to initiate export. Make sure Google API is configured.');
      setIsExporting(false);
    }
  }

  if (!profile) {
    return (
      <div className="min-h-[calc(100vh-4rem)] flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div className="min-h-[calc(100vh-4rem)] py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <Link
            href="/training"
            className="text-gray-500 hover:text-gray-700 text-sm mb-2 inline-flex items-center gap-1"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
            </svg>
            Back to Profiles
          </Link>
          <div className="flex items-start justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">{profile.name}</h1>
              <div className="mt-2 flex flex-wrap gap-2">
                <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                  {profile.position.replace('_', ' ')}
                </span>
                <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                  {profile.skill_level}
                </span>
              </div>
            </div>
            <button
              onClick={() => setShowNewPlanForm(true)}
              disabled={isGeneratingPlan}
              className="inline-flex items-center gap-2 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 transition-colors"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
              </svg>
              New Training Plan
            </button>
          </div>
        </div>

        {error && (
          <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
            {error}
            <button
              onClick={() => setError(null)}
              className="ml-2 text-red-500 hover:text-red-700"
            >
              Dismiss
            </button>
          </div>
        )}

        {/* New Plan Form */}
        {showNewPlanForm && (
          <div className="mb-6 bg-white rounded-xl shadow-lg p-6">
            <h2 className="text-xl font-semibold mb-4">Create New Training Plan</h2>
            <form onSubmit={handleCreatePlan} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Week Start Date
                </label>
                <input
                  type="date"
                  value={weekStart}
                  onChange={(e) => setWeekStart(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Focus Theme (optional)
                </label>
                <input
                  type="text"
                  value={focusTheme}
                  onChange={(e) => setFocusTheme(e.target.value)}
                  placeholder="e.g., Shot selection week, Ball handling focus"
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                />
              </div>
              <div className="flex items-center gap-2">
                <input
                  type="checkbox"
                  id="includeInsights"
                  checked={includeGameInsights}
                  onChange={(e) => setIncludeGameInsights(e.target.checked)}
                  className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                />
                <label htmlFor="includeInsights" className="text-sm text-gray-700">
                  Include insights from game film analysis
                </label>
              </div>
              <div className="flex gap-3">
                <button
                  type="submit"
                  className="flex-1 bg-primary-600 text-white py-2 px-4 rounded-lg hover:bg-primary-700 transition-colors"
                >
                  Generate Plan
                </button>
                <button
                  type="button"
                  onClick={() => setShowNewPlanForm(false)}
                  className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        )}

        {/* Generating Plan Indicator */}
        {isGeneratingPlan && (
          <div className="mb-6 bg-blue-50 rounded-xl p-6 text-center">
            <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-primary-600 mx-auto mb-4"></div>
            <h3 className="text-lg font-medium text-gray-900">Generating Your Training Plan</h3>
            <p className="text-gray-600 mt-1">
              Our AI is creating a personalized plan based on your profile and goals...
            </p>
          </div>
        )}

        {/* Main Content */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Plan List */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-xl shadow-md p-4">
              <h2 className="text-lg font-semibold mb-4">Training Plans</h2>
              {planSummaries.length === 0 ? (
                <p className="text-gray-500 text-sm">
                  No training plans yet. Create one to get started!
                </p>
              ) : (
                <div className="space-y-2">
                  {planSummaries.map((plan) => (
                    <div
                      key={plan.id}
                      className={`p-3 rounded-lg cursor-pointer transition-colors ${
                        currentPlan?.id === plan.id
                          ? 'bg-primary-50 border-2 border-primary-500'
                          : 'bg-gray-50 hover:bg-gray-100 border-2 border-transparent'
                      }`}
                      onClick={() => loadPlanDetails(plan.id)}
                    >
                      <div className="flex items-start justify-between">
                        <div className="flex-1 min-w-0">
                          <p className="font-medium text-gray-900 truncate">{plan.name}</p>
                          <p className="text-xs text-gray-500">
                            {new Date(plan.week_start).toLocaleDateString()} - {new Date(plan.week_end).toLocaleDateString()}
                          </p>
                          {plan.focus_theme && (
                            <p className="text-xs text-primary-600 mt-1">{plan.focus_theme}</p>
                          )}
                          <div className="mt-2 flex items-center gap-2">
                            <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${
                              plan.status === 'active' ? 'bg-green-100 text-green-800' :
                              plan.status === 'completed' ? 'bg-blue-100 text-blue-800' :
                              plan.status === 'generating' ? 'bg-yellow-100 text-yellow-800' :
                              'bg-gray-100 text-gray-800'
                            }`}>
                              {plan.status}
                            </span>
                            <span className="text-xs text-gray-500">
                              {plan.days_completed}/{plan.total_days} days
                            </span>
                          </div>
                        </div>
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            handleDeletePlan(plan.id);
                          }}
                          className="p-1 text-gray-400 hover:text-red-500 transition-colors"
                        >
                          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                          </svg>
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Plan Details */}
          <div className="lg:col-span-2">
            {isLoadingPlan ? (
              <div className="bg-white rounded-xl shadow-md p-8 text-center">
                <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-primary-600 mx-auto"></div>
                <p className="mt-4 text-gray-500">Loading plan details...</p>
              </div>
            ) : currentPlan ? (
              <div className="space-y-6">
                {/* Progress Summary */}
                {progress && (
                  <div className="bg-white rounded-xl shadow-md p-6">
                    <h3 className="text-lg font-semibold mb-4">Weekly Progress</h3>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                      <div className="text-center">
                        <p className="text-3xl font-bold text-primary-600">
                          {Math.round(progress.completion_percentage)}%
                        </p>
                        <p className="text-sm text-gray-500">Complete</p>
                      </div>
                      <div className="text-center">
                        <p className="text-3xl font-bold text-gray-900">
                          {progress.days_completed}/{progress.total_training_days}
                        </p>
                        <p className="text-sm text-gray-500">Days</p>
                      </div>
                      <div className="text-center">
                        <p className="text-3xl font-bold text-gray-900">
                          {progress.drills_completed}/{progress.total_drills}
                        </p>
                        <p className="text-sm text-gray-500">Drills</p>
                      </div>
                      <div className="text-center">
                        <p className="text-3xl font-bold text-gray-900">
                          {progress.total_actual_minutes}
                        </p>
                        <p className="text-sm text-gray-500">Minutes</p>
                      </div>
                    </div>
                    {/* Progress Bar */}
                    <div className="mt-4">
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div
                          className="bg-primary-600 h-2 rounded-full transition-all duration-300"
                          style={{ width: `${progress.completion_percentage}%` }}
                        ></div>
                      </div>
                    </div>
                  </div>
                )}

                {/* Plan Details */}
                <div className="bg-white rounded-xl shadow-md p-6">
                  <div className="flex items-start justify-between mb-4">
                    <div>
                      <h3 className="text-lg font-semibold">{currentPlan.name}</h3>
                      {currentPlan.focus_theme && (
                        <p className="text-primary-600">{currentPlan.focus_theme}</p>
                      )}
                    </div>
                    <div className="flex items-center gap-3">
                      <span className="text-sm text-gray-500">
                        {currentPlan.total_duration_minutes} min total
                      </span>
                      {(currentPlan.status === 'active' || currentPlan.status === 'completed') && (
                        <button
                          onClick={() => handleExportToGoogleDocs(currentPlan.id)}
                          disabled={isExporting}
                          className="inline-flex items-center gap-2 px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-lg hover:bg-blue-700 shadow-sm hover:shadow-md disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200"
                          title="Export to Google Docs"
                        >
                          {isExporting ? (
                            <svg className="animate-spin h-5 w-5" fill="none" viewBox="0 0 24 24">
                              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                            </svg>
                          ) : (
                            <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none">
                              <path d="M14 2H6C4.9 2 4 2.9 4 4V20C4 21.1 4.9 22 6 22H18C19.1 22 20 21.1 20 20V8L14 2Z" fill="white"/>
                              <path d="M14 2V8H20L14 2Z" fill="rgba(255,255,255,0.7)"/>
                              <path d="M8 13H16V14.5H8V13ZM8 16H13V17.5H8V16ZM8 10H16V11.5H8V10Z" fill="#4285F4"/>
                            </svg>
                          )}
                          {isExporting ? 'Exporting...' : 'Export'}
                        </button>
                      )}
                    </div>
                  </div>

                  {/* Game Insights */}
                  {currentPlan.game_film_insights && currentPlan.game_film_insights.length > 0 && (
                    <div className="mb-6 p-4 bg-yellow-50 rounded-lg">
                      <h4 className="text-sm font-medium text-yellow-800 mb-2">
                        Insights from Game Film
                      </h4>
                      <ul className="text-sm text-yellow-700 space-y-1">
                        {currentPlan.game_film_insights.map((insight, i) => (
                          <li key={i}>• {insight}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {/* Training Days */}
                  <div className="space-y-4">
                    {currentPlan.training_days.map((day) => (
                      <Link
                        key={day.id}
                        href={`/training/${profileId}/day/${day.id}`}
                        className={`block p-4 rounded-lg border-2 transition-colors ${
                          day.is_completed
                            ? 'bg-green-50 border-green-200'
                            : day.is_rest_day
                            ? 'bg-gray-50 border-gray-200'
                            : 'bg-white border-gray-200 hover:border-primary-300'
                        }`}
                      >
                        <div className="flex items-center justify-between">
                          <div>
                            <div className="flex items-center gap-2">
                              <span className="font-medium text-gray-900">
                                {DAY_NAMES[day.day_of_week]}
                              </span>
                              <span className="text-sm text-gray-500">
                                {new Date(day.date).toLocaleDateString()}
                              </span>
                              {day.is_completed && (
                                <svg className="w-5 h-5 text-green-500" fill="currentColor" viewBox="0 0 20 20">
                                  <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                                </svg>
                              )}
                            </div>
                            {day.is_rest_day ? (
                              <p className="text-sm text-gray-500 mt-1">Rest Day</p>
                            ) : (
                              <p className="text-sm text-gray-600 mt-1">
                                {day.focus_area} • {day.planned_drills.length} drills • {day.planned_duration_minutes} min
                              </p>
                            )}
                          </div>
                          {!day.is_rest_day && (
                            <svg className="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                            </svg>
                          )}
                        </div>
                      </Link>
                    ))}
                  </div>
                </div>
              </div>
            ) : (
              <div className="bg-white rounded-xl shadow-md p-8 text-center">
                <svg className="w-16 h-16 text-gray-300 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" />
                </svg>
                <h3 className="text-lg font-medium text-gray-900 mb-2">No Plan Selected</h3>
                <p className="text-gray-500">
                  Select a training plan from the list or create a new one.
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
