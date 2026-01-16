'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import VideoUploader from '@/components/VideoUploader';
import { useAnalysisStore } from '@/stores/analysisStore';
import { getVideo, startAnalysis } from '@/lib/api';

export default function UploadPage() {
  const router = useRouter();
  const { video, setVideo, uploadProgress, isUploading } = useAnalysisStore();
  const [isStartingAnalysis, setIsStartingAnalysis] = useState(false);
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

  return (
    <div className="max-w-4xl mx-auto py-12 px-4">
      <h1 className="text-3xl font-bold text-gray-900 mb-2">
        Upload Game Footage
      </h1>
      <p className="text-gray-600 mb-8">
        Upload your basketball game video to get AI-powered coaching feedback.
      </p>

      {/* Uploader */}
      {!video && <VideoUploader />}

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
                    <div className="flex items-center gap-2 text-green-600">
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
            <span className="text-green-500">✓</span>
            Formats: MP4, MOV
          </li>
          <li className="flex items-center gap-2">
            <span className="text-green-500">✓</span>
            Maximum length: 10 minutes
          </li>
          <li className="flex items-center gap-2">
            <span className="text-green-500">✓</span>
            Maximum size: 500MB
          </li>
          <li className="flex items-center gap-2">
            <span className="text-green-500">✓</span>
            Best results: Stable camera showing full court or half court
          </li>
        </ul>
      </div>
    </div>
  );
}
