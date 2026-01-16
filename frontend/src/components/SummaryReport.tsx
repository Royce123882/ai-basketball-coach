'use client';

import { Summary } from '@/lib/api';

interface SummaryReportProps {
  summary: Summary;
}

export default function SummaryReport({ summary }: SummaryReportProps) {
  return (
    <div className="space-y-6">
      {/* Stats Overview */}
      <div className="grid grid-cols-3 gap-4">
        <div className="text-center p-4 bg-gray-50 rounded-lg">
          <p className="text-3xl font-bold text-gray-900">
            {summary.total_possessions}
          </p>
          <p className="text-sm text-gray-600">Possessions</p>
        </div>
        <div className="text-center p-4 bg-green-50 rounded-lg">
          <p className="text-3xl font-bold text-green-600">
            {summary.positive_feedback_count}
          </p>
          <p className="text-sm text-gray-600">Positives</p>
        </div>
        <div className="text-center p-4 bg-amber-50 rounded-lg">
          <p className="text-3xl font-bold text-amber-600">
            {summary.improvement_feedback_count}
          </p>
          <p className="text-sm text-gray-600">Improvements</p>
        </div>
      </div>

      {/* Strengths */}
      <div className="bg-green-50 rounded-lg p-4">
        <h3 className="font-semibold text-green-800 mb-3 flex items-center gap-2">
          <span className="text-xl">💪</span>
          What You Did Well
        </h3>
        <ul className="space-y-2">
          {summary.strengths.map((strength, index) => (
            <li key={index} className="flex items-start gap-2">
              <span className="text-green-600 mt-0.5">✓</span>
              <span className="text-gray-700">{strength}</span>
            </li>
          ))}
        </ul>
      </div>

      {/* Improvements */}
      <div className="bg-amber-50 rounded-lg p-4">
        <h3 className="font-semibold text-amber-800 mb-3 flex items-center gap-2">
          <span className="text-xl">📈</span>
          Areas to Improve
        </h3>
        <ul className="space-y-2">
          {summary.improvements.map((improvement, index) => (
            <li key={index} className="flex items-start gap-2">
              <span className="text-amber-600 mt-0.5">→</span>
              <span className="text-gray-700">{improvement}</span>
            </li>
          ))}
        </ul>
      </div>

      {/* Focus */}
      <div className="bg-primary-50 rounded-lg p-4 border-2 border-primary-200">
        <h3 className="font-semibold text-primary-800 mb-2 flex items-center gap-2">
          <span className="text-xl">🎯</span>
          Focus for Next Game
        </h3>
        <p className="text-lg text-gray-800 font-medium">{summary.focus}</p>
      </div>
    </div>
  );
}
