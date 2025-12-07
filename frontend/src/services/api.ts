/**
 * API Service Layer
 * Handles all communication with backend API
 */
import axios, { AxiosInstance } from 'axios';
import {
  GenerateRequest,
  RefineRequest,
  GenerationResult,
  WorkflowResponse,
} from '@/types';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

class APIService {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      timeout: 120000, // 2 minutes
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor
    this.client.interceptors.request.use(
      (config) => {
        console.log(`[API] ${config.method?.toUpperCase()} ${config.url}`);
        return config;
      },
      (error) => {
        console.error('[API] Request error:', error);
        return Promise.reject(error);
      }
    );

    // Response interceptor
    this.client.interceptors.response.use(
      (response) => {
        console.log(`[API] Response:`, response.status);
        return response;
      },
      (error) => {
        console.error('[API] Response error:', error.response?.data || error.message);
        return Promise.reject(error);
      }
    );
  }

  /**
   * Generate image from natural language prompt
   */
  async generate(request: GenerateRequest): Promise<GenerationResult> {
    const response = await this.client.post<GenerationResult>(
      '/api/v1/generate/',
      request
    );
    return response.data;
  }

  /**
   * Get generation status
   */
  async getStatus(sessionId: string): Promise<GenerationResult> {
    const response = await this.client.get<GenerationResult>(
      `/api/v1/generate/${sessionId}`
    );
    return response.data;
  }

  /**
   * Refine existing generation
   */
  async refine(request: RefineRequest): Promise<GenerationResult> {
    const response = await this.client.post<GenerationResult>(
      '/api/v1/generate/refine',
      request
    );
    return response.data;
  }

  /**
   * Get workflow details
   */
  async getWorkflow(sessionId: string): Promise<WorkflowResponse> {
    const response = await this.client.get<WorkflowResponse>(
      `/api/v1/generate/workflow/${sessionId}`
    );
    return response.data;
  }

  /**
   * Poll for generation completion
   */
  async pollUntilComplete(
    sessionId: string,
    intervalMs: number = 2000,
    maxAttempts: number = 60
  ): Promise<GenerationResult> {
    let attempts = 0;

    while (attempts < maxAttempts) {
      const result = await this.getStatus(sessionId);

      if (result.status === 'completed' || result.status === 'failed') {
        return result;
      }

      // Wait before next poll
      await new Promise((resolve) => setTimeout(resolve, intervalMs));
      attempts++;
    }

    throw new Error('Polling timeout - generation took too long');
  }

  /**
   * Health check
   */
  async healthCheck(): Promise<boolean> {
    try {
      const response = await this.client.get('/health');
      return response.status === 200;
    } catch (error) {
      return false;
    }
  }
}

// Export singleton instance
export const apiService = new APIService();
export default apiService;
