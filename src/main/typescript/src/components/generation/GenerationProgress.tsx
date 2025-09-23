'use client';

import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Clock, CheckCircle, XCircle, Download, Eye, RefreshCw } from 'lucide-react';
import toast from 'react-hot-toast';
import Image from 'next/image';

import Button from '../ui/Button';
import ProgressBar from '../ui/ProgressBar';
import LoadingSpinner from '../ui/LoadingSpinner';
import ApiService from '@/services/api';
import type { GenerationResult } from '@/types/api';

interface GenerationProgressProps {
  taskId: string;
  onComplete?: (result: GenerationResult) => void;
  onRetry?: () => void;
  className?: string;
}

const STAGE_LABELS: Record<string, string> = {
  initializing: 'Initializing...',
  loading_image: 'Loading your photo...',
  preprocessing: 'Analyzing composition...',
  face_analysis: 'Understanding your features...',
  ai_generation: 'Creating magic...',
  post_processing: 'Perfecting details...',
  finalizing: 'Almost ready...',
  completed: 'Your portrait is ready!',
};

const GenerationProgress: React.FC<GenerationProgressProps> = ({
  taskId,
  onComplete,
  onRetry,
  className = '',
}) => {
  const [result, setResult] = useState<GenerationResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [showResult, setShowResult] = useState(false);
  const [hasShownCompletionToast, setHasShownCompletionToast] = useState(false);
  const hasShownCompletionToastRef = useRef(false);

  useEffect(() => {
    if (!taskId) return;

    // 重置狀態當 taskId 改變時（新的生成任務）
    console.log('🔄 Task ID changed, resetting states. New taskId:', taskId);
    setResult(null);
    setLoading(true);
    setShowResult(false);
    setHasShownCompletionToast(false);
    hasShownCompletionToastRef.current = false;

    const pollStatus = async () => {
      try {
        const response = await ApiService.getGenerationStatus(taskId);
        setResult(response);

        if (response.status === 'completed') {
          setLoading(false);
          onComplete?.(response);
          // 只在首次完成時顯示 toast，使用 ref 確保狀態持續性
          console.log('🐛 Generation completed, hasShownCompletionToast (state):', hasShownCompletionToast, 'hasShownCompletionToast (ref):', hasShownCompletionToastRef.current, 'taskId:', taskId);
          if (!hasShownCompletionToastRef.current) {
            console.log('🎉 Showing completion toast for task:', taskId);
            toast.success('🎉 形象照生成完成！');
            setHasShownCompletionToast(true);
            hasShownCompletionToastRef.current = true;
          } else {
            console.log('⏭️ Skipping toast - already shown for task:', taskId);
          }
        } else if (response.status === 'failed') {
          setLoading(false);
          toast.error('生成失敗：' + (response.error_message || '未知錯誤'));
        }
      } catch (error: any) {
        console.error('Failed to get generation status:', error);
        setLoading(false);
        toast.error('無法獲取生成狀態');
      }
    };

    // 立即檢查一次
    pollStatus();

    // 每2秒輪詢一次狀態
    const interval = setInterval(pollStatus, 2000);

    return () => clearInterval(interval);
  }, [taskId]); // 移除 hasShownCompletionToast 從依賴陣列，避免重複執行

  const handleCancel = async () => {
    try {
      await ApiService.cancelGeneration(taskId);
      toast.success('已取消生成任務');
    } catch (error) {
      toast.error('取消失敗');
    }
  };

  const handleRetry = () => {
    onRetry?.();
  };

  const getStatusIcon = () => {
    switch (result?.status) {
      case 'completed':
        return <CheckCircle size={24} className="text-green-500" />;
      case 'failed':
        return <XCircle size={24} className="text-red-500" />;
      case 'processing':
        return <LoadingSpinner size="sm" />;
      default:
        return <Clock size={24} className="text-korean-pink-500" />;
    }
  };

  const getStatusColor = () => {
    switch (result?.status) {
      case 'completed':
        return 'text-green-600';
      case 'failed':
        return 'text-red-600';
      case 'processing':
        return 'text-korean-pink-600';
      default:
        return 'text-gray-600';
    }
  };

  if (!result) {
    return (
      <div className={`flex justify-center ${className}`}>
        <LoadingSpinner size="lg" text="正在獲取生成狀態..." />
      </div>
    );
  }

  return (
    <div className={`w-full ${className}`}>
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="photo-booth-card p-8"
      >
        {/* 標題和狀態 */}
        <div className="text-center mb-8">
          <div className="flex items-center justify-center gap-3 mb-4">
            {getStatusIcon()}
            <h2 className={`text-2xl font-bold ${getStatusColor()}`}>
              {result.status === 'completed' && '🎉 Ready to shine!'}
              {result.status === 'failed' && '❌ Generation failed'}
              {result.status === 'processing' && '⚡ Creating magic...'}
              {result.status === 'pending' && '⏳ Preparing...'}
            </h2>
          </div>

          {/* 任務 ID */}
          <p className="text-sm text-gray-500 font-mono">
            Task ID: {taskId}
          </p>
        </div>

        {/* 進度條 */}
        <div className="mb-8">
          <ProgressBar
            progress={result.progress}
            stage={STAGE_LABELS[result.stage || ''] || result.stage}
            showPercentage={true}
            size="lg"
            animated={result.status === 'processing'}
          />
        </div>

        {/* 處理時間資訊 */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8 text-center">
          <div className="bg-korean-pink-50 rounded-xl p-4">
            <p className="text-sm text-gray-600">Started</p>
            <p className="font-semibold text-korean-pink-700">
              {new Date(result.created_at).toLocaleTimeString('zh-TW')}
            </p>
          </div>

          {result.completed_at && (
            <div className="bg-green-50 rounded-xl p-4">
              <p className="text-sm text-gray-600">Completed</p>
              <p className="font-semibold text-green-700">
                {new Date(result.completed_at).toLocaleTimeString('zh-TW')}
              </p>
            </div>
          )}

          {result.processing_time && (
            <div className="bg-korean-purple-50 rounded-xl p-4">
              <p className="text-sm text-gray-600">Duration</p>
              <p className="font-semibold text-korean-purple-700">
                {result.processing_time.toFixed(1)}s
              </p>
            </div>
          )}
        </div>

        {/* 錯誤訊息 */}
        {result.status === 'failed' && result.error_message && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            className="bg-red-50 border border-red-200 rounded-xl p-4 mb-8"
          >
            <div className="flex items-center gap-2 mb-2">
              <XCircle size={20} className="text-red-500" />
              <h3 className="font-semibold text-red-700">Error Details</h3>
            </div>
            <p className="text-red-600 text-sm">{result.error_message}</p>
          </motion.div>
        )}

        {/* 生成結果 */}
        <AnimatePresence>
          {result.status === 'completed' && result.result_url && (
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.9 }}
              className="space-y-6"
            >
              {/* 結果預覽 */}
              <div className="relative">
                <div className="text-center mb-4">
                  <h3 className="text-xl font-bold text-korean-purple-700 mb-2">
                    Your Professional Portrait
                  </h3>
                  <p className="text-korean-purple-600">
                    Tap to view full size
                  </p>
                </div>

                <div
                  className="relative w-full h-96 bg-gray-100 rounded-2xl overflow-hidden cursor-pointer group"
                  onClick={() => setShowResult(true)}
                >
                  <Image
                    src={result.result_url}
                    alt="Generated portrait"
                    fill
                    className="object-cover transition-transform duration-300 group-hover:scale-105"
                    priority
                  />

                  {/* 懸停覆蓋層 */}
                  <div className="absolute inset-0 bg-black/0 group-hover:bg-black/20 transition-all duration-300 flex items-center justify-center">
                    <motion.div
                      initial={{ opacity: 0, scale: 0.8 }}
                      whileHover={{ opacity: 1, scale: 1 }}
                      className="bg-white/90 backdrop-blur-sm rounded-full p-3 opacity-0 group-hover:opacity-100 transition-opacity duration-300"
                    >
                      <Eye size={24} className="text-korean-pink-600" />
                    </motion.div>
                  </div>
                </div>
              </div>

              {/* 操作按鈕 */}
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <Button
                  variant="primary"
                  size="lg"
                  icon={Download}
                  onClick={async () => {
                    try {
                      // Use fetch with credentials for CORS
                      const response = await fetch(result.result_url!, {
                        method: 'GET',
                        mode: 'cors',
                        credentials: 'same-origin',
                      });

                      if (!response.ok) {
                        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
                      }

                      const blob = await response.blob();

                      // Check if blob has content
                      if (blob.size === 0) {
                        throw new Error('下載的檔案為空');
                      }

                      const url = window.URL.createObjectURL(blob);
                      const link = document.createElement('a');
                      link.href = url;
                      link.download = `korean-portrait-${taskId}.jpg`;
                      document.body.appendChild(link);
                      link.click();

                      // Cleanup
                      setTimeout(() => {
                        document.body.removeChild(link);
                        window.URL.revokeObjectURL(url);
                      }, 100);

                      toast.success('Image downloaded successfully!');
                    } catch (error) {
                      console.error('Download error:', error);
                      toast.error(`Download failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
                    }
                  }}
                >
                  Download
                </Button>

                <Button
                  variant="secondary"
                  size="lg"
                  icon={Eye}
                  onClick={() => setShowResult(true)}
                >
                  View Full Size
                </Button>

                <Button
                  variant="outline"
                  size="lg"
                  icon={RefreshCw}
                  onClick={handleRetry}
                >
                  Create New
                </Button>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* 處理中的操作按鈕 */}
        {result.status === 'processing' && (
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button
              variant="outline"
              onClick={() => onRetry?.()}
            >
              ← 返回重新開始
            </Button>
            <Button
              variant="outline"
              onClick={handleCancel}
              className="text-red-600 border-red-300 hover:bg-red-50"
            >
              Cancel
            </Button>
          </div>
        )}

        {/* 失敗後的重試按鈕 */}
        {result.status === 'failed' && (
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button
              variant="outline"
              onClick={() => onRetry?.()}
            >
              ← 返回重新開始
            </Button>
            <Button
              variant="primary"
              size="lg"
              icon={RefreshCw}
              onClick={handleRetry}
            >
              重新生成
            </Button>
          </div>
        )}
      </motion.div>

      {/* 全螢幕查看模態框 */}
      <AnimatePresence>
        {showResult && result.result_url && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 flex items-center justify-center p-4"
            onClick={() => setShowResult(false)}
          >
            <motion.div
              initial={{ scale: 0.8, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.8, opacity: 0 }}
              className="relative max-w-4xl max-h-full"
              onClick={(e) => e.stopPropagation()}
            >
              <Image
                src={result.result_url}
                alt="Generated portrait - full size"
                width={800}
                height={800}
                className="max-w-full max-h-full object-contain rounded-2xl"
                priority
              />

              {/* 關閉按鈕 */}
              <button
                onClick={() => setShowResult(false)}
                className="absolute top-4 right-4 w-10 h-10 bg-black/50 hover:bg-black/70 text-white rounded-full flex items-center justify-center transition-colors"
              >
                ✕
              </button>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default GenerationProgress;