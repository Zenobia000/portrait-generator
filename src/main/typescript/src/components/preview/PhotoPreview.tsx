'use client';

import React, { useState, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  RotateCcw, Move, ZoomIn, ZoomOut, Crop, Sliders, Palette,
  Sun, Contrast, Lightbulb, Droplets,
  Thermometer, Zap, Focus, Sparkles, Circle, Square
} from 'lucide-react';
import Button from '../ui/Button';

interface PhotoPreviewProps {
  imageUrl: string;
  onConfirm: (aiAdjustments?: any) => void;
  onBack: () => void;
}

interface PhotoAdjustments {
  // Lighting
  exposure: number;
  brilliance: number;
  highlights: number;
  shadows: number;
  brightness: number;
  contrast: number;
  blackPoint: number;

  // Color
  saturation: number;
  vibrance: number;
  warmth: number;
  tint: number;

  // Image refinement
  sharpness: number;
  definition: number;
  noiseReduction: number;
  vignette: number;

  // Basic
  rotation: number;
  scale: number;
  position: { x: number; y: number };
}

type AdjustmentCategory = 'lighting' | 'color' | 'refinement' | 'basic' | 'filters';

export default function PhotoPreview({ imageUrl, onConfirm, onBack }: PhotoPreviewProps) {
  const [adjustments, setAdjustments] = useState<PhotoAdjustments>({
    exposure: 0,
    brilliance: 0,
    highlights: 0,
    shadows: 0,
    brightness: 0,
    contrast: 0,
    blackPoint: 0,
    saturation: 0,
    vibrance: 0,
    warmth: 0,
    tint: 0,
    sharpness: 0,
    definition: 0,
    noiseReduction: 0,
    vignette: 0,
    rotation: 0,
    scale: 1,
    position: { x: 0, y: 0 }
  });

  const [activeCategory, setActiveCategory] = useState<AdjustmentCategory>('basic');
  const [isDragging, setIsDragging] = useState(false);
  const [dragStart, setDragStart] = useState({ x: 0, y: 0 });
  const [cropMode, setCropMode] = useState(false);

  const imageRef = useRef<HTMLDivElement>(null);

  const handleMouseDown = (e: React.MouseEvent) => {
    if (!cropMode) return;
    setIsDragging(true);
    setDragStart({
      x: e.clientX - adjustments.position.x,
      y: e.clientY - adjustments.position.y
    });
  };

  const handleMouseMove = (e: React.MouseEvent) => {
    if (!isDragging || !cropMode) return;
    setAdjustments(prev => ({
      ...prev,
      position: {
        x: e.clientX - dragStart.x,
        y: e.clientY - dragStart.y
      }
    }));
  };

  const handleMouseUp = () => {
    setIsDragging(false);
  };

  const updateAdjustment = (key: keyof PhotoAdjustments, value: number) => {
    setAdjustments(prev => ({ ...prev, [key]: value }));
  };

  const resetAdjustments = () => {
    setAdjustments({
      exposure: 0,
      brilliance: 0,
      highlights: 0,
      shadows: 0,
      brightness: 0,
      contrast: 0,
      blackPoint: 0,
      saturation: 0,
      vibrance: 0,
      warmth: 0,
      tint: 0,
      sharpness: 0,
      definition: 0,
      noiseReduction: 0,
      vignette: 0,
      rotation: 0,
      scale: 1,
      position: { x: 0, y: 0 }
    });
  };

  // 定義調整類別和配置
  const adjustmentCategories = [
    {
      id: 'basic' as const,
      name: 'Basic',
      icon: <Square size={18} />,
      adjustments: [
        { key: 'rotation', name: 'Rotation', icon: <RotateCcw size={16} />, min: -180, max: 180, step: 15, unit: '°' },
        { key: 'scale', name: 'Scale', icon: <ZoomIn size={16} />, min: 0.5, max: 2, step: 0.1, unit: '%', multiplier: 100 }
      ]
    },
    {
      id: 'lighting' as const,
      name: 'Light',
      icon: <Sun size={18} />,
      adjustments: [
        { key: 'exposure', name: 'Exposure', icon: <Sun size={16} />, min: -100, max: 100, step: 1 },
        { key: 'brilliance', name: 'Brilliance', icon: <Lightbulb size={16} />, min: -100, max: 100, step: 1 },
        { key: 'highlights', name: 'Highlights', icon: <Sun size={16} />, min: -100, max: 100, step: 1 },
        { key: 'shadows', name: 'Shadows', icon: <Circle size={16} />, min: -100, max: 100, step: 1 },
        { key: 'contrast', name: 'Contrast', icon: <Contrast size={16} />, min: -100, max: 100, step: 1 },
        { key: 'brightness', name: 'Brightness', icon: <Sun size={16} />, min: -100, max: 100, step: 1 },
        { key: 'blackPoint', name: 'Black Point', icon: <Circle size={16} />, min: -100, max: 100, step: 1 }
      ]
    },
    {
      id: 'color' as const,
      name: 'Color',
      icon: <Palette size={18} />,
      adjustments: [
        { key: 'saturation', name: 'Saturation', icon: <Droplets size={16} />, min: -100, max: 100, step: 1 },
        { key: 'vibrance', name: 'Vibrance', icon: <Zap size={16} />, min: -100, max: 100, step: 1 },
        { key: 'warmth', name: 'Warmth', icon: <Thermometer size={16} />, min: -100, max: 100, step: 1 },
        { key: 'tint', name: 'Tint', icon: <Palette size={16} />, min: -100, max: 100, step: 1 }
      ]
    },
    {
      id: 'refinement' as const,
      name: 'Detail',
      icon: <Focus size={18} />,
      adjustments: [
        { key: 'sharpness', name: 'Sharpness', icon: <Focus size={16} />, min: -100, max: 100, step: 1 },
        { key: 'definition', name: 'Definition', icon: <Sparkles size={16} />, min: -100, max: 100, step: 1 },
        { key: 'noiseReduction', name: 'Noise Reduction', icon: <Sliders size={16} />, min: 0, max: 100, step: 1 },
        { key: 'vignette', name: 'Vignette', icon: <Circle size={16} />, min: -100, max: 100, step: 1 }
      ]
    }
  ];

  // 將調整參數轉換為 AI 提示參數 (不使用 CSS 濾鏡)
  const generateAIAdjustments = () => {
    return {
      // 光線調整 - 轉換為專業攝影術語
      exposure: adjustments.exposure, // 曝光補償
      brilliance: adjustments.brilliance, // 整體亮度增強
      highlights: adjustments.highlights, // 高光細節
      shadows: adjustments.shadows, // 陰影細節
      contrast: adjustments.contrast, // 動態範圍對比
      brightness: adjustments.brightness, // 整體明度
      blackPoint: adjustments.blackPoint, // 黑階設定

      // 色彩調整 - 轉換為色彩科學術語
      saturation: adjustments.saturation, // 色彩飽和度
      vibrance: adjustments.vibrance, // 自然飽和度
      warmth: adjustments.warmth, // 色溫調整
      tint: adjustments.tint, // 色調偏移

      // 圖像細節 - 轉換為圖像處理術語
      sharpness: adjustments.sharpness, // 邊緣銳化
      definition: adjustments.definition, // 細節增強
      noiseReduction: adjustments.noiseReduction, // 噪點抑制
      vignette: adjustments.vignette, // 暈影效果

      // 基礎幾何調整
      rotation: adjustments.rotation,
      scale: adjustments.scale,
      position: adjustments.position
    };
  };

  // 僅用於預覽的視覺效果 (不影響 AI 生成)
  const generatePreviewFilterStyle = () => {
    const filters = [
      `brightness(${1 + adjustments.brightness / 100})`,
      `contrast(${1 + adjustments.contrast / 100})`,
      `saturate(${1 + adjustments.saturation / 100})`,
      `sepia(${Math.max(0, adjustments.warmth) / 100})`,
      `hue-rotate(${adjustments.tint * 3.6}deg)`,
      `blur(${Math.max(0, -adjustments.sharpness) / 20}px)`
    ];
    return filters.join(' ');
  };

  const currentCategory = adjustmentCategories.find(cat => cat.id === activeCategory);

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      className="w-full max-w-5xl mx-auto"
    >
      <div className="photo-booth-card p-6">
        {/* 標題 */}
        <div className="text-center mb-6">
          <h3 className="text-2xl font-bold text-korean-purple-700 mb-2">
            Preview & Adjust
          </h3>
          <p className="text-korean-purple-600">
            Fine-tune your photo like iPhone Photos app
          </p>
        </div>

        {/* 預覽區域 */}
        <div className="bg-black rounded-xl overflow-hidden mb-6 relative aspect-square">
          <div
            className="w-full h-full flex items-center justify-center cursor-move"
            onMouseDown={handleMouseDown}
            onMouseMove={handleMouseMove}
            onMouseUp={handleMouseUp}
            onMouseLeave={handleMouseUp}
          >
            <motion.div
              ref={imageRef}
              className="relative"
              style={{
                transform: `translate(${adjustments.position.x}px, ${adjustments.position.y}px) rotate(${adjustments.rotation}deg) scale(${adjustments.scale})`,
                filter: generatePreviewFilterStyle()
              }}
              animate={{
                transform: `translate(${adjustments.position.x}px, ${adjustments.position.y}px) rotate(${adjustments.rotation}deg) scale(${adjustments.scale})`,
                filter: generatePreviewFilterStyle()
              }}
              transition={{ type: "spring", stiffness: 100, damping: 20 }}
            >
              <img
                src={imageUrl}
                alt="Preview"
                className="max-w-full max-h-full object-contain"
                draggable={false}
                style={{
                  maxHeight: '80vh',
                  maxWidth: '100%'
                }}
                onError={(e) => {
                  console.error('Preview image failed to load:', imageUrl);
                  console.error('Image load error:', e);
                }}
                onLoad={() => {
                  console.log('Preview image loaded successfully:', imageUrl);
                }}
              />
            </motion.div>
          </div>

          {/* 裁切框指示 */}
          {cropMode && (
            <div className="absolute inset-4 border-2 border-dashed border-white/60 pointer-events-none">
              <div className="absolute -top-6 left-0 text-xs text-white font-medium">
                Crop Area
              </div>
            </div>
          )}
        </div>

        {/* iPhone 風格類別選擇器 */}
        <div className="mb-6">
          <div className="flex justify-center">
            <div className="bg-gray-100 rounded-full p-1 flex gap-1">
              {adjustmentCategories.map((category) => (
                <button
                  key={category.id}
                  onClick={() => setActiveCategory(category.id)}
                  className={`flex items-center gap-2 px-4 py-2 rounded-full text-sm font-medium transition-all duration-200 ${
                    activeCategory === category.id
                      ? 'bg-white text-korean-purple-700 shadow-sm'
                      : 'text-gray-600 hover:text-gray-800'
                  }`}
                >
                  {category.icon}
                  <span className="hidden sm:inline">{category.name}</span>
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* 調整控制面板 */}
        <AnimatePresence mode="wait">
          <motion.div
            key={activeCategory}
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            transition={{ duration: 0.3 }}
            className="space-y-4 mb-6 h-96 overflow-y-auto bg-gray-50 rounded-lg p-4"
          >
            {currentCategory?.adjustments.map((adj) => {
              const value = adjustments[adj.key as keyof PhotoAdjustments] as number;
              const displayValue = adj.multiplier ? Math.round(value * adj.multiplier) : value;

              return (
                <div key={adj.key} className="space-y-2">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      {adj.icon}
                      <span className="text-sm font-medium text-gray-700">{adj.name}</span>
                    </div>
                    <span className="text-sm text-gray-500 min-w-12">
                      {displayValue}{adj.unit || ''}
                    </span>
                  </div>

                  <div className="flex items-center gap-3">
                    <button
                      onClick={() => updateAdjustment(adj.key as keyof PhotoAdjustments, Math.max(adj.min, value - adj.step))}
                      className="p-1 rounded-md bg-white hover:bg-gray-100 transition-colors"
                    >
                      <ZoomOut size={14} />
                    </button>

                    <input
                      type="range"
                      min={adj.min}
                      max={adj.max}
                      step={adj.step}
                      value={value}
                      onChange={(e) => updateAdjustment(adj.key as keyof PhotoAdjustments, parseFloat(e.target.value))}
                      className="flex-1 h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
                      style={{
                        background: `linear-gradient(to right, #e5e7eb 0%, #e5e7eb ${((value - adj.min) / (adj.max - adj.min)) * 100}%, #6366f1 ${((value - adj.min) / (adj.max - adj.min)) * 100}%, #6366f1 100%)`
                      }}
                    />

                    <button
                      onClick={() => updateAdjustment(adj.key as keyof PhotoAdjustments, Math.min(adj.max, value + adj.step))}
                      className="p-1 rounded-md bg-white hover:bg-gray-100 transition-colors"
                    >
                      <ZoomIn size={14} />
                    </button>
                  </div>
                </div>
              );
            })}
          </motion.div>
        </AnimatePresence>

        {/* 快捷操作 */}
        <div className="flex flex-wrap gap-2 mb-6 justify-center">
          <button
            onClick={() => setCropMode(!cropMode)}
            className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
              cropMode
                ? 'bg-korean-pink-500 text-white'
                : 'bg-gray-200 text-gray-600 hover:bg-gray-300'
            }`}
          >
            <Crop size={16} />
            {cropMode ? 'Exit Crop' : 'Crop Mode'}
          </button>

          <button
            onClick={resetAdjustments}
            className="flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium bg-gray-200 text-gray-600 hover:bg-gray-300 transition-colors"
          >
            <RotateCcw size={16} />
            Reset All
          </button>
        </div>

        {/* 操作按鈕 */}
        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <Button
            variant="outline"
            onClick={onBack}
          >
            ← Back
          </Button>

          <Button
            variant="primary"
            size="lg"
            onClick={() => onConfirm(generateAIAdjustments())}
            className="px-12"
          >
            Looks Perfect! Continue →
          </Button>
        </div>

        {/* 提示 */}
        <div className="mt-6 text-center">
          <div className="inline-flex items-center gap-2 bg-korean-blue-50 rounded-full px-4 py-2 text-sm text-korean-blue-700">
            <Move size={16} />
            <span>
              {cropMode
                ? 'Drag to reposition your photo in crop mode'
                : `Adjust ${currentCategory?.name.toLowerCase()} settings above`
              }
            </span>
          </div>
        </div>
      </div>
    </motion.div>
  );
}