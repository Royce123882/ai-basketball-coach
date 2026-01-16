#!/bin/bash

# Wait for MinIO to be ready
echo "Waiting for MinIO to start..."
until curl -sf http://localhost:9000/minio/health/live > /dev/null 2>&1; do
    sleep 1
done

echo "MinIO is ready. Creating bucket..."

# Create the videos bucket using mc (MinIO Client)
docker exec basketball-coach-minio mc alias set myminio http://localhost:9000 minioadmin minioadmin123
docker exec basketball-coach-minio mc mb myminio/videos --ignore-existing
docker exec basketball-coach-minio mc anonymous set download myminio/videos

echo "MinIO bucket 'videos' created successfully!"
