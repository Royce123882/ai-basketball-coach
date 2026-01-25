'use client';

import { useState } from 'react';
import { DrillRecommendation } from '@/lib/api';

interface DrillListProps {
  drills: DrillRecommendation[];
}

function DrillCard({ drill, rank }: { drill: DrillRecommendation; rank: number }) {
  const [isExpanded, setIsExpanded] = useState(false);

  const getPriorityBadge = () => {
    if (drill.priority === 1) {
      return (
        <span className="px-2 py-0.5 bg-red-100 text-red-700 text-xs font-medium rounded-full">
          High Priority
        </span>
      );
    }
    if (drill.priority === 2) {
      return (
        <span className="px-2 py-0.5 bg-orange-100 text-orange-700 text-xs font-medium rounded-full">
          Medium Priority
        </span>
      );
    }
    return (
      <span className="px-2 py-0.5 bg-gray-100 text-gray-700 text-xs font-medium rounded-full">
        Low Priority
      </span>
    );
  };

  const getCheckpointBadge = () => {
    if (!drill.form_checkpoint) return null;

    const checkpointLabels: Record<string, string> = {
      stance: 'Stance',
      elbow_alignment: 'Elbow',
      release_point: 'Release',
      follow_through: 'Follow-Through',
      balance: 'Balance',
      rhythm: 'Rhythm',
    };

    return (
      <span className="px-2 py-0.5 bg-blue-100 text-blue-700 text-xs font-medium rounded-full">
        {checkpointLabels[drill.form_checkpoint] || drill.form_checkpoint}
      </span>
    );
  };

  return (
    <div className="border rounded-lg overflow-hidden">
      {/* Header */}
      <div
        className="p-4 cursor-pointer hover:bg-gray-50 transition-colors"
        onClick={() => setIsExpanded(!isExpanded)}
      >
        <div className="flex items-start justify-between">
          <div className="flex items-start gap-3">
            <div className="w-8 h-8 bg-orange-100 rounded-full flex items-center justify-center flex-shrink-0">
              <span className="text-orange-600 font-bold text-sm">#{rank}</span>
            </div>
            <div>
              <h4 className="font-semibold text-gray-900">{drill.drill_name}</h4>
              <p className="text-sm text-gray-600 mt-0.5">{drill.addresses_issue}</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {getCheckpointBadge()}
            {getPriorityBadge()}
            <svg
              className={`w-5 h-5 text-gray-400 transition-transform ${
                isExpanded ? 'rotate-180' : ''
              }`}
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M19 9l-7 7-7-7"
              />
            </svg>
          </div>
        </div>
      </div>

      {/* Expanded Content */}
      {isExpanded && (
        <div className="px-4 pb-4 pt-0 border-t bg-gray-50">
          <div className="pt-3 space-y-3">
            {/* Description */}
            <div>
              <h5 className="text-xs font-medium text-gray-500 uppercase mb-1">
                Description
              </h5>
              <p className="text-sm text-gray-700">{drill.drill_description}</p>
            </div>

            {/* Setup Instructions */}
            {drill.setup_instructions && (
              <div>
                <h5 className="text-xs font-medium text-gray-500 uppercase mb-1">
                  How to Do It
                </h5>
                <p className="text-sm text-gray-700">{drill.setup_instructions}</p>
              </div>
            )}

            {/* Prescription */}
            <div className="flex items-center gap-4 pt-2">
              <div className="flex items-center gap-2">
                <span className="w-8 h-8 bg-orange-100 rounded-full flex items-center justify-center">
                  <span className="text-orange-600 font-bold text-sm">
                    {drill.reps_per_session}
                  </span>
                </span>
                <span className="text-sm text-gray-600">reps/session</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                  <span className="text-blue-600 font-bold text-sm">
                    {drill.sessions_per_week}x
                  </span>
                </span>
                <span className="text-sm text-gray-600">per week</span>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default function DrillList({ drills }: DrillListProps) {
  // Sort by priority
  const sortedDrills = [...drills].sort((a, b) => a.priority - b.priority);

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between mb-2">
        <h3 className="font-semibold text-gray-900">Recommended Drills</h3>
        <span className="text-sm text-gray-500">
          {drills.length} drill{drills.length !== 1 ? 's' : ''}
        </span>
      </div>

      {sortedDrills.length > 0 ? (
        <div className="space-y-3">
          {sortedDrills.map((drill, index) => (
            <DrillCard key={drill.id} drill={drill} rank={index + 1} />
          ))}
        </div>
      ) : (
        <div className="text-center py-8 text-gray-500">
          <p>No drills recommended yet.</p>
          <p className="text-sm mt-1">Complete the analysis to see drill recommendations.</p>
        </div>
      )}

      {/* Tips */}
      <div className="mt-4 p-3 bg-blue-50 rounded-lg">
        <h4 className="text-sm font-medium text-blue-800 mb-1">Training Tips</h4>
        <ul className="text-xs text-blue-700 space-y-1">
          <li>- Focus on one drill at a time for best results</li>
          <li>- Quality over quantity - slow is smooth, smooth is fast</li>
          <li>- Record yourself and compare to track progress</li>
        </ul>
      </div>
    </div>
  );
}
