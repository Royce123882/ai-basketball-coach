#!/bin/bash

# Download sample basketball video for testing
# Uses yt-dlp to download from YouTube (SportsMOT dataset source video)

SAMPLES_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "========================================"
echo "AI Basketball Coach - Sample Downloader"
echo "========================================"
echo ""

# Check for yt-dlp
if ! command -v yt-dlp &> /dev/null; then
    echo "yt-dlp not found. Installing..."
    pip install yt-dlp || {
        echo "Error: Failed to install yt-dlp. Please install it manually:"
        echo "  pip install yt-dlp"
        exit 1
    }
fi

# Create samples directory if it doesn't exist
mkdir -p "$SAMPLES_DIR"

echo "Downloading basketball sample video from YouTube..."
echo "(Source: SportsMOT dataset)"
echo "Note: Downloading full video, this may take a moment..."
echo ""

# Basketball game footage (SportsMOT source)
# Using mp4 format directly to avoid HLS issues
echo "Downloading basketball-game.mp4..."
yt-dlp \
    -f "18/22/best[ext=mp4]/best" \
    -o "$SAMPLES_DIR/basketball-game.mp4" \
    --no-playlist \
    --force-overwrites \
    --no-check-certificates \
    "https://www.youtube.com/watch?v=C6QLjN7oVwA"

if [ $? -eq 0 ]; then
    echo ""
    echo "Downloaded: basketball-game.mp4"

    # Optionally trim to first 60 seconds if ffmpeg is available
    if command -v ffmpeg &> /dev/null; then
        echo "Trimming to first 60 seconds..."
        ffmpeg -y -i "$SAMPLES_DIR/basketball-game.mp4" -t 60 -c copy "$SAMPLES_DIR/basketball-game-trimmed.mp4" 2>/dev/null
        if [ $? -eq 0 ]; then
            mv "$SAMPLES_DIR/basketball-game-trimmed.mp4" "$SAMPLES_DIR/basketball-game.mp4"
            echo "Trimmed to 60 seconds."
        fi
    fi
else
    echo "Failed to download basketball-game.mp4"
    exit 1
fi

echo ""
echo "========================================"
echo "Download complete!"
echo "========================================"
echo ""
ls -lh "$SAMPLES_DIR"/*.mp4 2>/dev/null
echo ""
echo "To test the app:"
echo "  1. Run: docker-compose up"
echo "  2. Open: http://localhost:3000/upload"
echo "  3. Upload the sample video"
echo ""
