// API types matching backend schemas
export interface ImageInfo {
  id: string;
  hash: string;
  filename: string;
  size: number;
  dimensions: [number, number];
  format: string;
  uploaded_at: string;
  user_id?: string;
  face_detected: boolean;
  face_count: number;
  face_confidence: number;
}

export interface ImageUploadResponse {
  success: boolean;
  message: string;
  image_id: string;
  image_info: ImageInfo;
}

export type StyleType = 'professional' | 'korean' | 'creative' | 'casual';
export type GenerationStatus = 'pending' | 'processing' | 'completed' | 'failed';

export interface GenerationRequest {
  image_id: string;
  style: StyleType;
  enhancement_level: number;
  background?: string;
  custom_prompt?: string;
}

export interface GenerationResponse {
  task_id: string;
  status: GenerationStatus;
  message: string;
  estimated_time: number;
  created_at: string;
}

export interface GenerationResult {
  task_id: string;
  status: GenerationStatus;
  progress: number;
  stage?: string;
  result_url?: string;
  error_message?: string;
  created_at: string;
  completed_at?: string;
  processing_time?: number;
}

export interface StyleInfo {
  id: string;
  name: string;
  description: string;
  preview_url: string;
  emoji: string;
  prompt_template: string;
  is_premium: boolean;
  order: number;
  example_images: string[];
}

export interface StyleListResponse {
  styles: StyleInfo[];
  total: number;
}