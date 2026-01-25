'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import {
  listPlayerProfiles,
  createPlayerProfile,
  deletePlayerProfile,
  seedDrills,
  PlayerProfile,
  PlayerProfileCreate,
  Position,
  SkillLevel,
  TrainingGoal,
} from '@/lib/api';
import { useTrainingStore } from '@/stores/trainingStore';

const POSITIONS: { value: Position; label: string }[] = [
  { value: 'point_guard', label: 'Point Guard' },
  { value: 'shooting_guard', label: 'Shooting Guard' },
  { value: 'small_forward', label: 'Small Forward' },
  { value: 'power_forward', label: 'Power Forward' },
  { value: 'center', label: 'Center' },
  { value: 'wing', label: 'Wing (Guard/Forward)' },
  { value: 'big', label: 'Big (Forward/Center)' },
];

const SKILL_LEVELS: { value: SkillLevel; label: string }[] = [
  { value: 'beginner', label: 'Beginner' },
  { value: 'intermediate', label: 'Intermediate' },
  { value: 'advanced', label: 'Advanced' },
  { value: 'competitive', label: 'Competitive' },
];

const TRAINING_GOALS: { value: TrainingGoal; label: string }[] = [
  { value: 'shooting', label: 'Shooting' },
  { value: 'ball_handling', label: 'Ball Handling' },
  { value: 'defense', label: 'Defense' },
  { value: 'conditioning', label: 'Conditioning' },
  { value: 'court_vision', label: 'Court Vision' },
  { value: 'finishing', label: 'Finishing' },
  { value: 'rebounding', label: 'Rebounding' },
];

