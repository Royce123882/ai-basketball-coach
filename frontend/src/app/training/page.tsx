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
  const [seedingDrills, setSeedingDrills] = useState(false);
  const [seedMessage, setSeedMessage] = useState<string | null>(null);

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
      setShowCreateForm(false);
      setFormData({
        name: '',
        position: 'point_guard',
        skill_level: 'intermediate',
        primary_goals: [],
        training_days_per_week: 4,
        minutes_per_session: 60,
      });
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create profile');
    } finally {
      setIsCreating(false);
    }
  }

  async function handleDeleteProfile(id: number) {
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

  async function handleSeedDrills() {
    setSeedingDrills(true);
    setSeedMessage(null);
    try {
      const result = await seedDrills();
      setSeedMessage(result.message);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to seed drills');
    } finally {
      setSeedingDrills(false);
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
    <div className="min-h-[calc(100vh-4rem)] py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            AI Training Planner
          </h1>
          <p className="text-gray-600">
            Create personalized weekly training plans based on your goals and game insights.
          </p>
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

        {seedMessage && (
          <div className="mb-6 p-4 bg-green-50 border border-green-200 rounded-lg text-green-700">
            {seedMessage}
            <button
              onClick={() => setSeedMessage(null)}
              className="ml-2 text-green-500 hover:text-green-700"
            >
              Dismiss
            </button>
          </div>
        )}

        {/* Seed Drills Button */}
        <div className="mb-6 flex justify-end">
          <button
            onClick={handleSeedDrills}
            disabled={seedingDrills}
            className="text-sm text-gray-500 hover:text-gray-700 disabled:opacity-50"
          >
            {seedingDrills ? 'Seeding...' : 'Seed Drill Library'}
          </button>
        </div>

        {/* Create Profile Button */}
        {!showCreateForm && (
          <button
            onClick={() => setShowCreateForm(true)}
            className="w-full mb-6 p-4 border-2 border-dashed border-gray-300 rounded-lg text-gray-500 hover:border-primary-500 hover:text-primary-600 transition-colors flex items-center justify-center gap-2"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
            </svg>
            Create New Player Profile
          </button>
        )}

        {/* Create Profile Form */}
        {showCreateForm && (
          <div className="mb-6 bg-white rounded-xl shadow-lg p-6">
            <h2 className="text-xl font-semibold mb-4">Create Player Profile</h2>
            <form onSubmit={handleCreateProfile} className="space-y-4">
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

              {/* Position */}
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

              {/* Skill Level */}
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
                      className={`px-3 py-1 rounded-full text-sm transition-colors ${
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
                  className="flex-1 bg-primary-600 text-white py-2 px-4 rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                >
                  {isCreating ? 'Creating...' : 'Create Profile'}
                </button>
                <button
                  type="button"
                  onClick={() => setShowCreateForm(false)}
                  className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        )}

        {/* Profiles List */}
        {isLoading ? (
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
            <p className="mt-4 text-gray-500">Loading profiles...</p>
          </div>
        ) : profiles.length === 0 ? (
          <div className="text-center py-12 bg-white rounded-xl shadow">
            <svg className="w-16 h-16 text-gray-300 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
            </svg>
            <h3 className="text-lg font-medium text-gray-900 mb-2">No Player Profiles</h3>
            <p className="text-gray-500 mb-4">Create your first player profile to get started.</p>
          </div>
        ) : (
          <div className="space-y-4">
            <h2 className="text-lg font-semibold text-gray-900">Your Profiles</h2>
            {profiles.map((profile) => (
              <div
                key={profile.id}
                className="bg-white rounded-xl shadow-md hover:shadow-lg transition-shadow overflow-hidden"
              >
                <div className="p-6">
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <h3 className="text-xl font-semibold text-gray-900">{profile.name}</h3>
                      <div className="mt-2 flex flex-wrap gap-2">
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
                        <div className="mt-3">
                          <span className="text-sm text-gray-500">Goals: </span>
                          {profile.primary_goals.map((goal, i) => (
                            <span key={goal} className="text-sm text-gray-700">
                              {goal.replace('_', ' ')}
                              {i < profile.primary_goals.length - 1 ? ', ' : ''}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                    <div className="flex gap-2 ml-4">
                      <button
                        onClick={() => handleSelectProfile(profile)}
                        className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
                      >
                        Open
                      </button>
                      <button
                        onClick={() => handleDeleteProfile(profile.id)}
                        className="p-2 text-gray-400 hover:text-red-500 transition-colors"
                        title="Delete profile"
                      >
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                        </svg>
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Back to Home */}
        <div className="mt-8 text-center">
          <Link
            href="/"
            className="text-gray-500 hover:text-gray-700 transition-colors"
          >
            Back to Home
          </Link>
        </div>
      </div>
    </div>
  );
}
