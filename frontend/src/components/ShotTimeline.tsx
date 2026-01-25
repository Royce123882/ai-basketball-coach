'use client';

import { Shot } from '@/lib/api';

interface ShotTimelineProps {
  duration: number;
  shots: Shot[];
  currentTime: number;
  selectedShot: Shot | null;
  onSeek: (time: number) => void;
  onSelectShot: (shot: Shot) => void;
}

export default function ShotTimeline({
  duration,
  shots,
  currentTime,
  selectedShot,
  onSeek,
  onSelectShot,
}: ShotTimelineProps) {
  const getPositionPercent = (time: number) => (time / duration) * 100;

  const getShotColor = (shot: Shot) => {
    if (shot.result === 'made') return 'bg-green-500';
    if (shot.result.startsWith('missed')) return 'bg-red-400';
    return 'bg-gray-400';
  };

  const getShotBorderColor = (shot: Shot) => {
    if (shot.result === 'made') return 'border-green-600';
    if (shot.result.startsWith('missed')) return 'border-red-500';
    return 'border-gray-500';
  };

  return (
    <div className="space-y-3">
      {/* Timeline bar */}
      <div
        className="relative h-8 bg-gray-100 rounded-lg cursor-pointer overflow-hidden"
        onClick={(e) => {
          const rect = e.currentTarget.getBoundingClientRect();
          const x = e.clientX - rect.left;
          const percent = x / rect.width;
          const time = percent * duration;
          onSeek(time);
        }}
      >
        {/* Shot markers */}
        {shots.map((shot) => {
          const leftPercent = getPositionPercent(shot.start_time);
          const widthPercent = getPositionPercent(shot.end_time - shot.start_time);
          const isSelected = selectedShot?.id === shot.id;

          return (
            <div
              key={shot.id}
              className={`absolute top-1 bottom-1 rounded cursor-pointer transition-all ${getShotColor(shot)} ${
                isSelected ? 'ring-2 ring-offset-1 ring-orange-500' : 'hover:opacity-80'
              }`}
              style={{
                left: `${leftPercent}%`,
                width: `${Math.max(widthPercent, 2)}%`,
              }}
              onClick={(e) => {
                e.stopPropagation();
                onSelectShot(shot);
                onSeek(shot.start_time);
              }}
              title={`Shot: ${shot.result} (${shot.start_time.toFixed(1)}s)`}
            />
          );
        })}

        {/* Current time indicator */}
        <div
          className="absolute top-0 bottom-0 w-0.5 bg-orange-600 z-10"
          style={{ left: `${getPositionPercent(currentTime)}%` }}
        >
          <div className="absolute -top-1 -left-1.5 w-3 h-3 bg-orange-600 rounded-full" />
        </div>
      </div>

      {/* Legend */}
      <div className="flex items-center gap-4 text-xs text-gray-600">
        <div className="flex items-center gap-1">
          <div className="w-3 h-3 bg-green-500 rounded" />
          <span>Made</span>
        </div>
        <div className="flex items-center gap-1">
          <div className="w-3 h-3 bg-red-400 rounded" />
          <span>Missed</span>
        </div>
        <div className="flex items-center gap-1">
          <div className="w-3 h-3 bg-gray-400 rounded" />
          <span>Unknown</span>
        </div>
        <div className="ml-auto text-gray-500">
          {Math.floor(currentTime / 60)}:{String(Math.floor(currentTime % 60)).padStart(2, '0')} /
          {Math.floor(duration / 60)}:{String(Math.floor(duration % 60)).padStart(2, '0')}
        </div>
      </div>

      {/* Shot stats */}
      <div className="flex items-center gap-2 text-sm">
        <span className="text-green-600 font-medium">
          {shots.filter(s => s.result === 'made').length} made
        </span>
        <span className="text-gray-400">|</span>
        <span className="text-red-500 font-medium">
          {shots.filter(s => s.result.startsWith('missed')).length} missed
        </span>
      </div>
    </div>
  );
}
