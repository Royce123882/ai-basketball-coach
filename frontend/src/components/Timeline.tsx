'use client';

import { Possession } from '@/lib/api';
import clsx from 'clsx';

interface TimelineProps {
  duration: number;
  possessions: Possession[];
  currentTime: number;
  selectedPossession: Possession | null;
  onSeek: (time: number) => void;
  onSelectPossession: (possession: Possession) => void;
}

function formatTime(seconds: number): string {
  const mins = Math.floor(seconds / 60);
  const secs = Math.floor(seconds % 60);
  return `${mins}:${secs.toString().padStart(2, '0')}`;
}

const possessionTypeColors = {
  offense: 'bg-blue-500',
  defense: 'bg-red-500',
  transition: 'bg-yellow-500',
  dead_ball: 'bg-gray-400',
};

export default function Timeline({
  duration,
  possessions,
  currentTime,
  selectedPossession,
  onSeek,
  onSelectPossession,
}: TimelineProps) {
  const handleClick = (e: React.MouseEvent<HTMLDivElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const percentage = x / rect.width;
    const time = percentage * duration;
    onSeek(time);
  };

  return (
    <div className="space-y-3">
      {/* Timeline bar */}
      <div
        className="relative h-10 bg-gray-200 rounded-lg cursor-pointer overflow-hidden"
        onClick={handleClick}
      >
        {/* Possession markers */}
        {possessions.map((possession) => {
          const startPercent = (possession.start_time / duration) * 100;
          const widthPercent =
            ((possession.end_time - possession.start_time) / duration) * 100;

          return (
            <div
              key={possession.id}
              className={clsx(
                'absolute top-0 h-full opacity-70 hover:opacity-100 transition-opacity cursor-pointer',
                possessionTypeColors[possession.possession_type],
                selectedPossession?.id === possession.id &&
                  'ring-2 ring-white ring-inset opacity-100'
              )}
              style={{
                left: `${startPercent}%`,
                width: `${Math.max(widthPercent, 1)}%`,
              }}
              onClick={(e) => {
                e.stopPropagation();
                onSelectPossession(possession);
                onSeek(possession.start_time);
              }}
              title={`${possession.possession_type} (${formatTime(possession.start_time)} - ${formatTime(possession.end_time)})`}
            />
          );
        })}

        {/* Current time indicator */}
        <div
          className="absolute top-0 w-0.5 h-full bg-white shadow-lg z-10"
          style={{ left: `${(currentTime / duration) * 100}%` }}
        />
      </div>

      {/* Time labels */}
      <div className="flex justify-between text-sm text-gray-500">
        <span>{formatTime(currentTime)}</span>
        <span>{formatTime(duration)}</span>
      </div>

      {/* Legend */}
      <div className="flex gap-4 text-sm">
        <div className="flex items-center gap-1">
          <div className="w-3 h-3 bg-blue-500 rounded" />
          <span>Offense</span>
        </div>
        <div className="flex items-center gap-1">
          <div className="w-3 h-3 bg-red-500 rounded" />
          <span>Defense</span>
        </div>
        <div className="flex items-center gap-1">
          <div className="w-3 h-3 bg-yellow-500 rounded" />
          <span>Transition</span>
        </div>
      </div>
    </div>
  );
}
