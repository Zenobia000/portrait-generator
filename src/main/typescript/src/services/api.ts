import axios from 'axios';
import type {
  ImageUploadResponse,
  GenerationRequest,
  GenerationResponse,
  GenerationResult,
  StyleListResponse,
} from '@/types/api';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8002/api/v1';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for debugging
apiClient.interceptors.request.use(
  (config) => {
    console.log(`🚀 API Request: ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error('❌ API Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => {
    console.log(`✅ API Response: ${response.status} ${response.config.url}`);
    return response;
  },
  (error) => {
    console.error('❌ API Response Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

export class ApiService {
  // Image upload
  static async uploadImage(file: File): Promise<ImageUploadResponse> {
    const formData = new FormData();
    formData.append('file', file);

    const response = await apiClient.post<ImageUploadResponse>('/images/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });

    return response.data;
  }

  // Get image
  static getImageUrl(imageId: string, version: 'original' | 'preprocessed' = 'original'): string {
    return `${API_BASE_URL}/images/${imageId}?version=${version}`;
  }

  // Get result image with format support
  static getResultImageUrl(taskId: string, format?: string): string {
    const baseUrl = `${API_BASE_URL}/images/results/${taskId}`;
    return format ? `${baseUrl}?format=${format}` : baseUrl;
  }

  // Generate portrait
  static async generatePortrait(request: GenerationRequest): Promise<GenerationResponse> {
    const response = await apiClient.post<GenerationResponse>('/generation/generate', request);
    return response.data;
  }

  // Get generation status
  static async getGenerationStatus(taskId: string): Promise<GenerationResult> {
    const response = await apiClient.get<GenerationResult>(`/generation/status/${taskId}`);
    return response.data;
  }

  // Cancel generation
  static async cancelGeneration(taskId: string): Promise<{ success: boolean; message: string }> {
    const response = await apiClient.post(`/generation/cancel/${taskId}`);
    return response.data;
  }

  // Get available styles
  static async getStyles(): Promise<StyleListResponse> {
    const response = await apiClient.get<StyleListResponse>('/styles');
    return response.data;
  }

  // Health check
  static async healthCheck(): Promise<{ status: string }> {
    const response = await apiClient.get('/health');
    return response.data;
  }

  // Get queue status
  static async getQueueStatus(): Promise<{
    queue_size: number;
    processing: number;
    completed: number;
    failed: number;
    estimated_wait_time: number;
  }> {
    const response = await apiClient.get('/generation/queue');
    return response.data;
  }
}

export default ApiService;