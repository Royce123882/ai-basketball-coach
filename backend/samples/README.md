# Sample Videos for Testing

This directory contains scripts and instructions for downloading sample basketball footage to test the AI Basketball Coach.

## Quick Start

### Prerequisites

Install yt-dlp (YouTube downloader):

```bash
pip install yt-dlp
```

### Download Sample Videos

Run the download script:

```bash
cd samples
./download-samples.sh
```

This will download basketball game clips from YouTube (source videos used in the SportsMOT dataset).

## Video Sources

The sample videos are from YouTube, specifically videos used in the [SportsMOT](https://github.com/MCG-NJU/SportsMOT) multi-object tracking dataset:

| Video | YouTube ID | Description |
|-------|------------|-------------|
| basketball-game-1.mp4 | 2j7kLB-vEEk | Basketball game footage |
| basketball-game-2.mp4 | 2PHiSV6oGk8 | Basketball game footage |

## Manual Download

If the script doesn't work, you can download manually:

```bash
# Install yt-dlp if not installed
pip install yt-dlp

# Download first 60 seconds of a basketball game
yt-dlp -f "best[height<=720]" --download-sections "*0-60" -o "basketball-game.mp4" "https://www.youtube.com/watch?v=2j7kLB-vEEk"
```

## Using Your Own Videos

You can also record your own basketball footage:

1. Record a game or practice with your phone
2. Copy the video to this folder:
   ```bash
   cp /path/to/your/video.mp4 samples/
   ```

### Video Requirements

For best results, videos should have:

- **Duration**: 30 seconds to 5 minutes
- **Format**: MP4 or MOV
- **View**: Half-court or full-court (avoid close-ups)
- **Content**: Continuous gameplay (not highlight reels)

## Using Samples with the App

1. Start the application:
   ```bash
   docker-compose up
   ```

2. Open http://localhost:3000/upload

3. Drag and drop a sample video from this folder

4. Click "Start Analysis" and wait for results

## Try Demo Button

The app also has a "Try Demo" button on the homepage that automatically downloads and analyzes a sample basketball video. This uses the same SportsMOT source video.

## Notes

- Videos are downloaded at 720p max resolution to keep file sizes manageable
- Only the first 60 seconds are downloaded to speed up testing
- These videos are used for testing/development purposes only