export default function TrainingPage() {
  const router = useRouter();
  const { profiles, setProfiles, setProfile } = useTrainingStore();
  const [isLoading, setIsLoading] = useState(true);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [isCreating, setIsCreating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Form state
  const [formData, setFormData] = useState<PlayerProfileCreate>({
    name: '',
    position: 'point_guard',
    skill_level: 'intermediate',
    primary_goals: [],
    training_days_per_week: 4,
    minutes_per_session: 60,
  });

  useEffect(() => {
    loadProfiles();
    // Seed drills on first load
    seedDrills().catch(() => {});
  }, []);

  async function loadProfiles() {
    setIsLoading(true);
    try {
      const data = await listPlayerProfiles();
      setProfiles(data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load profiles');
    } finally {
      setIsLoading(false);
    }
  }

  async function handleCreateProfile(e: React.FormEvent) {
    e.preventDefault();
    setIsCreating(true);
    setError(null);

    try {
      const newProfile = await createPlayerProfile(formData);
      setProfiles([newProfile, ...profiles]);
      setProfile(newProfile);
      router.push(`/training/${newProfile.id}`);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create profile');
      setIsCreating(false);
    }
  }

  async function handleDeleteProfile(id: number, e: React.MouseEvent) {
    e.stopPropagation();
    if (!confirm('Are you sure you want to delete this profile? All training plans will also be deleted.')) {
      return;
    }

    try {
      await deletePlayerProfile(id);
      setProfiles(profiles.filter((p) => p.id !== id));
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to delete profile');
    }
  }

  function handleSelectProfile(profile: PlayerProfile) {
    setProfile(profile);
    router.push(`/training/${profile.id}`);
  }

  function toggleGoal(goal: TrainingGoal) {
    const goals = formData.primary_goals || [];
    if (goals.includes(goal)) {
      setFormData({
        ...formData,
        primary_goals: goals.filter((g) => g !== goal),
      });
    } else if (goals.length < 3) {
      setFormData({
        ...formData,
        primary_goals: [...goals, goal],
      });
    }
  }

  return (
    <div className="max-w-4xl mx-auto py-12 px-4">
      <div className="flex items-center justify-between mb-2">
        <h1 className="text-3xl font-bold text-gray-900">
          Training Planner
        </h1>
        <Link
          href="/"
          className="text-gray-500 hover:text-gray-700 transition-colors"
        >
          Back to Home
        </Link>
      </div>
      <p className="text-gray-600 mb-8">
        Create personalized weekly training plans based on your goals and game insights.
      </p>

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

      {/* Create Profile Form or Profile Selection */}
      {!showCreateForm && !isLoading && profiles.length === 0 && (
        <div className="space-y-6">
          {/* Create Profile Card */}
          <div
            onClick={() => setShowCreateForm(true)}
            className="border-2 border-dashed border-gray-300 rounded-xl p-8 text-center hover:border-primary-500 hover:bg-primary-50/30 transition-all cursor-pointer"
          >
            <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <svg className="w-8 h-8 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
              </svg>
            </div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Create Your Player Profile</h3>
            <p className="text-gray-500">Set up your profile to get personalized training plans</p>
          </div>
        </div>
      )}

      {/* Existing Profiles */}
      {!showCreateForm && !isLoading && profiles.length > 0 && (
        <div className="space-y-6">
          {/* Create New Profile Button */}
          <button
            onClick={() => setShowCreateForm(true)}
            className="w-full flex items-center justify-center gap-3 bg-white hover:bg-gray-50 border-2 border-gray-200 hover:border-primary-300 text-gray-700 font-medium py-4 px-6 rounded-xl transition-all"
          >
            <svg className="w-6 h-6 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
            </svg>
            <span>Create New Profile</span>
          </button>

          {/* Divider */}
          <div className="relative">
            <div className="absolute inset-0 flex items-center">
              <div className="w-full border-t border-gray-200" />
            </div>
            <div className="relative flex justify-center text-sm">
              <span className="px-4 bg-gradient-to-b from-gray-50 to-gray-100 text-gray-500">
                or select existing profile
              </span>
            </div>
          </div>

          {/* Profile Cards */}
          <div className="space-y-4">
            {profiles.map((profile) => (
              <div
                key={profile.id}
                onClick={() => handleSelectProfile(profile)}
                className="bg-white rounded-xl p-6 shadow-md hover:shadow-lg transition-all cursor-pointer border border-gray-100 hover:border-primary-200"
              >
                <div className="flex items-start justify-between">
                  <div className="flex items-start gap-4">
                    <div className="flex-shrink-0 w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center">
                      <span className="text-2xl">🏀</span>
                    </div>
                    <div>
                      <h3 className="font-semibold text-lg text-gray-900">{profile.name}</h3>
                      <div className="mt-1 flex flex-wrap gap-2">
                        <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                          {POSITIONS.find((p) => p.value === profile.position)?.label || profile.position}
                        </span>
                        <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                          {SKILL_LEVELS.find((l) => l.value === profile.skill_level)?.label || profile.skill_level}
                        </span>
                        <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-purple-100 text-purple-800">
                          {profile.training_days_per_week} days/week
                        </span>
                      </div>
                      {profile.primary_goals.length > 0 && (
                        <p className="mt-2 text-sm text-gray-500">
                          Goals: {profile.primary_goals.map(g => g.replace('_', ' ')).join(', ')}
                        </p>
                      )}
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <button
                      onClick={(e) => handleDeleteProfile(profile.id, e)}
                      className="p-2 text-gray-400 hover:text-red-500 transition-colors"
                      title="Delete profile"
                    >
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                      </svg>
                    </button>
                    <svg className="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                    </svg>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Loading State */}
      {isLoading && (
        <div className="bg-white rounded-xl p-6 shadow-md">
          <div className="flex items-center justify-center gap-3">
            <div className="animate-spin h-5 w-5 border-2 border-gray-300 border-t-primary-600 rounded-full" />
            <span className="text-gray-600">Loading profiles...</span>
          </div>
        </div>
      )}

      {/* Create Profile Form */}
      {showCreateForm && (
        <div className="bg-white rounded-xl p-6 shadow-md">
          <div className="flex items-center gap-4 mb-6">
            <div className="flex-shrink-0 w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center">
              <svg className="w-6 h-6 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
              </svg>
            </div>
            <div>
              <h2 className="text-xl font-semibold text-gray-900">Create Player Profile</h2>
              <p className="text-gray-500 text-sm">Set up your training preferences</p>
            </div>
          </div>

          <form onSubmit={handleCreateProfile} className="space-y-5">
            {/* Name */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Player Name
              </label>
              <input
                type="text"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                required
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                placeholder="Enter your name"
              />
            </div>

            {/* Position & Skill Level */}
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Position
                </label>
                <select
                  value={formData.position}
                  onChange={(e) => setFormData({ ...formData, position: e.target.value as Position })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                >
                  {POSITIONS.map((pos) => (
                    <option key={pos.value} value={pos.value}>
                      {pos.label}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Skill Level
                </label>
                <select
                  value={formData.skill_level}
                  onChange={(e) => setFormData({ ...formData, skill_level: e.target.value as SkillLevel })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                >
                  {SKILL_LEVELS.map((level) => (
                    <option key={level.value} value={level.value}>
                      {level.label}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {/* Training Goals */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Training Goals (select up to 3)
              </label>
              <div className="flex flex-wrap gap-2">
                {TRAINING_GOALS.map((goal) => (
                  <button
                    key={goal.value}
                    type="button"
                    onClick={() => toggleGoal(goal.value)}
                    className={`px-3 py-1.5 rounded-full text-sm font-medium transition-colors ${
                      formData.primary_goals?.includes(goal.value)
                        ? 'bg-primary-600 text-white'
                        : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                    }`}
                  >
                    {goal.label}
                  </button>
                ))}
              </div>
            </div>

            {/* Training Schedule */}
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Days per Week
                </label>
                <select
                  value={formData.training_days_per_week}
                  onChange={(e) => setFormData({ ...formData, training_days_per_week: parseInt(e.target.value) })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                >
                  {[1, 2, 3, 4, 5, 6, 7].map((n) => (
                    <option key={n} value={n}>
                      {n} {n === 1 ? 'day' : 'days'}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Minutes per Session
                </label>
                <select
                  value={formData.minutes_per_session}
                  onChange={(e) => setFormData({ ...formData, minutes_per_session: parseInt(e.target.value) })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                >
                  {[30, 45, 60, 75, 90, 120].map((n) => (
                    <option key={n} value={n}>
                      {n} minutes
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {/* Buttons */}
            <div className="flex gap-3 pt-2">
              <button
                type="submit"
                disabled={isCreating || !formData.name}
                className="flex-1 inline-flex items-center justify-center gap-2 bg-primary-600 hover:bg-primary-700 disabled:bg-gray-400 text-white font-semibold py-3 px-6 rounded-lg transition-colors"
              >
                {isCreating ? (
                  <>
                    <div className="animate-spin h-5 w-5 border-2 border-white border-t-transparent rounded-full" />
                    <span>Creating...</span>
                  </>
                ) : (
                  <>
                    <span>Create Profile & Continue</span>
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14 5l7 7m0 0l-7 7m7-7H3" />
                    </svg>
                  </>
                )}
              </button>
              <button
                type="button"
                onClick={() => setShowCreateForm(false)}
                className="px-6 py-3 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors font-medium"
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Instructions */}
      <div className="mt-8 bg-gray-50 rounded-xl p-6">
        <h3 className="font-semibold text-lg mb-4">How It Works</h3>
        <ul className="space-y-2 text-gray-600">
          <li className="flex items-center gap-2">
            <span className="text-primary-500">1.</span>
            Create your player profile with position and goals
          </li>
          <li className="flex items-center gap-2">
            <span className="text-primary-500">2.</span>
            Generate AI-powered weekly training plans
          </li>
          <li className="flex items-center gap-2">
            <span className="text-primary-500">3.</span>
            Track your progress and complete daily drills
          </li>
          <li className="flex items-center gap-2">
            <span className="text-primary-500">4.</span>
            Get insights from your game film analysis
          </li>
        </ul>
      </div>
    </div>
  );
}
