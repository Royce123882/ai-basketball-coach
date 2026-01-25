'use client';

import { Shot } from '@/lib/api';

interface ShotCardProps {
  shot: Shot;
  isSelected: boolean;
  onClick: () => void;
}

function FormScoreBar({ score, label }: { score: number | null; label: string }) {
  if (score === null) return null;

  const getScoreColor = (s: number) => {
    if (s >= 0.8) return 'bg-green-500';
    if (s >= 0.6) return 'bg-yellow-500';
    if (s >= 0.4) return 'bg-orange-500';
    return 'bg-red-500';
  };

  return (
    <div className="flex items-center gap-2">
      <span className="text-xs text-gray-600 w-20 truncate">{label}</span>
      <div className="flex-1 h-2 bg-gray-200 rounded-full overflow-hidden">
        <div
          className={`h-full rounded-full transition-all ${getScoreColor(score)}`}
          style={{ width: `${score * 100}%` }}
        />
      </div>
      <span className="text-xs font-medium w-8 text-right">{(score * 100).toFixed(0)}%</span>
    </div>
  );
}

export default function ShotCard({ shot, isSelected, onClick }: ShotCardProps) {
  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const getResultBadge = () => {
    if (shot.result === 'made') {
      return (
        <span className="px-2 py-0.5 bg-green-100 text-green-700 text-xs font-medium rounded-full">
          Made
        </span>
      );
    }
    if (shot.result === 'missed_left') {
      return (
        <span className="px-2 py-0.5 bg-red-100 text-red-700 text-xs font-medium rounded-full">
          Missed Left
        </span>
      );
    }
    if (shot.result === 'missed_right') {
      return (
        <span className="px-2 py-0.5 bg-red-100 text-red-700 text-xs font-medium rounded-full">
          Missed Right
        </span>
      );
    }
    if (shot.result === 'missed_short') {
      return (
        <span className="px-2 py-0.5 bg-red-100 text-red-700 text-xs font-medium rounded-full">
          Missed Short
        </span>
      );
    }
    if (shot.result === 'missed_long') {
      return (
        <span className="px-2 py-0.5 bg-red-100 text-red-700 text-xs font-medium rounded-full">
          Missed Long
        </span>
      );
    }
    if (shot.result === 'missed_unknown') {
      return (
        <span className="px-2 py-0.5 bg-red-100 text-red-700 text-xs font-medium rounded-full">
          Missed
        </span>
      );
    }
    return (
      <span className="px-2 py-0.5 bg-gray-100 text-gray-700 text-xs font-medium rounded-full">
        Unknown
      </span>
    );
  };

  const getShotTypeBadge = () => {
    const typeLabels: Record<string, string> = {
      catch_and_shoot: 'Catch & Shoot',
      pull_up: 'Pull-Up',
      free_throw: 'Free Throw',
      floater: 'Floater',
      post_shot: 'Post Shot',
      layup: 'Layup',
      unknown: 'Shot',
    };
    return typeLabels[shot.shot_type] || 'Shot';
  };

  return (
    <div
      onClick={onClick}
      className={`p-4 rounded-lg border cursor-pointer transition-all ${
        isSelected
          ? 'border-orange-500 bg-orange-50 shadow-md'
          : 'border-gray-200 hover:border-orange-300 hover:bg-gray-50'
      }`}
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <span className="text-sm font-medium text-gray-500">
            {formatTime(shot.start_time)}
          </span>
          <span className="text-gray-300">|</span>
          <span className="text-sm text-gray-700">{getShotTypeBadge()}</span>
        </div>
        {getResultBadge()}
      </div>

      {/* Coaching Cue */}
      {shot.coaching_cue && (
        <div className="mb-3 p-2 bg-orange-100 rounded-lg">
          <p className="text-sm font-medium text-orange-800">
            {shot.coaching_cue}
          </p>
        </div>
      )}

      {/* Form Scores */}
      {shot.overall_form_score !== null && (
        <div className="space-y-1.5">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-medium text-gray-700">Form Score</span>
            <span className="text-sm font-bold text-gray-900">
              {(shot.overall_form_score * 100).toFixed(0)}%
            </span>
          </div>
          <FormScoreBar score={shot.stance_score} label="Stance" />
          <FormScoreBar score={shot.elbow_alignment_score} label="Elbow" />
          <FormScoreBar score={shot.release_point_score} label="Release" />
          <FormScoreBar score={shot.follow_through_score} label="Follow-through" />
          <FormScoreBar score={shot.balance_score} label="Balance" />
          <FormScoreBar score={shot.rhythm_score} label="Rhythm" />
        </div>
      )}

      {/* Notes (expandable on selection) */}
      {isSelected && (
        <div className="mt-3 pt-3 border-t border-gray-200 space-y-2">
          {shot.vision_description && (
            <div>
              <p className="text-xs font-medium text-gray-500 mb-1">Analysis</p>
              <p className="text-sm text-gray-700">{shot.vision_description}</p>
            </div>
          )}
          {shot.stance_note && (
            <p className="text-xs text-gray-600">
              <span className="font-medium">Stance:</span> {shot.stance_note}
            </p>
          )}
          {shot.elbow_alignment_note && (
            <p className="text-xs text-gray-600">
              <span className="font-medium">Elbow:</span> {shot.elbow_alignment_note}
            </p>
          )}
          {shot.follow_through_note && (
            <p className="text-xs text-gray-600">
              <span className="font-medium">Follow-through:</span> {shot.follow_through_note}
            </p>
          )}
        </div>
      )}
    </div>
  );
}
