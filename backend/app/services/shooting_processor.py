"""
Shooting Video Processor Service (Option A)

Extended video processor for shooting analysis with:
- Higher frame extraction rate (3 FPS vs 1 FPS)
- Shorter segment duration (3 seconds vs 10 seconds)
- Shot detection logic
"""

import json
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from typing import List, Optional, Tuple

from app.config import get_settings
from app.constants import (
    SHOOTING_FRAME_EXTRACTION_FPS,
    SHOOTING_MAX_DURATION_SECONDS,
    SHOOTING_MIN_DURATION_SECONDS,
    SHOOTING_SEGMENT_DURATION_SECONDS,
)


@dataclass
class ShootingClipMetadata:
    """Metadata for a shooting clip."""

    duration: float
    width: int
    height: int
    fps: float
    codec: str
    estimated_shots: int  # Rough estimate based on duration


@dataclass
class ShootingSegment:
    """A segment of the shooting video containing potential shot(s)."""

    start_time: float
    end_time: float
    frames: List[bytes]  # JPEG encoded frames at higher FPS


class ShootingVideoProcessor:
    """
    Video processor optimized for shooting analysis.

    Key differences from game film processor:
    - Higher frame rate (3 FPS) to capture form details
    - Shorter segments (3 seconds) to isolate individual shots
    - Validation tuned for shooting clips (5-60 seconds)
    """

    def __init__(self):
        self.settings = get_settings()
        self.temp_dir = self.settings.temp_video_dir
        os.makedirs(self.temp_dir, exist_ok=True)

    def get_video_metadata(self, video_path: str) -> ShootingClipMetadata:
        """Extract video metadata using FFprobe."""
        cmd = [
            "ffprobe",
            "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            "-show_streams",
            video_path
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)
        data = json.loads(result.stdout)

        # Find video stream
        video_stream = None
        for stream in data.get("streams", []):
            if stream.get("codec_type") == "video":
                video_stream = stream
                break

        if not video_stream:
            raise ValueError("No video stream found")

        # Parse FPS
        fps_str = video_stream.get("r_frame_rate", "30/1")
        num, den = map(int, fps_str.split("/"))
        fps = num / den if den > 0 else 30.0

        duration = float(data["format"]["duration"])

        # Estimate shots: roughly 1 shot per 3-4 seconds for a shooting drill
        estimated_shots = max(1, int(duration / 3.5))

        return ShootingClipMetadata(
            duration=duration,
            width=int(video_stream["width"]),
            height=int(video_stream["height"]),
            fps=fps,
            codec=video_stream.get("codec_name", "unknown"),
            estimated_shots=estimated_shots
        )

    def validate_shooting_clip(self, video_path: str) -> Tuple[bool, Optional[str]]:
        """
        Validate video file for shooting analysis.
        Shooting clips should be shorter (5-60 seconds).
        Returns (is_valid, error_message).
        """
        try:
            metadata = self.get_video_metadata(video_path)

            # Check maximum duration (60 seconds for shooting clips)
            if metadata.duration > SHOOTING_MAX_DURATION_SECONDS:
                return False, f"Shooting clip too long. Maximum duration is {SHOOTING_MAX_DURATION_SECONDS} seconds."

            # Check minimum duration
            if metadata.duration < SHOOTING_MIN_DURATION_SECONDS:
                return False, f"Clip too short. Minimum duration is {SHOOTING_MIN_DURATION_SECONDS} seconds."

            return True, None

        except Exception as e:
            return False, f"Invalid video file: {str(e)}"

    def extract_frames(
        self,
        video_path: str,
        start_time: float,
        end_time: float,
        fps: float = SHOOTING_FRAME_EXTRACTION_FPS
    ) -> List[bytes]:
        """
        Extract frames from video segment using FFmpeg.
        Uses higher FPS (3) for shooting form analysis.
        Returns list of JPEG-encoded frames.
        """
        frames = []
        duration = end_time - start_time

        # Create temp directory for frames
        frames_dir = tempfile.mkdtemp(dir=self.temp_dir)

        try:
            # Extract frames using FFmpeg
            cmd = [
                "ffmpeg",
                "-ss", str(start_time),
                "-i", video_path,
                "-t", str(duration),
                "-vf", f"fps={fps}",
                "-q:v", "2",  # High quality JPEG
                f"{frames_dir}/frame_%04d.jpg"
            ]

            subprocess.run(cmd, capture_output=True, check=True)

            # Read extracted frames
            frame_files = sorted([
                f for f in os.listdir(frames_dir)
                if f.startswith("frame_") and f.endswith(".jpg")
            ])

            for frame_file in frame_files:
                frame_path = os.path.join(frames_dir, frame_file)
                with open(frame_path, "rb") as f:
                    frames.append(f.read())

        finally:
            # Cleanup temp directory
            shutil.rmtree(frames_dir, ignore_errors=True)

        return frames

    def segment_for_shots(
        self,
        video_path: str,
        segment_duration: float = SHOOTING_SEGMENT_DURATION_SECONDS,
        min_segment_duration: float = 1.0
    ) -> List[Tuple[float, float]]:
        """
        Split video into segments optimized for shot detection.
        Each segment is ~3 seconds to capture one shot attempt.
        Returns list of (start_time, end_time) tuples.
        """
        metadata = self.get_video_metadata(video_path)
        duration = metadata.duration
        segments = []

        start = 0.0
        while start < duration:
            end = min(start + segment_duration, duration)
            remaining = duration - end

            # If the remaining time is too short, extend this segment
            if remaining > 0 and remaining < min_segment_duration:
                end = duration

            segments.append((start, end))
            start = end

        return segments

    def process_shooting_segments(
        self,
        video_path: str,
        segment_duration: float = SHOOTING_SEGMENT_DURATION_SECONDS,
        frame_fps: float = SHOOTING_FRAME_EXTRACTION_FPS
    ) -> List[ShootingSegment]:
        """
        Process shooting video into segments with high-FPS frame extraction.
        Optimized for form analysis.
        """
        segments = self.segment_for_shots(video_path, segment_duration)
        shooting_segments = []

        for start_time, end_time in segments:
            frames = self.extract_frames(
                video_path,
                start_time,
                end_time,
                fps=frame_fps
            )
            shooting_segments.append(ShootingSegment(
                start_time=start_time,
                end_time=end_time,
                frames=frames
            ))

        return shooting_segments

    def extract_shot_timestamps(
        self,
        segments: List[ShootingSegment],
        shot_detected_flags: List[bool]
    ) -> List[Tuple[float, float]]:
        """
        Given segment analysis results, extract timestamps where shots were detected.

        Args:
            segments: List of processed shooting segments
            shot_detected_flags: Boolean flags indicating if shot was detected in each segment

        Returns:
            List of (start_time, end_time) tuples for detected shots
        """
        shot_timestamps = []

        for segment, shot_detected in zip(segments, shot_detected_flags):
            if shot_detected:
                shot_timestamps.append((segment.start_time, segment.end_time))

        return shot_timestamps
