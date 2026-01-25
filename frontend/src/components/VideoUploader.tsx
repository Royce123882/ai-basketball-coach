'use client';

import { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { useAnalysisStore } from '@/stores/analysisStore';
import { useShootingStore } from '@/stores/shootingStore';
import { uploadVideo, getVideo, Video } from '@/lib/api';

interface VideoUploaderProps {
  storeType?: 'analysis' | 'shooting';
  onUploadComplete?: (video: Video) => void;
}

export default function VideoUploader({ storeType = 'analysis', onUploadComplete }: VideoUploaderProps) {
  const analysisStore = useAnalysisStore();
  const shootingStore = useShootingStore();

  // Use the appropriate store based on storeType
  const store = storeType === 'shooting' ? shootingStore : analysisStore;
  const { setVideo, setUploadProgress, setIsUploading } = store;

  const onDrop = useCallback(
    async (acceptedFiles: File[]) => {
      const file = acceptedFiles[0];
      if (!file) return;

      setIsUploading(true);
      setUploadProgress(0);

      try {
        const result = await uploadVideo(file, (progress) => {
          setUploadProgress(progress);
        });

        // Fetch the full video object
        const video = await getVideo(result.id);
        setVideo(video);

        // Call the callback if provided
        if (onUploadComplete) {
          onUploadComplete(video);
        }
      } catch (error: any) {
        console.error('Upload error:', error);
        alert(error.response?.data?.detail || 'Failed to upload video');
      } finally {
        setIsUploading(false);
      }
    },
    [setVideo, setUploadProgress, setIsUploading, onUploadComplete]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'video/mp4': ['.mp4'],
      'video/quicktime': ['.mov'],
    },
    maxFiles: 1,
    maxSize: 500 * 1024 * 1024, // 500MB
  });

  return (
    <div
      {...getRootProps()}
      className={`
        border-2 border-dashed rounded-xl p-12 text-center cursor-pointer
        transition-colors duration-200
        ${
          isDragActive
            ? 'border-primary-500 bg-primary-50'
            : 'border-gray-300 hover:border-primary-400 hover:bg-gray-50'
        }
      `}
    >
      <input {...getInputProps()} />
      <div className="space-y-4">
        <div className="w-16 h-16 mx-auto bg-gray-100 rounded-full flex items-center justify-center">
          <svg
            className="w-8 h-8 text-gray-400"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
            />
          </svg>
        </div>
        {isDragActive ? (
          <p className="text-lg font-medium text-primary-600">
            Drop your video here...
          </p>
        ) : (
          <>
            <p className="text-lg font-medium text-gray-700">
              Drag and drop your game footage here
            </p>
            <p className="text-gray-500">or click to select a file</p>
          </>
        )}
        <p className="text-sm text-gray-400">MP4, MOV up to 500MB</p>
      </div>
    </div>
  );
}
