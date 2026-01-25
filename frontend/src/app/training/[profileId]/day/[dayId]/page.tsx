'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import {
  getTrainingPlan,
  updateTrainingDay,
  updatePlannedDrill,
  TrainingDay,
  PlannedDrill,
} from '@/lib/api';

const DAY_NAMES = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

export default function TrainingDayPage() {
  const params = useParams();
  const router = useRouter();
  const profileId = params.profileId as string;
  const dayId = parseInt(params.dayId as string);

  const [day, setDay] = useState<TrainingDay | null>(null);
  const [planId, setPlanId] = useState<number | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [notes, setNotes] = useState('');
  const [isSavingNotes, setIsSavingNotes] = useState(false);

  useEffect(() => {
    loadDayData();
  }, [dayId]);

  async function loadDayData() {
    setIsLoading(true);
    try {
      // We need to find which plan contains this day
      // For now, we'll get all plans and search
      const { listTrainingPlans, getTrainingPlan } = await import('@/lib/api');
      const plans = await listTrainingPlans(parseInt(profileId));

      for (const plan of plans) {
        const fullPlan = await getTrainingPlan(plan.id);
        const foundDay = fullPlan.training_days.find((d) => d.id === dayId);
        if (foundDay) {
          setDay(foundDay);
          setPlanId(plan.id);
          setNotes(foundDay.notes || '');
          break;
        }
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load training day');
    } finally {
      setIsLoading(false);
    }
  }

  async function handleDrillComplete(drill: PlannedDrill) {
    try {
      const updated = await updatePlannedDrill(drill.id, {
        is_completed: !drill.is_completed,
      });

      // Update local state
      if (day) {
        setDay({
          ...day,
          planned_drills: day.planned_drills.map((d) =>
            d.id === drill.id ? updated : d
          ),
        });
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to update drill');
    }
  }

  async function handleDrillRating(drill: PlannedDrill, rating: number) {
    try {
      const updated = await updatePlannedDrill(drill.id, {
        difficulty_rating: rating,
      });

      if (day) {
        setDay({
          ...day,
          planned_drills: day.planned_drills.map((d) =>
            d.id === drill.id ? updated : d
          ),
        });
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to save rating');
    }
  }

  async function handleCompleteDay() {
    if (!day) return;

    try {
      const allDrillsComplete = day.planned_drills.every((d) => d.is_completed);
      const totalMinutes = day.planned_drills.reduce(
        (sum, d) => sum + (d.actual_duration_minutes || d.planned_duration_minutes),
        0
      );

      await updateTrainingDay(day.id, {
        is_completed: true,
        actual_duration_minutes: totalMinutes,
        notes: notes || undefined,
      });

      router.push(`/training/${profileId}`);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to complete day');
    }
  }

  async function handleSaveNotes() {
    if (!day) return;
    setIsSavingNotes(true);

    try {
      await updateTrainingDay(day.id, {
        notes: notes || undefined,
      });
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to save notes');
    } finally {
      setIsSavingNotes(false);
    }
  }

  if (isLoading) {
    return (
      <div className="min-h-[calc(100vh-4rem)] flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  if (!day) {
    return (
      <div className="min-h-[calc(100vh-4rem)] flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-xl font-semibold text-gray-900">Training day not found</h2>
          <Link href={`/training/${profileId}`} className="text-primary-600 hover:text-primary-700 mt-2 inline-block">
            Back to profile
          </Link>
        </div>
      </div>
    );
  }

  const completedDrills = day.planned_drills.filter((d) => d.is_completed).length;
  const totalDrills = day.planned_drills.length;
  const progressPercent = totalDrills > 0 ? (completedDrills / totalDrills) * 100 : 0;

  return (
    <div className="min-h-[calc(100vh-4rem)] py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-3xl mx-auto">
        {/* Header */}
        <div className="mb-6">
          <Link
            href={`/training/${profileId}`}
            className="text-gray-500 hover:text-gray-700 text-sm mb-2 inline-flex items-center gap-1"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
            </svg>
            Back to Training Plan
          </Link>

          <div className="bg-white rounded-xl shadow-md p-6">
            <div className="flex items-start justify-between">
              <div>
                <h1 className="text-2xl font-bold text-gray-900">
                  {DAY_NAMES[day.day_of_week]} Training
                </h1>
                <p className="text-gray-500">{new Date(day.date).toLocaleDateString()}</p>
                {day.focus_area && (
                  <p className="text-primary-600 font-medium mt-1">{day.focus_area}</p>
                )}
              </div>
              {day.is_completed && (
                <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-green-100 text-green-800">
                  Completed
                </span>
              )}
            </div>

            {/* Progress Bar */}
            <div className="mt-4">
              <div className="flex justify-between text-sm text-gray-500 mb-1">
                <span>{completedDrills} of {totalDrills} drills completed</span>
                <span>{Math.round(progressPercent)}%</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div
                  className="bg-primary-600 h-2 rounded-full transition-all duration-300"
                  style={{ width: `${progressPercent}%` }}
                ></div>
              </div>
            </div>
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

        {/* Drills */}
        <div className="space-y-4">
          {day.planned_drills
            .sort((a, b) => a.order_index - b.order_index)
            .map((drill, index) => (
              <div
                key={drill.id}
                className={`bg-white rounded-xl shadow-md overflow-hidden ${
                  drill.is_completed ? 'ring-2 ring-green-500' : ''
                }`}
              >
                <div className="p-6">
                  <div className="flex items-start gap-4">
                    {/* Checkbox */}
                    <button
                      onClick={() => handleDrillComplete(drill)}
                      className={`flex-shrink-0 w-8 h-8 rounded-full border-2 flex items-center justify-center transition-colors ${
                        drill.is_completed
                          ? 'bg-green-500 border-green-500 text-white'
                          : 'border-gray-300 hover:border-primary-500'
                      }`}
                    >
                      {drill.is_completed && (
                        <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                          <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                        </svg>
                      )}
                    </button>

                    {/* Content */}
                    <div className="flex-1">
                      <div className="flex items-start justify-between">
                        <div>
                          <h3 className={`text-lg font-semibold ${drill.is_completed ? 'text-gray-400 line-through' : 'text-gray-900'}`}>
                            {index + 1}. {drill.drill.name}
                          </h3>
                          <div className="flex items-center gap-3 mt-1 text-sm text-gray-500">
                            <span>{drill.planned_duration_minutes} min</span>
                            {drill.planned_sets && drill.planned_reps && (
                              <span>{drill.planned_sets} x {drill.planned_reps}</span>
                            )}
                            <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-gray-100">
                              {drill.drill.difficulty}
                            </span>
                          </div>
                        </div>
                        {drill.drill.coaching_cue && (
                          <div className="bg-yellow-50 px-3 py-1 rounded-lg">
                            <p className="text-sm font-medium text-yellow-800">
                              {drill.drill.coaching_cue}
                            </p>
                          </div>
                        )}
                      </div>

                      <p className="text-gray-600 mt-2">{drill.drill.description}</p>

                      {/* Instructions */}
                      <div className="mt-4 bg-gray-50 rounded-lg p-4">
                        <h4 className="text-sm font-medium text-gray-700 mb-2">Instructions</h4>
                        <div className="text-sm text-gray-600 whitespace-pre-line">
                          {drill.drill.instructions}
                        </div>
                      </div>

                      {/* Reason */}
                      {drill.reason && (
                        <div className="mt-3 text-sm">
                          <span className="font-medium text-gray-700">Why this drill: </span>
                          <span className="text-gray-600">{drill.reason}</span>
                        </div>
                      )}

                      {/* Equipment */}
                      {drill.drill.equipment_needed && drill.drill.equipment_needed.length > 0 && (
                        <div className="mt-3">
                          <span className="text-sm text-gray-500">Equipment: </span>
                          {drill.drill.equipment_needed.map((eq, i) => (
                            <span key={eq} className="text-sm text-gray-700">
                              {eq}{i < drill.drill.equipment_needed!.length - 1 ? ', ' : ''}
                            </span>
                          ))}
                        </div>
                      )}

                      {/* Difficulty Rating */}
                      {drill.is_completed && (
                        <div className="mt-4 pt-4 border-t border-gray-100">
                          <span className="text-sm font-medium text-gray-700">Rate difficulty: </span>
                          <div className="inline-flex gap-1 ml-2">
                            {[1, 2, 3, 4, 5].map((rating) => (
                              <button
                                key={rating}
                                onClick={() => handleDrillRating(drill, rating)}
                                className={`w-8 h-8 rounded-full text-sm font-medium transition-colors ${
                                  drill.difficulty_rating === rating
                                    ? 'bg-primary-600 text-white'
                                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                                }`}
                              >
                                {rating}
                              </button>
                            ))}
                          </div>
                          <span className="text-xs text-gray-400 ml-2">(1=Easy, 5=Hard)</span>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            ))}
        </div>

        {/* Notes Section */}
        <div className="mt-6 bg-white rounded-xl shadow-md p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-3">Session Notes</h3>
          <textarea
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            placeholder="How did the session go? Any adjustments needed?"
            rows={3}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
          />
          <button
            onClick={handleSaveNotes}
            disabled={isSavingNotes}
            className="mt-2 text-sm text-primary-600 hover:text-primary-700 disabled:opacity-50"
          >
            {isSavingNotes ? 'Saving...' : 'Save Notes'}
          </button>
        </div>

        {/* Complete Day Button */}
        {!day.is_completed && (
          <div className="mt-6">
            <button
              onClick={handleCompleteDay}
              disabled={completedDrills < totalDrills}
              className={`w-full py-3 px-4 rounded-lg font-medium transition-colors ${
                completedDrills >= totalDrills
                  ? 'bg-green-600 text-white hover:bg-green-700'
                  : 'bg-gray-200 text-gray-500 cursor-not-allowed'
              }`}
            >
              {completedDrills >= totalDrills
                ? 'Complete Training Day'
                : `Complete all ${totalDrills - completedDrills} remaining drills to finish`}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
