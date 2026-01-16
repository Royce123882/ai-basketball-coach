import json
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from typing import List, Optional

from app.config import get_settings
from app.constants import (
    DEFAULT_FRAME_EXTRACTION_FPS,
    DEFAULT_SEGMENT_DURATION_SECONDS,
    MAX_VIDEO_DURATION_SECONDS,
    MIN_VIDEO_DURATION_SECONDS,
)


@dataclass
class VideoMetadata:
    duration: float
    width: int
    height: int
    fps: float
    codec: str


@dataclass
class VideoSegment:
    start_time: float
    end_time: float
    frames: List[bytes]  # JPEG encoded frames


class VideoProcessor:
    def __init__(self):
        self.settings = get_settings()
        self.temp_dir = self.settings.temp_video_dir
        os.makedirs(self.temp_dir, exist_ok=True)

    def get_video_metadata(self, video_path: str) -> VideoMetadata:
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

        return VideoMetadata(
            duration=float(data["format"]["duration"]),
            width=int(video_stream["width"]),
            height=int(video_stream["height"]),
            fps=fps,
            codec=video_stream.get("codec_name", "unknown")
        )

    def extract_frames(
        self,
        video_path: str,
        start_time: float,
        end_time: float,
        fps: float = DEFAULT_FRAME_EXTRACTION_FPS
    ) -> List[bytes]:
        """
        Extract frames from video segment using FFmpeg.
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

    def segment_video(
        self,
        video_path: str,
        segment_duration: int = DEFAULT_SEGMENT_DURATION_SECONDS,
        min_segment_duration: float = 1.0
    ) -> List[tuple[float, float]]:
        """
        Split video into segments of specified duration.
        Returns list of (start_time, end_time) tuples.

        Segments shorter than min_segment_duration are merged into the previous segment.
        """
        metadata = self.get_video_metadata(video_path)
        duration = metadata.duration
        segments = []

        start = 0.0
        while start < duration:
            end = min(start + segment_duration, duration)
            remaining = duration - end

            # If the remaining time is too short for another segment,
            # extend this segment to the end of the video
            if remaining > 0 and remaining < min_segment_duration:
                end = duration

            segments.append((start, end))
            start = end

        return segments

    def process_video_segments(
        self,
        video_path: str,
        segment_duration: int = DEFAULT_SEGMENT_DURATION_SECONDS,
        frame_fps: float = DEFAULT_FRAME_EXTRACTION_FPS
    ) -> List[VideoSegment]:
        """
        Process video into segments with extracted frames.
        """
        segments = self.segment_video(video_path, segment_duration)
        video_segments = []

        for start_time, end_time in segments:
            frames = self.extract_frames(
                video_path,
                start_time,
                end_time,
                fps=frame_fps
            )
            video_segments.append(VideoSegment(
                start_time=start_time,
                end_time=end_time,
                frames=frames
            ))

        return video_segments

    def validate_video(self, video_path: str) -> tuple[bool, Optional[str]]:
        """
        Validate video file format and properties.
        Returns (is_valid, error_message).
        """
        try:
            metadata = self.get_video_metadata(video_path)

            # Check maximum duration
            if metadata.duration > MAX_VIDEO_DURATION_SECONDS:
                max_minutes = MAX_VIDEO_DURATION_SECONDS // 60
                return False, f"Video too long. Maximum duration is {max_minutes} minutes."

            # Check minimum duration
            if metadata.duration < MIN_VIDEO_DURATION_SECONDS:
                return False, f"Video too short. Minimum duration is {MIN_VIDEO_DURATION_SECONDS} seconds."

            return True, None

        except Exception as e:
            return False, f"Invalid video file: {str(e)}"

    def create_thumbnail(self, video_path: str, time_offset: float = 1.0) -> bytes:
        """Create a thumbnail from the video."""
        frames_dir = tempfile.mkdtemp(dir=self.temp_dir)

        try:
            thumb_path = os.path.join(frames_dir, "thumb.jpg")
            cmd = [
                "ffmpeg",
                "-ss", str(time_offset),
                "-i", video_path,
                "-vframes", "1",
                "-q:v", "2",
                thumb_path
            ]

            subprocess.run(cmd, capture_output=True, check=True)

            with open(thumb_path, "rb") as f:
                return f.read()

        finally:
            shutil.rmtree(frames_dir, ignore_errors=True)
