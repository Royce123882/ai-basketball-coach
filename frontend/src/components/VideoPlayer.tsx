'use client';

import { useRef, useEffect } from 'react';

interface VideoPlayerProps {
  url: string;
  currentTime: number;
  onTimeUpdate: (time: number) => void;
}

export default function VideoPlayer({
  url,
  currentTime,
  onTimeUpdate,
}: VideoPlayerProps) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const isSeekingRef = useRef(false);

  // Sync video time with external currentTime
  useEffect(() => {
    const video = videoRef.current;
    if (!video || isSeekingRef.current) return;

    // Only seek if the difference is significant
    if (Math.abs(video.currentTime - currentTime) > 0.5) {
      video.currentTime = currentTime;
    }
  }, [currentTime]);

  const handleTimeUpdate = () => {
    const video = videoRef.current;
    if (!video || isSeekingRef.current) return;
    onTimeUpdate(video.currentTime);
  };

  const handleSeeking = () => {
    isSeekingRef.current = true;
  };

  const handleSeeked = () => {
    isSeekingRef.current = false;
    const video = videoRef.current;
    if (video) {
      onTimeUpdate(video.currentTime);
    }
  };

  if (!url) {
    return (
      <div className="aspect-video bg-gray-900 flex items-center justify-center">
        <p className="text-gray-400">No video available</p>
      </div>
    );
  }

  return (
    <div className="aspect-video bg-black">
      <video
        ref={videoRef}
        src={url}
        className="w-full h-full"
        controls
        onTimeUpdate={handleTimeUpdate}
        onSeeking={handleSeeking}
        onSeeked={handleSeeked}
      >
        Your browser does not support the video tag.
      </video>
    </div>
  );
}
