'use client';

import { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { apiClient } from '@/lib/api';
import Link from 'next/link';
import type { UploadBatch } from '@/types';

export default function UploadPage() {
  const [uploading, setUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState<UploadBatch | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [progress, setProgress] = useState(0);

  const storeId = typeof window !== 'undefined' ? localStorage.getItem('store_id') || 'default' : 'default';

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (!file) return;

    setUploading(true);
    setError(null);
    setProgress(0);
    setUploadStatus(null);

    try {
      // Check file size (100MB limit)
      const maxSize = 100 * 1024 * 1024;
      if (file.size > maxSize) {
        throw new Error('File size exceeds 100MB limit');
      }

      // Check file type
      const allowedExtensions = ['.csv', '.pdf', '.xlsx', '.xls'];
      const fileExtension = '.' + file.name.split('.').pop()?.toLowerCase();
      if (!allowedExtensions.includes(fileExtension)) {
        throw new Error(`Invalid file type. Allowed: ${allowedExtensions.join(', ')}`);
      }

      // Upload file
      const result = await apiClient.uploadFile(file, storeId);
      setUploadStatus(result);

      // Poll for status updates
      if (result.batch_id) {
        pollUploadStatus(result.batch_id);
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Upload failed');
      setUploading(false);
    }
  }, [storeId]);

  const pollUploadStatus = async (batchId: string) => {
    const maxAttempts = 60; // 5 minutes max
    let attempts = 0;

    const poll = async () => {
      try {
        const status = await apiClient.getUploadStatus(batchId, storeId);
        setUploadStatus(status);

        if (status.status === 'completed' || status.status === 'failed') {
          setUploading(false);
          return;
        }

        // Calculate progress if we have row counts
        if (status.rows_processed > 0) {
          const progressPercent = Math.min(
            (status.rows_successful / status.rows_processed) * 100,
            90 // Cap at 90% until fully complete
          );
          setProgress(progressPercent);
        }

        attempts++;
        if (attempts < maxAttempts && status.status === 'processing') {
          setTimeout(poll, 5000); // Poll every 5 seconds
        } else if (status.status === 'processing') {
          setError('Upload is taking longer than expected. Please check status later.');
          setUploading(false);
        }
      } catch (err: any) {
        setError(err.message || 'Failed to check upload status');
        setUploading(false);
      }
    };

    poll();
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    disabled: uploading,
    accept: {
      'text/csv': ['.csv'],
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
      'application/vnd.ms-excel': ['.xls'],
    },
    maxSize: 100 * 1024 * 1024, // 100MB
  });

  return (
    <div className="container mx-auto p-6 md:p-8 max-w-4xl">
      <div className="mb-8">
        <h1 className="text-3xl md:text-4xl font-bold text-gray-900 mb-2">Upload Transaction File</h1>
        <p className="text-gray-600 text-lg">Upload CSV, PDF, or Excel files containing transaction data</p>
      </div>

      <div className="bg-white rounded-xl shadow-lg p-6 md:p-8">
        <div
          {...getRootProps()}
          className={`border-2 border-dashed rounded-xl p-12 text-center cursor-pointer transition-all duration-200 ${
            isDragActive
              ? 'border-blue-500 bg-blue-50 shadow-inner'
              : uploading
              ? 'border-gray-300 bg-gray-50 cursor-not-allowed'
              : 'border-gray-300 hover:border-blue-500 hover:bg-blue-50 hover:shadow-md'
          }`}
        >
          <input {...getInputProps()} />
          {uploading ? (
            <div>
              <div className="mb-4">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
              </div>
              <p className="text-lg font-medium mb-2">Uploading and processing...</p>
              {progress > 0 && (
                <div className="w-full max-w-md mx-auto bg-gray-200 rounded-full h-3 mb-2">
                  <div
                    className="bg-gradient-to-r from-blue-500 to-blue-600 h-3 rounded-full transition-all duration-300 shadow-sm"
                    style={{ width: `${progress}%` }}
                  ></div>
                </div>
              )}
              {progress > 0 && (
                <p className="text-sm font-medium text-gray-700">{Math.round(progress)}% complete</p>
              )}
              <p className="text-sm text-gray-600">Please wait while we process your file</p>
            </div>
          ) : (
            <div>
              <svg
                className="mx-auto h-12 w-12 text-gray-400 mb-4"
                stroke="currentColor"
                fill="none"
                viewBox="0 0 48 48"
              >
                <path
                  d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28m0 0l4 4m4-24h8m-4-4v8m-12 4h.02"
                  strokeWidth={2}
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
              <p className="text-lg font-medium mb-2">
                {isDragActive ? 'Drop the file here' : 'Drag & drop a file here, or click to select'}
              </p>
              <p className="text-sm text-gray-600 mb-4">
                Supported formats: CSV, PDF, Excel (XLSX, XLS)
              </p>
              <p className="text-xs text-gray-500">Maximum file size: 100MB</p>
            </div>
          )}
        </div>

        {error && (
          <div className="mt-6 bg-red-50 border-l-4 border-red-500 text-red-700 px-4 py-3 rounded-lg">
            <p className="font-semibold mb-1">Error</p>
            <p className="text-sm">{error}</p>
          </div>
        )}

        {uploadStatus && uploadStatus.status === 'completed' && (
          <div className="mt-6 bg-green-50 border-l-4 border-green-500 text-green-800 px-6 py-4 rounded-lg shadow-sm">
            <p className="font-medium mb-2">Upload completed successfully!</p>
            <div className="text-sm space-y-1">
              <p>Rows processed: {uploadStatus.rows_processed}</p>
              <p>Rows successful: {uploadStatus.rows_successful}</p>
              <p>Rows failed: {uploadStatus.rows_failed}</p>
              {uploadStatus.duplicates_found > 0 && (
                <p>Duplicates found: {uploadStatus.duplicates_found}</p>
              )}
            </div>
            {uploadStatus.errors && uploadStatus.errors.length > 0 && (
              <div className="mt-2 text-xs">
                <p className="font-medium">Errors:</p>
                <ul className="list-disc list-inside">
                  {uploadStatus.errors.slice(0, 5).map((err, idx) => (
                    <li key={idx}>
                      {err.row ? `Row ${err.row}: ` : ''}{err.error}
                    </li>
                  ))}
                </ul>
              </div>
            )}
            <Link
              href="/"
              className="mt-4 inline-flex items-center space-x-2 bg-green-600 text-white px-6 py-3 rounded-lg hover:bg-green-700 transition-colors duration-200 font-medium shadow-md hover:shadow-lg"
            >
              <span>View Dashboard</span>
              <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
              </svg>
            </Link>
          </div>
        )}

        {uploadStatus && uploadStatus.status === 'failed' && (
          <div className="mt-6 bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
            <p className="font-medium">Upload failed</p>
            {uploadStatus.errors && uploadStatus.errors.length > 0 && (
              <ul className="list-disc list-inside mt-2">
                {uploadStatus.errors.map((err, idx) => (
                  <li key={idx}>{err.error}</li>
                ))}
              </ul>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
