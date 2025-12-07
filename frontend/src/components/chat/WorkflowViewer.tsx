/**
 * WorkflowViewer Component
 * Displays workflow JSON in a readable format
 */
'use client';

import { useState } from 'react';
import { ChevronDown, ChevronRight, Copy, Check } from 'lucide-react';
import { Workflow } from '@/types';

interface WorkflowViewerProps {
  workflow: Workflow;
}

export default function WorkflowViewer({ workflow }: WorkflowViewerProps) {
  const [isExpanded, setIsExpanded] = useState(false);
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(JSON.stringify(workflow, null, 2));
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (error) {
      console.error('Copy failed:', error);
    }
  };

  return (
    <div className="border border-gray-200 rounded-lg bg-gray-50 overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-2 bg-white border-b border-gray-200">
        <button
          onClick={() => setIsExpanded(!isExpanded)}
          className="flex items-center space-x-2 text-sm font-medium text-gray-700 hover:text-gray-900"
        >
          {isExpanded ? (
            <ChevronDown className="w-4 h-4" />
          ) : (
            <ChevronRight className="w-4 h-4" />
          )}
          <span>Workflow JSON</span>
          <span className="text-xs text-gray-500">
            (Iteration {workflow.metadata.iteration_number})
          </span>
        </button>
        
        <button
          onClick={handleCopy}
          className="flex items-center space-x-1 text-sm text-blue-600 hover:text-blue-700"
        >
          {copied ? (
            <>
              <Check className="w-4 h-4" />
              <span>Copied!</span>
            </>
          ) : (
            <>
              <Copy className="w-4 h-4" />
              <span>Copy</span>
            </>
          )}
        </button>
      </div>

      {/* Content */}
      {isExpanded && (
        <div className="p-4">
          {/* Quick Summary */}
          <div className="mb-4 space-y-2">
            <div className="flex items-center space-x-2 text-sm">
              <span className="font-medium text-gray-700">Camera:</span>
              <span className="text-gray-600">
                {workflow.parameters.camera_control.angle || 'default'} / {workflow.parameters.camera_control.distance || 'default'}
              </span>
            </div>
            <div className="flex items-center space-x-2 text-sm">
              <span className="font-medium text-gray-700">Lighting:</span>
              <span className="text-gray-600">
                {workflow.parameters.lighting.type || 'natural'} ({workflow.parameters.lighting.intensity * 100}%)
              </span>
            </div>
            <div className="flex items-center space-x-2 text-sm">
              <span className="font-medium text-gray-700">Style:</span>
              <span className="text-gray-600">
                {workflow.parameters.style.artistic_style || 'default'}
              </span>
            </div>
          </div>

          {/* Full JSON */}
          <details className="group">
            <summary className="cursor-pointer text-sm font-medium text-blue-600 hover:text-blue-700 mb-2">
              View Full JSON
            </summary>
            <pre className="text-xs bg-gray-900 text-gray-100 p-4 rounded-lg overflow-x-auto">
              {JSON.stringify(workflow, null, 2)}
            </pre>
          </details>
        </div>
      )}
    </div>
  );
}
