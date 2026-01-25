'use client';

import { ShootingReport } from '@/lib/api';

interface ShootingReportViewProps {
  report: ShootingReport;
}

function FormScoreDisplay({ label, score }: { label: string; score: number | null }) {
  if (score === null) return null;

  const getScoreColor = (s: number) => {
    if (s >= 0.8) return 'text-green-600';
    if (s >= 0.6) return 'text-yellow-600';
    if (s >= 0.4) return 'text-orange-600';
    return 'text-red-600';
  };

  return (
    <div className="flex items-center justify-between py-1">
      <span className="text-gray-600">{label}</span>
      <span className={`font-semibold ${getScoreColor(score)}`}>
        {(score * 100).toFixed(0)}%
      </span>
    </div>
  );
}

export default function ShootingReportView({ report }: ShootingReportViewProps) {
  return (
    <div className="space-y-6">
      {/* Stats Summary */}
      <div className="grid grid-cols-3 gap-3">
        <div className="text-center p-3 bg-gray-50 rounded-lg">
          <div className="text-2xl font-bold text-gray-900">{report.total_shots}</div>
          <div className="text-xs text-gray-500">Total Shots</div>
        </div>
        <div className="text-center p-3 bg-green-50 rounded-lg">
          <div className="text-2xl font-bold text-green-600">{report.shots_made}</div>
          <div className="text-xs text-gray-500">Made</div>
        </div>
        <div className="text-center p-3 bg-orange-50 rounded-lg">
          <div className="text-2xl font-bold text-orange-600">
            {report.shooting_percentage.toFixed(0)}%
          </div>
          <div className="text-xs text-gray-500">Accuracy</div>
        </div>
      </div>

      {/* Miss Pattern */}
      {report.miss_pattern.total_misses > 0 && (
        <div>
          <h4 className="font-semibold text-gray-900 mb-2">Miss Pattern</h4>
          <div className="grid grid-cols-4 gap-2 text-center text-sm">
            <div className="p-2 bg-gray-100 rounded">
              <div className="font-medium">{report.miss_pattern.left_percentage.toFixed(0)}%</div>
              <div className="text-xs text-gray-500">Left</div>
            </div>
            <div className="p-2 bg-gray-100 rounded">
              <div className="font-medium">{report.miss_pattern.right_percentage.toFixed(0)}%</div>
              <div className="text-xs text-gray-500">Right</div>
            </div>
            <div className="p-2 bg-gray-100 rounded">
              <div className="font-medium">{report.miss_pattern.short_percentage.toFixed(0)}%</div>
              <div className="text-xs text-gray-500">Short</div>
            </div>
            <div className="p-2 bg-gray-100 rounded">
              <div className="font-medium">{report.miss_pattern.long_percentage.toFixed(0)}%</div>
              <div className="text-xs text-gray-500">Long</div>
            </div>
          </div>
          {report.miss_pattern.primary_miss_direction && (
            <p className="mt-2 text-sm text-gray-600">
              Primary miss tendency: <span className="font-medium text-red-600">
                {report.miss_pattern.primary_miss_direction}
              </span>
            </p>
          )}
        </div>
      )}

      {/* Average Form Scores */}
      <div>
        <h4 className="font-semibold text-gray-900 mb-2">Average Form Scores</h4>
        <div className="bg-gray-50 rounded-lg p-3 space-y-1">
          <FormScoreDisplay
            label="Stance"
            score={report.average_form_scores.stance?.score ?? null}
          />
          <FormScoreDisplay
            label="Elbow Alignment"
            score={report.average_form_scores.elbow_alignment?.score ?? null}
          />
          <FormScoreDisplay
            label="Release Point"
            score={report.average_form_scores.release_point?.score ?? null}
          />
          <FormScoreDisplay
            label="Follow-Through"
            score={report.average_form_scores.follow_through?.score ?? null}
          />
          <FormScoreDisplay
            label="Balance"
            score={report.average_form_scores.balance?.score ?? null}
          />
          <FormScoreDisplay
            label="Rhythm"
            score={report.average_form_scores.rhythm?.score ?? null}
          />
        </div>
      </div>

      {/* Strengths */}
      {report.form_strengths.length > 0 && (
        <div>
          <h4 className="font-semibold text-gray-900 mb-2 flex items-center gap-2">
            <span className="text-green-500">+</span>
            Strengths
          </h4>
          <ul className="space-y-2">
            {report.form_strengths.map((strength, idx) => (
              <li key={idx} className="flex items-start gap-2 text-sm">
                <span className="text-green-500 mt-0.5">+</span>
                <span className="text-gray-700">{strength}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Weaknesses */}
      {report.form_weaknesses.length > 0 && (
        <div>
          <h4 className="font-semibold text-gray-900 mb-2 flex items-center gap-2">
            <span className="text-orange-500">!</span>
            Areas to Improve
          </h4>
          <ul className="space-y-2">
            {report.form_weaknesses.map((weakness, idx) => (
              <li key={idx} className="flex items-start gap-2 text-sm">
                <span className="text-orange-500 mt-0.5">!</span>
                <span className="text-gray-700">{weakness}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Primary Focus */}
      {report.primary_focus && (
        <div className="p-4 bg-orange-50 border border-orange-200 rounded-lg">
          <h4 className="font-semibold text-orange-800 mb-1">Primary Focus</h4>
          <p className="text-orange-700">{report.primary_focus}</p>
        </div>
      )}

      {/* Coaching Cues */}
      {report.coaching_cues.length > 0 && (
        <div>
          <h4 className="font-semibold text-gray-900 mb-2">Coaching Cues</h4>
          <div className="flex flex-wrap gap-2">
            {report.coaching_cues.map((cue, idx) => (
              <span
                key={idx}
                className="px-3 py-1 bg-blue-100 text-blue-800 text-sm font-medium rounded-full"
              >
                {cue}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
