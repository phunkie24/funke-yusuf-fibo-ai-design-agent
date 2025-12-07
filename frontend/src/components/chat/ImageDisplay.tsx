/**
 * ImageDisplay Component
 * Displays generated images with download functionality
 */
'use client';

import { Download } from 'lucide-react';
import Image from 'next/image';

interface ImageDisplayProps {
  imageUrl: string;
  sessionId?: string;
  alt?: string;
}

export default function ImageDisplay({ imageUrl, sessionId, alt = 'Generated image' }: ImageDisplayProps) {
  const handleDownload = async () => {
    try {
      const response = await fetch(imageUrl);
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `aidesign-${sessionId || Date.now()}.png`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Download failed:', error);
    }
  };

  return (
    <div className="relative group rounded-lg overflow-hidden bg-gray-100">
      <img
        src={imageUrl}
        alt={alt}
        className="w-full h-auto"
        loading="lazy"
      />
      
      {/* Overlay with actions */}
      <div className="absolute inset-0 bg-black bg-opacity-0 group-hover:bg-opacity-50 transition-all duration-200 flex items-center justify-center">
        <button
          onClick={handleDownload}
          className="opacity-0 group-hover:opacity-100 transition-opacity duration-200 bg-white text-gray-900 px-4 py-2 rounded-lg flex items-center space-x-2 hover:bg-gray-100"
        >
          <Download className="w-4 h-4" />
          <span>Download</span>
        </button>
      </div>
    </div>
  );
}
