'use client';

import { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';
import Link from 'next/link';
import { useShootingStore } from '@/stores/shootingStore';
import { getShootingSession, getShootingReport, getVideo, getVideoStreamUrl, ShootingReport } from '@/lib/api';
import VideoPlayer from '@/components/VideoPlayer';
import ShotTimeline from '@/components/ShotTimeline';
import ShotCard from '@/components/ShotCard';
import ShootingReportView from '@/components/ShootingReportView';
import DrillList from '@/components/DrillList';

export default function ShootingAnalysisPage() {
  const params = useParams();
  const sessionId = parseInt(params.id as string);

  const {
    session,
    setSession,
    video,
    setVideo,
    report,
    setReport,
    selectedShot,
    setSelectedShot,
    currentTime,
    setCurrentTime,
    isPolling,
    setIsPolling,
    viewMode,
    setViewMode,
  } = useShootingStore();

  const [videoUrl, setVideoUrl] = useState<string>('');
  const [error, setError] = useState<string | null>(null);

  // Fetch session and poll for updates
  useEffect(() => {
    const fetchData = async () => {
      try {
        const sessionData = await getShootingSession(sessionId);
        setSession(sessionData);

        // Fetch video data
        if (sessionData.video_id && !video) {
          const videoData = await getVideo(sessionData.video_id);
          setVideo(videoData);
          setVideoUrl(await getVideoStreamUrl(sessionData.video_id));
        }

        // Fetch report if completed
        if (sessionData.status === 'completed' && !report) {
          try {
            const reportData = await getShootingReport(sessionId);
            setReport(reportData);
          } catch (err) {
            console.error('Error fetching report:', err);
          }
        }

        // Continue polling if not completed
        if (
          sessionData.status !== 'completed' &&
          sessionData.status !== 'error'
        ) {
          setIsPolling(true);
        } else {
          setIsPolling(false);
        }
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to load shooting session');
      }
    };

    fetchData();
  }, [sessionId, setSession, setVideo, setReport, video, report, setIsPolling]);

  // Poll for updates while analysis is in progress
  useEffect(() => {
    if (!isPolling) return;

    const pollInterval = setInterval(async () => {
      try {
        const sessionData = await getShootingSession(sessionId);
        setSession(sessionData);

        if (sessionData.status === 'completed') {
          try {
            const reportData = await getShootingReport(sessionId);
            setReport(reportData);
          } catch (err) {
            console.error('Error fetching report:', err);
          }
          setIsPolling(false);
        } else if (sessionData.status === 'error') {
          setIsPolling(false);
        }
      } catch (err) {
        console.error('Polling error:', err);
      }
    }, 3000);

    return () => clearInterval(pollInterval);
  }, [isPolling, sessionId, setSession, setReport, setIsPolling]);

  // Handle timeline click
  const handleTimelineClick = (time: number) => {
    setCurrentTime(time);
    // Find shot at this time
    const shot = session?.shots.find(
      (s) => time >= s.start_time && time <= s.end_time
    );
    if (shot) {
      setSelectedShot(shot);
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

  if (!session) {
    return (
      <div className="max-w-6xl mx-auto py-12 px-4">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-orange-500" />
        </div>
      </div>
    );
  }

  const isProcessing =
    session.status !== 'completed' && session.status !== 'error';

  return (
    <div className="max-w-7xl mx-auto py-6 px-4">
      {/* Breadcrumb */}
      <div className="flex items-center gap-2 text-sm text-gray-500 mb-4">
        <Link href="/" className="hover:text-orange-600">Home</Link>
        <span>/</span>
        <Link href="/shooting/upload" className="hover:text-orange-600">Shooting Coach</Link>
        <span>/</span>
        <span className="text-gray-900">Analysis</span>
      </div>

      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center gap-3">
          <span className="text-3xl">🏀</span>
          <h1 className="text-2xl font-bold text-gray-900">
            Shooting Analysis
            {video && (
              <span className="text-lg font-normal text-gray-600 ml-2">
                - {video.original_filename}
              </span>
            )}
          </h1>
        </div>
      </div>

      {/* Processing Status */}
      {isProcessing && (
        <div className="mb-6 bg-orange-50 border border-orange-200 rounded-lg p-4">
          <div className="flex items-center gap-3">
            <svg
              className="animate-spin h-6 w-6 text-orange-600"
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
            <div className="flex-1">
              <p className="font-medium text-orange-800">
                Analyzing your shooting form: {session.status.replace(/_/g, ' ')}
              </p>
              <div className="mt-2 w-full bg-orange-200 rounded-full h-2">
                <div
                  className="bg-orange-500 h-2 rounded-full transition-all duration-300"
                  style={{ width: `${session.progress}%` }}
                />
              </div>
              <p className="text-sm text-orange-700 mt-1">
                {session.progress}% complete
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Quick Stats (when completed) */}
      {session.status === 'completed' && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
          <div className="bg-white rounded-xl p-4 shadow-sm border">
            <div className="text-2xl font-bold text-gray-900">{session.total_shots}</div>
            <div className="text-sm text-gray-600">Total Shots</div>
          </div>
          <div className="bg-white rounded-xl p-4 shadow-sm border">
            <div className="text-2xl font-bold text-green-600">{session.shots_made}</div>
            <div className="text-sm text-gray-600">Made</div>
          </div>
          <div className="bg-white rounded-xl p-4 shadow-sm border">
            <div className="text-2xl font-bold text-orange-600">
              {session.shooting_percentage?.toFixed(0) || 0}%
            </div>
            <div className="text-sm text-gray-600">Shooting %</div>
          </div>
          <div className="bg-white rounded-xl p-4 shadow-sm border">
            <div className="text-2xl font-bold text-blue-600">
              {session.drill_recommendations.length}
            </div>
            <div className="text-sm text-gray-600">Drills Recommended</div>
          </div>
        </div>
      )}

      {/* Error Status */}
      {session.status === 'error' && (
        <div className="mb-6 bg-red-50 border border-red-200 rounded-lg p-4">
          <p className="font-medium text-red-800">Analysis failed</p>
          <p className="text-sm text-red-700 mt-1">
            {session.error_message || 'An unknown error occurred'}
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
              <h3 className="font-semibold mb-3">Shot Timeline</h3>
              <ShotTimeline
                duration={video.duration}
                shots={session.shots}
                currentTime={currentTime}
                selectedShot={selectedShot}
                onSeek={handleTimelineClick}
                onSelectShot={setSelectedShot}
              />
            </div>
          )}
        </div>

        {/* Right Column: Shots/Report/Drills */}
        <div className="space-y-4">
          {/* Tabs */}
          <div className="bg-white rounded-xl shadow-md">
            <div className="flex border-b">
              <button
                onClick={() => setViewMode('timeline')}
                className={`flex-1 py-3 px-4 text-center font-medium transition-colors ${
                  viewMode === 'timeline'
                    ? 'text-orange-600 border-b-2 border-orange-500'
                    : 'text-gray-600 hover:text-gray-900'
                }`}
              >
                Shots ({session.shots.length})
              </button>
              <button
                onClick={() => setViewMode('report')}
                className={`flex-1 py-3 px-4 text-center font-medium transition-colors ${
                  viewMode === 'report'
                    ? 'text-orange-600 border-b-2 border-orange-500'
                    : 'text-gray-600 hover:text-gray-900'
                }`}
              >
                Report
              </button>
              <button
                onClick={() => setViewMode('drills')}
                className={`flex-1 py-3 px-4 text-center font-medium transition-colors ${
                  viewMode === 'drills'
                    ? 'text-orange-600 border-b-2 border-orange-500'
                    : 'text-gray-600 hover:text-gray-900'
                }`}
              >
                Drills ({session.drill_recommendations.length})
              </button>
            </div>

            <div className="p-4 max-h-[600px] overflow-y-auto">
              {viewMode === 'timeline' ? (
                session.shots.length > 0 ? (
                  <div className="space-y-4">
                    {session.shots.map((shot) => (
                      <ShotCard
                        key={shot.id}
                        shot={shot}
                        isSelected={selectedShot?.id === shot.id}
                        onClick={() => {
                          setSelectedShot(shot);
                          setCurrentTime(shot.start_time);
                        }}
                      />
                    ))}
                  </div>
                ) : isProcessing ? (
                  <p className="text-gray-500 text-center py-8">
                    Detecting shots...
                  </p>
                ) : (
                  <p className="text-gray-500 text-center py-8">
                    No shots detected
                  </p>
                )
              ) : viewMode === 'report' ? (
                report ? (
                  <ShootingReportView report={report} />
                ) : isProcessing ? (
                  <p className="text-gray-500 text-center py-8">
                    Generating report...
                  </p>
                ) : (
                  <p className="text-gray-500 text-center py-8">
                    Report not available
                  </p>
                )
              ) : viewMode === 'drills' ? (
                session.drill_recommendations.length > 0 ? (
                  <DrillList drills={session.drill_recommendations} />
                ) : isProcessing ? (
                  <p className="text-gray-500 text-center py-8">
                    Generating drill recommendations...
                  </p>
                ) : (
                  <p className="text-gray-500 text-center py-8">
                    No drills recommended
                  </p>
                )
              ) : null}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
