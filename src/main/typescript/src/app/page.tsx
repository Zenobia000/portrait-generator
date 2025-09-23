'use client';

import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Camera, Sparkles, Heart } from 'lucide-react';
import toast from 'react-hot-toast';

import Button from '@/components/ui/Button';
import ImageUpload from '@/components/upload/ImageUpload';
import StyleSelector from '@/components/styles/StyleSelector';
import GenerationProgress from '@/components/generation/GenerationProgress';
import QuickScenarios from '@/components/landing/QuickScenarios';
import DualPreview from '@/components/preview/DualPreview';
import PhotoPreview from '@/components/preview/PhotoPreview';
import ApiService from '@/services/api';
import type { ImageInfo, StyleType, GenerationRequest, GenerationResult } from '@/types/api';

type Step = 'upload' | 'preview' | 'style' | 'generation' | 'result';

export default function HomePage() {
  const [currentStep, setCurrentStep] = useState<Step>('upload');
  const [uploadedImage, setUploadedImage] = useState<ImageInfo | null>(null);
  const [selectedStyle, setSelectedStyle] = useState<StyleType | null>(null);
  const [taskId, setTaskId] = useState<string | null>(null);
  const [enhancementLevel, setEnhancementLevel] = useState(0.7);
  const [hasCompleted, setHasCompleted] = useState(false);
  const [generatedImageUrl, setGeneratedImageUrl] = useState<string | null>(null);
  const [resultImageId, setResultImageId] = useState<string | null>(null);
  const [quickScenarioSelected, setQuickScenarioSelected] = useState(false);
  const [customSize, setCustomSize] = useState({ width: 800, height: 600 });
  const [showCustomSizeModal, setShowCustomSizeModal] = useState(false);

  const handleImageUploaded = async (imageInfo: ImageInfo) => {
    setUploadedImage(imageInfo);
    // 總是跳到預覽步驟，讓用戶確認照片和裁切
    setCurrentStep('preview');
  };

  const handleStyleSelected = (style: StyleType) => {
    setSelectedStyle(style);
  };

  const handleStartGeneration = async () => {
    if (!uploadedImage || !selectedStyle) {
      toast.error('請先上傳圖片並選擇風格');
      return;
    }

    try {
      const request: GenerationRequest = {
        image_id: uploadedImage.id,
        style: selectedStyle,
        enhancement_level: enhancementLevel,
      };

      const response = await ApiService.generatePortrait(request);
      setTaskId(response.task_id);
      setCurrentStep('generation');
      toast.success('開始生成形象照！');
    } catch (error: any) {
      console.error('Generation failed:', error);
      const errorMessage = error.response?.data?.detail || error.message || '生成失敗，請重試';
      toast.error(errorMessage);
    }
  };

  const handleGenerationComplete = (result: GenerationResult) => {
    if (!hasCompleted) {
      setCurrentStep('result');
      setHasCompleted(true);
      if (result?.result_url) {
        setGeneratedImageUrl(result.result_url);

        // 從 result_url 提取實際的圖片 ID
        const match = result.result_url.match(/\/images\/results\/([^?]+)/);
        if (match) {
          setResultImageId(match[1]);
          console.log('🎯 提取的 result image ID:', match[1]);
        }
      }
    }
  };

  const handleQuickScenarioSelect = (scenario: any) => {
    setQuickScenarioSelected(true);
    // 根據場景設定預設風格
    const styleMap: { [key: string]: StyleType } = {
      'id-photo': 'professional',
      'instagram': 'professional',
      'linkedin': 'professional',
      'facebook': 'casual',
      'creative': 'creative',
      'all-sizes': 'professional'
    };

    setSelectedStyle(styleMap[scenario.id] || 'professional');

    // 如果是創意風格，需要額外設定
    if (scenario.id === 'creative') {
      setCustomSize({ width: 800, height: 600 }); // 預設自訂尺寸
      setShowCustomSizeModal(true);
    }

    // 直接跳到上傳步驟，但記住已選擇場景
    setCurrentStep('upload');
  };

  const handleRestart = () => {
    setCurrentStep('upload');
    setUploadedImage(null);
    setSelectedStyle(null);
    setTaskId(null);
    setEnhancementLevel(0.7);
    setHasCompleted(false);
    setGeneratedImageUrl(null);  // 清理生成圖片 URL
    setResultImageId(null);      // 清理結果圖片 ID
    setQuickScenarioSelected(false);
    setCustomSize({ width: 800, height: 600 });
    setShowCustomSizeModal(false);
  };

  const getStepTitle = () => {
    switch (currentStep) {
      case 'upload':
        return 'Your moment begins here';
      case 'preview':
        return 'Perfect your shot';
      case 'style':
        return 'Choose your style';
      case 'generation':
        return 'Creating magic';
      case 'result':
        return 'Ready to shine';
      default:
        return '';
    }
  };

  const getStepDescription = () => {
    switch (currentStep) {
      case 'upload':
        return 'Upload a clear photo of yourself. We\'ll transform it into something extraordinary.';
      case 'preview':
        return 'Adjust cropping and preview your photo. Make sure it looks perfect before we begin.';
      case 'style':
        return 'Every style tells a story. Which one is yours?';
      case 'generation':
        return 'Our AI is crafting your perfect portrait. Beautiful things take time.';
      case 'result':
        return 'Your professional portrait is ready. Time to make an impression.';
      default:
        return '';
    }
  };

  return (
    <div className="min-h-screen py-8 px-4">
      <div className="max-w-6xl mx-auto">
        {/* 頁面標題 */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          className="text-center mb-12"
        >
          <div className="flex items-center justify-center gap-3 mb-6">
            <motion.div
              animate={{
                rotate: [0, 10, -10, 0],
                scale: [1, 1.1, 1],
              }}
              transition={{ duration: 2, repeat: Infinity }}
            >
              <Camera size={48} className="text-korean-pink-500" />
            </motion.div>
            <h1 className="korean-title text-5xl lg:text-6xl">
              Portrait Studio
            </h1>
            <motion.div
              animate={{
                rotate: [0, -10, 10, 0],
                scale: [1, 1.1, 1],
              }}
              transition={{ duration: 2, repeat: Infinity, delay: 0.5 }}
            >
              <Sparkles size={48} className="text-korean-purple-500" />
            </motion.div>
          </div>

          <p className="korean-subtitle text-xl lg:text-2xl mb-4">
            Professional portraits. In seconds. Beautifully crafted.
          </p>

          <motion.div
            className="flex items-center justify-center gap-2 text-korean-pink-600"
            animate={{ opacity: [0.7, 1, 0.7] }}
            transition={{ duration: 3, repeat: Infinity }}
          >
            <Heart size={20} />
            <span className="font-medium">Powered by AI. Designed for you.</span>
            <Heart size={20} />
          </motion.div>
        </motion.div>

        {/* 快速場景選擇 - 只在 upload 步驟顯示 */}
        {currentStep === 'upload' && !quickScenarioSelected && (
          <QuickScenarios onScenarioSelect={handleQuickScenarioSelect} />
        )}

        {/* 場景選擇後的返回按鈕 */}
        {currentStep === 'upload' && quickScenarioSelected && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-center mb-6"
          >
            <Button
              variant="outline"
              onClick={() => setQuickScenarioSelected(false)}
              className="mb-4"
            >
              ← Choose Different Style
            </Button>
            <div className="bg-korean-purple-50 rounded-lg p-4 border border-korean-purple-200">
              <p className="text-korean-purple-700 font-medium">
                Style Selected: {selectedStyle === 'professional' ? 'Professional' : selectedStyle === 'casual' ? 'Natural' : 'Creative'}
              </p>
              <p className="text-korean-purple-600 text-sm mt-1">
                Upload your photo to begin the transformation
              </p>
            </div>
          </motion.div>
        )}

        {/* 步驟指示器 */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="mb-12"
        >
          <div className="flex justify-center items-center gap-4 lg:gap-8">
            {(['upload', 'preview', 'style', 'generation', 'result'] as Step[]).map((step, index) => {
              const isActive = currentStep === step;
              const isCompleted = ['upload', 'preview', 'style', 'generation', 'result'].indexOf(currentStep) > index;
              const stepNumber = index + 1;

              return (
                <React.Fragment key={step}>
                  <motion.div
                    className={`relative flex items-center justify-center w-12 h-12 rounded-full font-bold text-lg transition-all duration-300 ${
                      isActive
                        ? 'bg-korean-pink-500 text-white shadow-lg scale-110'
                        : isCompleted
                        ? 'bg-green-500 text-white'
                        : 'bg-gray-200 text-gray-500'
                    }`}
                    whileHover={{ scale: 1.1 }}
                    whileTap={{ scale: 0.95 }}
                  >
                    {isCompleted && !isActive ? '✓' : stepNumber}

                    {isActive && (
                      <motion.div
                        className="absolute inset-0 rounded-full border-4 border-korean-pink-300"
                        animate={{ scale: [1, 1.2, 1], opacity: [1, 0.5, 1] }}
                        transition={{ duration: 2, repeat: Infinity }}
                      />
                    )}
                  </motion.div>

                  {index < 4 && (
                    <div
                      className={`w-8 lg:w-16 h-1 transition-all duration-300 ${
                        isCompleted ? 'bg-green-500' : 'bg-gray-200'
                      }`}
                    />
                  )}
                </React.Fragment>
              );
            })}
          </div>

          <div className="text-center mt-6">
            <h2 className="text-2xl lg:text-3xl font-bold text-korean-purple-700 mb-2">
              {getStepTitle()}
            </h2>
            <p className="text-korean-purple-600 text-lg">
              {getStepDescription()}
            </p>
          </div>
        </motion.div>

        {/* 主要內容區域 */}
        <motion.div
          layout
          className="max-w-4xl mx-auto"
        >
          <AnimatePresence mode="wait">
            {/* 步驟 1: 上傳圖片 */}
            {currentStep === 'upload' && (
              <motion.div
                key="upload"
                initial={{ opacity: 0, x: 50 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -50 }}
                transition={{ duration: 0.4 }}
              >
                <ImageUpload onImageUploaded={handleImageUploaded} />
              </motion.div>
            )}

            {/* 步驟 2: 預覽與調整 */}
            {currentStep === 'preview' && uploadedImage && (
              <motion.div
                key="preview"
                initial={{ opacity: 0, x: 50 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -50 }}
                transition={{ duration: 0.4 }}
              >
                <PhotoPreview
                  imageUrl={ApiService.getImageUrl(uploadedImage.id)}
                  onConfirm={() => {
                    if (quickScenarioSelected && selectedStyle) {
                      setCurrentStep('generation');
                      setTimeout(async () => {
                        await handleStartGeneration();
                      }, 100);
                    } else {
                      setCurrentStep('style');
                    }
                  }}
                  onBack={() => setCurrentStep('upload')}
                />
              </motion.div>
            )}

            {/* 步驟 3: 選擇風格 */}
            {currentStep === 'style' && (
              <motion.div
                key="style"
                initial={{ opacity: 0, x: 50 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -50 }}
                transition={{ duration: 0.4 }}
                className="space-y-8"
              >
                <StyleSelector
                  selectedStyle={selectedStyle}
                  onStyleSelect={handleStyleSelected}
                />

                {/* 增強級別調整 */}
                {selectedStyle && (
                  <motion.div
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                    className="photo-booth-card p-6"
                  >
                    <h3 className="text-xl font-bold text-korean-purple-700 mb-4 text-center">
                      調整增強程度
                    </h3>
                    <div className="space-y-4">
                      <div className="flex items-center gap-4">
                        <span className="text-sm font-medium text-gray-600 min-w-0">自然</span>
                        <input
                          type="range"
                          min="0"
                          max="1"
                          step="0.1"
                          value={enhancementLevel}
                          onChange={(e) => setEnhancementLevel(parseFloat(e.target.value))}
                          className="flex-1 h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer slider"
                        />
                        <span className="text-sm font-medium text-gray-600 min-w-0">強化</span>
                      </div>
                      <p className="text-center text-sm text-korean-purple-600">
                        增強程度: {Math.round(enhancementLevel * 100)}%
                      </p>
                    </div>
                  </motion.div>
                )}

                {/* 操作按鈕 */}
                <div className="flex flex-col sm:flex-row gap-4 justify-center">
                  <Button
                    variant="outline"
                    onClick={() => setCurrentStep('preview')}
                  >
                    ← Back
                  </Button>

                  <Button
                    variant="primary"
                    size="lg"
                    onClick={handleStartGeneration}
                    disabled={!selectedStyle}
                    className="px-12"
                  >
                    Create Portrait ✨
                  </Button>
                </div>
              </motion.div>
            )}

            {/* 步驟 3: 生成進度 */}
            {currentStep === 'generation' && taskId && (
              <motion.div
                key="generation"
                initial={{ opacity: 0, x: 50 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -50 }}
                transition={{ duration: 0.4 }}
              >
                <GenerationProgress
                  taskId={taskId}
                  onComplete={handleGenerationComplete}
                  onRetry={handleRestart}
                />
              </motion.div>
            )}

            {/* 步驟 4: 結果展示 - 雙預覽模式 */}
            {currentStep === 'result' && (
              <motion.div
                key="result"
                initial={{ opacity: 0, x: 50 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -50 }}
                transition={{ duration: 0.4 }}
              >
                <DualPreview
                  originalImage={uploadedImage ? ApiService.getImageUrl(uploadedImage.id) : undefined}
                  generatedImage={generatedImageUrl || (taskId ? ApiService.getResultImageUrl(taskId) : undefined)}
                  isGenerating={false}
                  taskId={taskId}
                  resultImageId={resultImageId}
                />
              </motion.div>
            )}
          </AnimatePresence>
        </motion.div>

        {/* 重新開始按鈕（結果頁面） */}
        {currentStep === 'result' && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.5 }}
            className="text-center mt-12"
          >
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Button
                variant="outline"
                onClick={() => setCurrentStep('upload')}
                className="px-8"
              >
                ← Back to Upload
              </Button>
              <Button
                variant="outline"
                onClick={() => {
                  setCurrentStep('style');
                  // 清理之前的生成結果，準備重新生成
                  setTaskId(null);
                  setGeneratedImageUrl(null);
                  setResultImageId(null);
                  setHasCompleted(false);
                }}
                className="px-8"
              >
                ← Change Style
              </Button>
              <Button
                variant="secondary"
                size="lg"
                onClick={handleRestart}
                className="px-12"
              >
                🎯 Start Over
              </Button>
            </div>
          </motion.div>
        )}

        {/* 自訂尺寸模態框 */}
        {showCustomSizeModal && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4"
            onClick={() => setShowCustomSizeModal(false)}
          >
            <motion.div
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              className="bg-white rounded-2xl p-6 max-w-md w-full shadow-xl"
              onClick={(e) => e.stopPropagation()}
            >
              <h3 className="text-xl font-bold text-korean-purple-700 mb-4 text-center">
                🎨 Custom Dimensions
              </h3>

              <div className="space-y-4 mb-6">
                <div>
                  <label className="block text-sm font-medium text-korean-purple-600 mb-2">
                    Width (px)
                  </label>
                  <input
                    type="number"
                    min="100"
                    max="2048"
                    value={customSize.width}
                    onChange={(e) => setCustomSize({ ...customSize, width: parseInt(e.target.value) || 800 })}
                    className="korean-input w-full"
                    placeholder="800"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-korean-purple-600 mb-2">
                    Height (px)
                  </label>
                  <input
                    type="number"
                    min="100"
                    max="2048"
                    value={customSize.height}
                    onChange={(e) => setCustomSize({ ...customSize, height: parseInt(e.target.value) || 600 })}
                    className="korean-input w-full"
                    placeholder="600"
                  />
                </div>

                {/* 預設尺寸快選 */}
                <div>
                  <p className="text-sm font-medium text-korean-purple-600 mb-2">Quick presets:</p>
                  <div className="grid grid-cols-2 gap-2">
                    <button
                      onClick={() => setCustomSize({ width: 1200, height: 800 })}
                      className="p-2 text-xs bg-korean-pink-50 border border-korean-pink-200 rounded-lg hover:bg-korean-pink-100 transition-colors"
                    >
                      1200×800<br/>Landscape
                    </button>
                    <button
                      onClick={() => setCustomSize({ width: 800, height: 1200 })}
                      className="p-2 text-xs bg-korean-blue-50 border border-korean-blue-200 rounded-lg hover:bg-korean-blue-100 transition-colors"
                    >
                      800×1200<br/>Portrait
                    </button>
                    <button
                      onClick={() => setCustomSize({ width: 1920, height: 1080 })}
                      className="p-2 text-xs bg-korean-purple-50 border border-korean-purple-200 rounded-lg hover:bg-korean-purple-100 transition-colors"
                    >
                      1920×1080<br/>Desktop
                    </button>
                    <button
                      onClick={() => setCustomSize({ width: 1000, height: 1000 })}
                      className="p-2 text-xs bg-korean-gray-50 border border-korean-gray-200 rounded-lg hover:bg-korean-gray-100 transition-colors"
                    >
                      1000×1000<br/>Square
                    </button>
                  </div>
                </div>

                {/* 預覽比例 */}
                <div className="bg-korean-gray-50 rounded-lg p-3">
                  <p className="text-sm text-korean-gray-600 mb-2">Preview ratio:</p>
                  <div
                    className="bg-korean-pink-200 rounded border-2 border-dashed border-korean-pink-400 mx-auto"
                    style={{
                      width: Math.min(200, customSize.width / (Math.max(customSize.width, customSize.height) / 200)),
                      height: Math.min(150, customSize.height / (Math.max(customSize.width, customSize.height) / 200))
                    }}
                  />
                  <p className="text-xs text-korean-gray-500 text-center mt-1">
                    {customSize.width} × {customSize.height} px
                  </p>
                </div>
              </div>

              <div className="flex gap-3">
                <Button
                  variant="outline"
                  onClick={() => setShowCustomSizeModal(false)}
                  className="flex-1"
                >
                  Cancel
                </Button>
                <Button
                  variant="primary"
                  onClick={() => {
                    setShowCustomSizeModal(false);
                    // 可以在這裡儲存自訂尺寸到場景設定中
                  }}
                  className="flex-1"
                >
                  Set Dimensions
                </Button>
              </div>
            </motion.div>
          </motion.div>
        )}

        {/* 頁腳 */}
        <motion.footer
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 1 }}
          className="text-center mt-16 pb-8"
        >
          <div className="space-y-2">
            <p className="text-sm text-gray-500">
              © 2024 Portrait Studio · Powered by Gemini AI
            </p>
            <div className="flex items-center justify-center gap-4 text-xs text-gray-400">
              <span>Privacy</span>
              <span>|</span>
              <span>Terms</span>
              <span>|</span>
              <span>Support</span>
            </div>
          </div>
        </motion.footer>
      </div>

      {/* 背景裝飾 */}
      <div className="fixed inset-0 pointer-events-none overflow-hidden -z-10">
        {/* 浮動元素 */}
        <motion.div
          className="absolute top-20 left-10 w-20 h-20 bg-korean-pink-200/30 rounded-full"
          animate={{
            y: [-20, 20, -20],
            x: [-10, 10, -10],
          }}
          transition={{ duration: 6, repeat: Infinity, ease: 'easeInOut' }}
        />
        <motion.div
          className="absolute top-40 right-20 w-16 h-16 bg-korean-purple-200/30 rounded-full"
          animate={{
            y: [20, -20, 20],
            x: [10, -10, 10],
          }}
          transition={{ duration: 8, repeat: Infinity, ease: 'easeInOut' }}
        />
        <motion.div
          className="absolute bottom-40 left-1/4 w-12 h-12 bg-korean-blue-200/30 rounded-full"
          animate={{
            y: [-15, 15, -15],
            x: [-5, 5, -5],
          }}
          transition={{ duration: 7, repeat: Infinity, ease: 'easeInOut' }}
        />
      </div>
    </div>
  );
}