'use client';

import { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';
import { useAnalysisStore } from '@/stores/analysisStore';
import { getAnalysis, getSummary, getVideo, getVideoStreamUrl } from '@/lib/api';
import VideoPlayer from '@/components/VideoPlayer';
import Timeline from '@/components/Timeline';
import FeedbackCard from '@/components/FeedbackCard';
import SummaryReport from '@/components/SummaryReport';

export default function AnalysisPage() {
  const params = useParams();
  const analysisId = parseInt(params.id as string);

  const {
    analysis,
    setAnalysis,
    video,
    setVideo,
    summary,
    setSummary,
    selectedPossession,
    setSelectedPossession,
    currentTime,
    setCurrentTime,
    isPolling,
    setIsPolling,
  } = useAnalysisStore();

  const [videoUrl, setVideoUrl] = useState<string>('');
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'feedback' | 'summary'>('feedback');

  // Fetch analysis and poll for updates
  useEffect(() => {
    const fetchData = async () => {
      try {
        const analysisData = await getAnalysis(analysisId);
        setAnalysis(analysisData);

        // Fetch video data
        if (analysisData.video_id && !video) {
          const videoData = await getVideo(analysisData.video_id);
          setVideo(videoData);
          setVideoUrl(await getVideoStreamUrl(analysisData.video_id));
        }

        // Fetch summary if completed
        if (analysisData.status === 'completed' && !summary) {
          const summaryData = await getSummary(analysisId);
          setSummary(summaryData);
        }

        // Continue polling if not completed
        if (
          analysisData.status !== 'completed' &&
          analysisData.status !== 'error'
        ) {
          setIsPolling(true);
        } else {
          setIsPolling(false);
        }
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to load analysis');
      }
    };

    fetchData();
  }, [analysisId, setAnalysis, setVideo, setSummary, video, summary, setIsPolling]);

  // Poll for updates while analysis is in progress
  useEffect(() => {
    if (!isPolling) return;

    const pollInterval = setInterval(async () => {
      try {
        const analysisData = await getAnalysis(analysisId);
        setAnalysis(analysisData);

        if (analysisData.status === 'completed') {
          const summaryData = await getSummary(analysisId);
          setSummary(summaryData);
          setIsPolling(false);
        } else if (analysisData.status === 'error') {
          setIsPolling(false);
        }
      } catch (err) {
        console.error('Polling error:', err);
      }
    }, 3000);

    return () => clearInterval(pollInterval);
  }, [isPolling, analysisId, setAnalysis, setSummary, setIsPolling]);

  // Handle timeline click
  const handleTimelineClick = (time: number) => {
    setCurrentTime(time);
    // Find possession at this time
    const possession = analysis?.possessions.find(
      (p) => time >= p.start_time && time <= p.end_time
    );
    if (possession) {
      setSelectedPossession(possession);
    }
  };

  if (error) {
    return (
      <div className="max-w-6xl mx-auto py-12 px-4">
        <div className="bg-red-50 border border-red-200 rounded-lg p-6 text-red-700">
          <h2 className="text-xl font-semibold mb-2">Error</h2>
          <p>{error}</p>
        </div>
      </div>
    );
  }

  if (!analysis) {
    return (
      <div className="max-w-6xl mx-auto py-12 px-4">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600" />
        </div>
      </div>
    );
  }

  const isProcessing =
    analysis.status !== 'completed' && analysis.status !== 'error';

  return (
    <div className="max-w-7xl mx-auto py-6 px-4">
      {/* Header */}
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">
          Game Analysis
          {video && (
            <span className="text-lg font-normal text-gray-600 ml-2">
              - {video.original_filename}
            </span>
          )}
        </h1>
      </div>

      {/* Processing Status */}
      {isProcessing && (
        <div className="mb-6 bg-amber-50 border border-amber-200 rounded-lg p-4">
          <div className="flex items-center gap-3">
            <svg
              className="animate-spin h-6 w-6 text-amber-600"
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
            <div>
              <p className="font-medium text-amber-800">
                Analysis in progress: {analysis.status.replace(/_/g, ' ')}
              </p>
              <div className="mt-2 w-full bg-amber-200 rounded-full h-2">
                <div
                  className="bg-amber-600 h-2 rounded-full transition-all duration-300"
                  style={{ width: `${analysis.progress}%` }}
                />
              </div>
              <p className="text-sm text-amber-700 mt-1">
                {analysis.progress}% complete
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Error Status */}
      {analysis.status === 'error' && (
        <div className="mb-6 bg-red-50 border border-red-200 rounded-lg p-4">
          <p className="font-medium text-red-800">Analysis failed</p>
          <p className="text-sm text-red-700 mt-1">
            {analysis.error_message || 'An unknown error occurred'}
          </p>
        </div>
      )}

      {/* Main Content Grid */}
      <div className="grid lg:grid-cols-2 gap-6">
        {/* Left Column: Video + Timeline */}
        <div className="space-y-4">
          <div className="bg-white rounded-xl shadow-md overflow-hidden">
            <VideoPlayer
              url={videoUrl}
              currentTime={currentTime}
              onTimeUpdate={setCurrentTime}
            />
          </div>

          {video?.duration && (
            <div className="bg-white rounded-xl shadow-md p-4">
              <h3 className="font-semibold mb-3">Timeline</h3>
              <Timeline
                duration={video.duration}
                possessions={analysis.possessions}
                currentTime={currentTime}
                selectedPossession={selectedPossession}
                onSeek={handleTimelineClick}
                onSelectPossession={setSelectedPossession}
              />
            </div>
          )}
        </div>

        {/* Right Column: Feedback/Summary */}
        <div className="space-y-4">
          {/* Tabs */}
          <div className="bg-white rounded-xl shadow-md">
            <div className="flex border-b">
              <button
                onClick={() => setActiveTab('feedback')}
                className={`flex-1 py-3 px-4 text-center font-medium transition-colors ${
                  activeTab === 'feedback'
                    ? 'text-primary-600 border-b-2 border-primary-600'
                    : 'text-gray-600 hover:text-gray-900'
                }`}
              >
                Play-by-Play ({analysis.possessions.length})
              </button>
              <button
                onClick={() => setActiveTab('summary')}
                className={`flex-1 py-3 px-4 text-center font-medium transition-colors ${
                  activeTab === 'summary'
                    ? 'text-primary-600 border-b-2 border-primary-600'
                    : 'text-gray-600 hover:text-gray-900'
                }`}
              >
                Summary
              </button>
            </div>

            <div className="p-4 max-h-[600px] overflow-y-auto">
              {activeTab === 'feedback' ? (
                analysis.possessions.length > 0 ? (
                  <div className="space-y-4">
                    {analysis.possessions.map((possession) => (
                      <FeedbackCard
                        key={possession.id}
                        possession={possession}
                        isSelected={selectedPossession?.id === possession.id}
                        onClick={() => {
                          setSelectedPossession(possession);
                          setCurrentTime(possession.start_time);
                        }}
                      />
                    ))}
                  </div>
                ) : isProcessing ? (
                  <p className="text-gray-500 text-center py-8">
                    Analyzing possessions...
                  </p>
                ) : (
                  <p className="text-gray-500 text-center py-8">
                    No possessions analyzed yet
                  </p>
                )
              ) : summary ? (
                <SummaryReport summary={summary} />
              ) : isProcessing ? (
                <p className="text-gray-500 text-center py-8">
                  Generating summary...
                </p>
              ) : (
                <p className="text-gray-500 text-center py-8">
                  Summary not available
                </p>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
