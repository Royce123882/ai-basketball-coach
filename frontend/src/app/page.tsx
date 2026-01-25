'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { loadDemoVideo, getVideo, startAnalysis } from '@/lib/api';

export default function HomePage() {
  const router = useRouter();
  const [isLoadingDemo, setIsLoadingDemo] = useState(false);
  const [demoError, setDemoError] = useState<string | null>(null);

  const handleTryDemo = async () => {
    setIsLoadingDemo(true);
    setDemoError(null);

    try {
      // Load demo video
      const result = await loadDemoVideo();

      // Wait for video to be ready (poll status)
      let video = await getVideo(result.id);
      let attempts = 0;
      while (video.status !== 'ready' && video.status !== 'error' && attempts < 30) {
        await new Promise((resolve) => setTimeout(resolve, 1000));
        video = await getVideo(result.id);
        attempts++;
      }

      if (video.status === 'error') {
        throw new Error(video.error_message || 'Failed to process demo video');
      }

      if (video.status !== 'ready') {
        throw new Error('Video processing timed out');
      }

      // Start analysis
      const analysis = await startAnalysis(video.id);

      // Redirect to analysis page
      router.push(`/analysis/${analysis.id}`);
    } catch (err: any) {
      setDemoError(err.response?.data?.detail || err.message || 'Failed to load demo');
      setIsLoadingDemo(false);
    }
  };

  return (
    <div className="min-h-[calc(100vh-4rem)]">
      {/* Hero Section */}
      <section className="py-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-4xl mx-auto text-center">
          <h1 className="text-5xl font-bold text-gray-900 mb-6">
            Your Personal{' '}
            <span className="text-primary-600">AI Basketball Coach</span>
          </h1>
          <p className="text-xl text-gray-600 mb-10 max-w-2xl mx-auto">
            Upload your game footage and get detailed, coach-like feedback on
            decision-making, positioning, and shot selection. Improve your game
            with AI-powered analysis.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
            <Link
              href="/upload"
              className="inline-flex items-center gap-2 bg-primary-600 hover:bg-primary-700 text-white font-semibold py-4 px-8 rounded-lg text-lg transition-colors shadow-lg hover:shadow-xl"
            >
              <span>Upload Your Game Film</span>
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
            </Link>
            <button
              onClick={handleTryDemo}
              disabled={isLoadingDemo}
              className="inline-flex items-center gap-2 bg-white hover:bg-gray-50 text-primary-600 border-2 border-primary-600 font-semibold py-4 px-8 rounded-lg text-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isLoadingDemo ? (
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
                  <span>Loading Demo...</span>
                </>
              ) : (
                <>
                  <span>Try Demo</span>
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
                      d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z"
                    />
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                    />
                  </svg>
                </>
              )}
            </button>
          </div>
          {demoError && (
            <p className="mt-4 text-red-600 text-sm">{demoError}</p>
          )}
          {isLoadingDemo && (
            <p className="mt-4 text-gray-500 text-sm">
              Downloading sample video and starting analysis...
            </p>
          )}
        </div>
      </section>

      {/* Features Section */}
      <section className="py-16 bg-white">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">
            How It Works
          </h2>
          <div className="grid md:grid-cols-3 gap-8">
            <div className="text-center p-6">
              <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="text-3xl">📹</span>
              </div>
              <h3 className="text-xl font-semibold mb-2">1. Upload Video</h3>
              <p className="text-gray-600">
                Upload your basketball game footage. We support MP4 and MOV
                formats up to 10 minutes long.
              </p>
            </div>
            <div className="text-center p-6">
              <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="text-3xl">🤖</span>
              </div>
              <h3 className="text-xl font-semibold mb-2">2. AI Analysis</h3>
              <p className="text-gray-600">
                Our AI breaks down each possession, analyzing player movements,
                spacing, and decision-making.
              </p>
            </div>
            <div className="text-center p-6">
              <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="text-3xl">📋</span>
              </div>
              <h3 className="text-xl font-semibold mb-2">3. Get Feedback</h3>
              <p className="text-gray-600">
                Receive structured feedback with observations, explanations, and
                actionable alternatives for each play.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* What You Get Section */}
      <section className="py-16">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">
            What You Get
          </h2>
          <div className="grid md:grid-cols-2 gap-8">
            <div className="bg-white rounded-xl p-6 shadow-md">
              <h3 className="text-xl font-semibold mb-4 flex items-center gap-2">
                <span className="text-green-500">✓</span>
                Play-by-Play Breakdown
              </h3>
              <p className="text-gray-600">
                Every possession is analyzed with timestamps, so you can jump
                directly to the moments that matter.
              </p>
            </div>
            <div className="bg-white rounded-xl p-6 shadow-md">
              <h3 className="text-xl font-semibold mb-4 flex items-center gap-2">
                <span className="text-green-500">✓</span>
                Structured Feedback
              </h3>
              <p className="text-gray-600">
                Each piece of feedback includes what happened, why it matters,
                and what to do differently.
              </p>
            </div>
            <div className="bg-white rounded-xl p-6 shadow-md">
              <h3 className="text-xl font-semibold mb-4 flex items-center gap-2">
                <span className="text-green-500">✓</span>
                Game Summary
              </h3>
              <p className="text-gray-600">
                Get a high-level summary: 3 things you did well, 3 areas to
                improve, and 1 focus for your next game.
              </p>
            </div>
            <div className="bg-white rounded-xl p-6 shadow-md">
              <h3 className="text-xl font-semibold mb-4 flex items-center gap-2">
                <span className="text-green-500">✓</span>
                Interactive Timeline
              </h3>
              <p className="text-gray-600">
                Click on any possession marker to jump to that moment in the
                video and see the associated feedback.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Training Planner Section */}
      <section className="py-16 bg-gradient-to-r from-green-500 to-green-600">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col md:flex-row items-center gap-8">
            <div className="flex-1 text-white">
              <div className="flex items-center gap-2 mb-4">
                <span className="text-4xl">📋</span>
                <span className="bg-white/20 px-3 py-1 rounded-full text-sm font-medium">
                  NEW
                </span>
              </div>
              <h2 className="text-3xl font-bold mb-4">AI Training Planner</h2>
              <p className="text-xl text-green-100 mb-6">
                Get personalized weekly training plans based on your position, skill level,
                and goals. Our AI creates structured workouts with drills tailored to your needs.
              </p>
              <ul className="space-y-2 mb-6">
                <li className="flex items-center gap-2">
                  <span className="text-green-200">&#10003;</span>
                  Position-specific training programs
                </li>
                <li className="flex items-center gap-2">
                  <span className="text-green-200">&#10003;</span>
                  Curated drill library with instructions
                </li>
                <li className="flex items-center gap-2">
                  <span className="text-green-200">&#10003;</span>
                  Progress tracking and completion stats
                </li>
              </ul>
              <Link
                href="/training"
                className="inline-flex items-center gap-2 bg-white text-green-600 font-semibold py-3 px-6 rounded-lg transition-colors hover:bg-gray-100"
              >
                Create Training Plan
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14 5l7 7m0 0l-7 7m7-7H3" />
                </svg>
              </Link>
            </div>
            <div className="flex-shrink-0">
              <div className="w-48 h-48 bg-white/10 rounded-full flex items-center justify-center">
                <span className="text-8xl">🏋️</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-primary-600">
        <div className="max-w-4xl mx-auto text-center px-4">
          <h2 className="text-3xl font-bold text-white mb-6">
            Ready to Improve Your Game?
          </h2>
          <p className="text-xl text-primary-100 mb-8">
            Upload your first video and get AI-powered coaching feedback.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
            <Link
              href="/upload"
              className="inline-flex items-center gap-2 bg-white text-primary-600 font-semibold py-4 px-8 rounded-lg text-lg transition-colors hover:bg-gray-100"
            >
              Get Started Free
            </Link>
            <button
              onClick={handleTryDemo}
              disabled={isLoadingDemo}
              className="inline-flex items-center gap-2 bg-transparent hover:bg-primary-700 text-white border-2 border-white font-semibold py-4 px-8 rounded-lg text-lg transition-colors disabled:opacity-50"
            >
              {isLoadingDemo ? 'Loading...' : 'Try Demo First'}
            </button>
          </div>
        </div>
      </section>
    </div>
  );
}
