'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import VideoUploader from '@/components/VideoUploader';
import { useAnalysisStore } from '@/stores/analysisStore';
import { getVideo, startAnalysis, loadDemoVideo } from '@/lib/api';

export default function UploadPage() {
  const router = useRouter();
  const { video, setVideo, uploadProgress, isUploading } = useAnalysisStore();
  const [isStartingAnalysis, setIsStartingAnalysis] = useState(false);
  const [isLoadingDemo, setIsLoadingDemo] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Poll for video status after upload
  useEffect(() => {
    if (!video || video.status === 'ready' || video.status === 'error') {
      return;
    }

    const pollInterval = setInterval(async () => {
      try {
        const updatedVideo = await getVideo(video.id);
        setVideo(updatedVideo);

        if (updatedVideo.status === 'ready' || updatedVideo.status === 'error') {
          clearInterval(pollInterval);
        }
      } catch (err) {
        console.error('Error polling video status:', err);
      }
    }, 2000);

    return () => clearInterval(pollInterval);
  }, [video, setVideo]);

  const handleStartAnalysis = async () => {
    if (!video) return;

    setIsStartingAnalysis(true);
    setError(null);

    try {
      const result = await startAnalysis(video.id);
      router.push(`/analysis/${result.id}`);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to start analysis');
      setIsStartingAnalysis(false);
    }
  };

  const handleTryDemo = async () => {
    setIsLoadingDemo(true);
    setError(null);

    try {
      const result = await loadDemoVideo();
      let demoVideo = await getVideo(result.id);
      let attempts = 0;
      while (demoVideo.status !== 'ready' && demoVideo.status !== 'error' && attempts < 30) {
        await new Promise((resolve) => setTimeout(resolve, 1000));
        demoVideo = await getVideo(result.id);
        attempts++;
      }

      if (demoVideo.status === 'error') {
        throw new Error(demoVideo.error_message || 'Failed to process demo video');
      }

      if (demoVideo.status !== 'ready') {
        throw new Error('Video processing timed out');
      }

      const analysis = await startAnalysis(demoVideo.id);
      router.push(`/analysis/${analysis.id}`);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Failed to load demo');
      setIsLoadingDemo(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto py-12 px-4">
      <div className="flex items-center justify-between mb-2">
        <h1 className="text-3xl font-bold text-gray-900">
          Upload Game Footage
        </h1>
        <Link
          href="/"
          className="text-gray-500 hover:text-gray-700 transition-colors"
        >
          Back to Home
        </Link>
      </div>
      <p className="text-gray-600 mb-8">
        Upload your basketball game video to get AI-powered coaching feedback.
      </p>

      {/* Uploader or Demo Option */}
      {!video && !isUploading && (
        <div className="space-y-6">
          <VideoUploader />

          {/* Divider */}
          <div className="relative">
            <div className="absolute inset-0 flex items-center">
              <div className="w-full border-t border-gray-200" />
            </div>
            <div className="relative flex justify-center text-sm">
              <span className="px-4 bg-gradient-to-b from-gray-50 to-gray-100 text-gray-500">
                or try a sample video
              </span>
            </div>
          </div>

          {/* Demo Button */}
          <button
            onClick={handleTryDemo}
            disabled={isLoadingDemo}
            className="w-full flex items-center justify-center gap-3 bg-white hover:bg-gray-50 border-2 border-gray-200 hover:border-primary-300 text-gray-700 font-medium py-4 px-6 rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isLoadingDemo ? (
              <>
                <div className="animate-spin h-5 w-5 border-2 border-gray-300 border-t-primary-600 rounded-full" />
                <span>Loading Demo Video...</span>
              </>
            ) : (
              <>
                <svg className="w-6 h-6 text-primary-600" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M8 5v14l11-7z" />
                </svg>
                <span>Try Demo Video</span>
                <span className="text-gray-400 text-sm">(Sample basketball footage)</span>
              </>
            )}
          </button>
          {isLoadingDemo && (
            <p className="text-center text-gray-500 text-sm">
              Downloading sample video and starting analysis...
            </p>
          )}
        </div>
      )}

      {/* Upload Progress */}
      {isUploading && (
        <div className="bg-white rounded-xl p-6 shadow-md">
          <div className="flex items-center justify-between mb-2">
            <span className="font-medium">Uploading...</span>
            <span className="text-primary-600 font-semibold">
              {uploadProgress}%
            </span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div
              className="bg-primary-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${uploadProgress}%` }}
            />
          </div>
        </div>
      )}

      {/* Video Processing Status */}
      {video && !isUploading && (
        <div className="bg-white rounded-xl p-6 shadow-md">
          <div className="flex items-start gap-4">
            <div className="flex-shrink-0 w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center">
              <span className="text-2xl">🎬</span>
            </div>
            <div className="flex-1">
              <h3 className="font-semibold text-lg">{video.original_filename}</h3>
              <div className="mt-2">
                {video.status === 'uploaded' || video.status === 'processing' ? (
                  <div className="flex items-center gap-2 text-amber-600">
                    <svg
                      className="animate-spin h-5 w-5"
                      xmlns="http://www.w3.org/2000/svg"
                      fill="none"
                      viewBox="0 0 24 24"
                    >
                      <circle
                        className="opacity-25"
                        cx="12"
                        cy="12"
                        r="10"
                        stroke="currentColor"
                        strokeWidth="4"
                      />
                      <path
                        className="opacity-75"
                        fill="currentColor"
                        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                      />
                    </svg>
                    <span>Processing video metadata...</span>
                  </div>
                ) : video.status === 'ready' ? (
                  <div className="space-y-3">
                    <div className="flex items-center gap-2 text-primary-600">
                      <svg
                        className="h-5 w-5"
                        fill="none"
                        stroke="currentColor"
                        viewBox="0 0 24 24"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M5 13l4 4L19 7"
                        />
                      </svg>
                      <span>Video ready for analysis</span>
                    </div>
                    {video.duration && (
                      <p className="text-sm text-gray-600">
                        Duration: {Math.round(video.duration)} seconds
                        {video.width && video.height && (
                          <> | Resolution: {video.width}x{video.height}</>
                        )}
                      </p>
                    )}
                    <button
                      onClick={handleStartAnalysis}
                      disabled={isStartingAnalysis}
                      className="mt-4 inline-flex items-center gap-2 bg-primary-600 hover:bg-primary-700 disabled:bg-gray-400 text-white font-semibold py-3 px-6 rounded-lg transition-colors"
                    >
                      {isStartingAnalysis ? (
                        <>
                          <svg
                            className="animate-spin h-5 w-5"
                            xmlns="http://www.w3.org/2000/svg"
                            fill="none"
                            viewBox="0 0 24 24"
                          >
                            <circle
                              className="opacity-25"
                              cx="12"
                              cy="12"
                              r="10"
                              stroke="currentColor"
                              strokeWidth="4"
                            />
                            <path
                              className="opacity-75"
                              fill="currentColor"
                              d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                            />
                          </svg>
                          <span>Starting Analysis...</span>
                        </>
                      ) : (
                        <>
                          <span>Start Analysis</span>
                          <svg
                            className="w-5 h-5"
                            fill="none"
                            stroke="currentColor"
                            viewBox="0 0 24 24"
                          >
                            <path
                              strokeLinecap="round"
                              strokeLinejoin="round"
                              strokeWidth={2}
                              d="M14 5l7 7m0 0l-7 7m7-7H3"
                            />
                          </svg>
                        </>
                      )}
                    </button>
                  </div>
                ) : video.status === 'error' ? (
                  <div className="text-red-600">
                    <p>Error: {video.error_message || 'Failed to process video'}</p>
                  </div>
                ) : null}
              </div>
            </div>
          </div>
        </div>
      )}

      {error && (
        <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
          {error}
        </div>
      )}

      {/* Instructions */}
      <div className="mt-8 bg-gray-50 rounded-xl p-6">
        <h3 className="font-semibold text-lg mb-4">Video Requirements</h3>
        <ul className="space-y-2 text-gray-600">
          <li className="flex items-center gap-2">
            <span className="text-primary-500">✓</span>
            Formats: MP4, MOV
          </li>
          <li className="flex items-center gap-2">
            <span className="text-primary-500">✓</span>
            Maximum length: 10 minutes
          </li>
          <li className="flex items-center gap-2">
            <span className="text-primary-500">✓</span>
            Maximum size: 500MB
          </li>
          <li className="flex items-center gap-2">
            <span className="text-primary-500">✓</span>
            Best results: Stable camera showing full court or half court
          </li>
        </ul>
      </div>
    </div>
  );
}
