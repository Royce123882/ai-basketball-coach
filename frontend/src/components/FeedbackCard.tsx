'use client';

import { Possession } from '@/lib/api';
import clsx from 'clsx';

interface FeedbackCardProps {
  possession: Possession;
  isSelected: boolean;
  onClick: () => void;
}

function formatTime(seconds: number): string {
  const mins = Math.floor(seconds / 60);
  const secs = Math.floor(seconds % 60);
  return `${mins}:${secs.toString().padStart(2, '0')}`;
}

const possessionTypeLabels = {
  offense: 'Offense',
  defense: 'Defense',
  transition: 'Transition',
  dead_ball: 'Dead Ball',
};

const possessionTypeColors = {
  offense: 'bg-blue-100 text-blue-800',
  defense: 'bg-red-100 text-red-800',
  transition: 'bg-yellow-100 text-yellow-800',
  dead_ball: 'bg-gray-100 text-gray-800',
};

export default function FeedbackCard({
  possession,
  isSelected,
  onClick,
}: FeedbackCardProps) {
  return (
    <div
      className={clsx(
        'border rounded-lg p-4 cursor-pointer transition-all',
        isSelected
          ? 'border-primary-500 bg-primary-50 shadow-md'
          : 'border-gray-200 hover:border-gray-300 hover:shadow-sm'
      )}
      onClick={onClick}
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <span
            className={clsx(
              'px-2 py-1 rounded text-xs font-medium',
              possessionTypeColors[possession.possession_type]
            )}
          >
            {possessionTypeLabels[possession.possession_type]}
          </span>
          <span className="text-sm text-gray-500">
            {formatTime(possession.start_time)} -{' '}
            {formatTime(possession.end_time)}
          </span>
        </div>
        <button
          className="text-primary-600 hover:text-primary-700 text-sm font-medium"
          onClick={(e) => {
            e.stopPropagation();
            onClick();
          }}
        >
          Jump to
        </button>
      </div>

      {/* Vision description */}
      {possession.vision_description && (
        <p className="text-sm text-gray-600 mb-3 italic">
          &quot;{possession.vision_description}&quot;
        </p>
      )}

      {/* Feedbacks */}
      {possession.feedbacks.length > 0 ? (
        <div className="space-y-3">
          {possession.feedbacks.map((feedback) => (
            <div
              key={feedback.id}
              className={clsx(
                'p-3 rounded-lg',
                feedback.is_positive ? 'bg-green-50' : 'bg-amber-50'
              )}
            >
              <div className="flex items-start gap-2">
                <span className="text-lg">
                  {feedback.is_positive ? '✅' : '💡'}
                </span>
                <div className="flex-1">
                  <p className="font-medium text-gray-900">
                    {feedback.observation}
                  </p>
                  <p className="text-sm text-gray-600 mt-1">{feedback.reason}</p>
                  {feedback.alternative && (
                    <p className="text-sm text-primary-700 mt-2 font-medium">
                      Try: {feedback.alternative}
                    </p>
                  )}
                  {feedback.category && (
                    <span className="inline-block mt-2 px-2 py-0.5 bg-gray-100 text-gray-600 text-xs rounded">
                      {feedback.category}
                    </span>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <p className="text-sm text-gray-500 italic">No feedback for this possession</p>
      )}
    </div>
  );
}
