'use client';

import React, { useState, useRef } from 'react';
import { motion } from 'framer-motion';
import { RotateCcw, Move, ZoomIn, ZoomOut, Crop } from 'lucide-react';
import Button from '../ui/Button';

interface PhotoPreviewProps {
  imageUrl: string;
  onConfirm: () => void;
  onBack: () => void;
}

export default function PhotoPreview({ imageUrl, onConfirm, onBack }: PhotoPreviewProps) {
  const [rotation, setRotation] = useState(0);
  const [scale, setScale] = useState(1);
  const [position, setPosition] = useState({ x: 0, y: 0 });
  const [isDragging, setIsDragging] = useState(false);
  const [dragStart, setDragStart] = useState({ x: 0, y: 0 });
  const [cropMode, setCropMode] = useState(false);

  const imageRef = useRef<HTMLDivElement>(null);

  const handleMouseDown = (e: React.MouseEvent) => {
    if (!cropMode) return;
    setIsDragging(true);
    setDragStart({
      x: e.clientX - position.x,
      y: e.clientY - position.y
    });
  };

  const handleMouseMove = (e: React.MouseEvent) => {
    if (!isDragging || !cropMode) return;
    setPosition({
      x: e.clientX - dragStart.x,
      y: e.clientY - dragStart.y
    });
  };

  const handleMouseUp = () => {
    setIsDragging(false);
  };

  const resetAdjustments = () => {
    setRotation(0);
    setScale(1);
    setPosition({ x: 0, y: 0 });
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      className="w-full max-w-4xl mx-auto"
    >
      <div className="photo-booth-card p-6">
        {/* 標題 */}
        <div className="text-center mb-6">
          <h3 className="text-2xl font-bold text-korean-purple-700 mb-2">
            Preview & Adjust
          </h3>
          <p className="text-korean-purple-600">
            Fine-tune your photo before creating the perfect portrait
          </p>
        </div>

        {/* 預覽區域 */}
        <div className="bg-gray-100 rounded-xl overflow-hidden mb-6 relative">
          <div
            className="aspect-square flex items-center justify-center cursor-move"
            onMouseDown={handleMouseDown}
            onMouseMove={handleMouseMove}
            onMouseUp={handleMouseUp}
            onMouseLeave={handleMouseUp}
          >
            <motion.div
              ref={imageRef}
              className="relative"
              style={{
                transform: `translate(${position.x}px, ${position.y}px) rotate(${rotation}deg) scale(${scale})`,
              }}
              animate={{
                transform: `translate(${position.x}px, ${position.y}px) rotate(${rotation}deg) scale(${scale})`,
              }}
              transition={{ type: "spring", stiffness: 100, damping: 20 }}
            >
              <img
                src={imageUrl}
                alt="Preview"
                className="max-w-full max-h-full object-contain"
                draggable={false}
              />
            </motion.div>
          </div>

          {/* 裁切框指示 */}
          {cropMode && (
            <div className="absolute inset-4 border-2 border-dashed border-korean-pink-400 pointer-events-none">
              <div className="absolute -top-6 left-0 text-xs text-korean-pink-600 font-medium">
                Crop Area
              </div>
            </div>
          )}
        </div>

        {/* 調整控制 */}
        <div className="space-y-4 mb-6">
          {/* 縮放控制 */}
          <div className="flex items-center gap-4">
            <span className="text-sm font-medium text-gray-600 min-w-16">Scale:</span>
            <button
              onClick={() => setScale(Math.max(0.5, scale - 0.1))}
              className="p-2 rounded-lg bg-gray-200 hover:bg-gray-300 transition-colors"
            >
              <ZoomOut size={16} />
            </button>
            <input
              type="range"
              min="0.5"
              max="2"
              step="0.1"
              value={scale}
              onChange={(e) => setScale(parseFloat(e.target.value))}
              className="flex-1 h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer slider"
            />
            <button
              onClick={() => setScale(Math.min(2, scale + 0.1))}
              className="p-2 rounded-lg bg-gray-200 hover:bg-gray-300 transition-colors"
            >
              <ZoomIn size={16} />
            </button>
            <span className="text-sm text-gray-500 min-w-12">{Math.round(scale * 100)}%</span>
          </div>

          {/* 旋轉控制 */}
          <div className="flex items-center gap-4">
            <span className="text-sm font-medium text-gray-600 min-w-16">Rotate:</span>
            <button
              onClick={() => setRotation(rotation - 90)}
              className="p-2 rounded-lg bg-gray-200 hover:bg-gray-300 transition-colors"
            >
              <RotateCcw size={16} />
            </button>
            <input
              type="range"
              min="-180"
              max="180"
              step="15"
              value={rotation}
              onChange={(e) => setRotation(parseInt(e.target.value))}
              className="flex-1 h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer slider"
            />
            <button
              onClick={() => setRotation(rotation + 90)}
              className="p-2 rounded-lg bg-gray-200 hover:bg-gray-300 transition-colors"
            >
              <RotateCcw size={16} className="transform scale-x-[-1]" />
            </button>
            <span className="text-sm text-gray-500 min-w-12">{rotation}°</span>
          </div>

          {/* 功能切換 */}
          <div className="flex gap-2">
            <button
              onClick={() => setCropMode(!cropMode)}
              className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                cropMode
                  ? 'bg-korean-pink-500 text-white'
                  : 'bg-gray-200 text-gray-600 hover:bg-gray-300'
              }`}
            >
              <Crop size={16} />
              Crop Mode
            </button>

            <button
              onClick={resetAdjustments}
              className="flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium bg-gray-200 text-gray-600 hover:bg-gray-300 transition-colors"
            >
              <RotateCcw size={16} />
              Reset
            </button>
          </div>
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
            onClick={onConfirm}
            className="px-12"
          >
            Looks Perfect! Continue →
          </Button>
        </div>

        {/* 提示 */}
        <div className="mt-6 text-center">
          <div className="inline-flex items-center gap-2 bg-korean-blue-50 rounded-full px-4 py-2 text-sm text-korean-blue-700">
            <Move size={16} />
            <span>{cropMode ? 'Drag to reposition your photo' : 'Enable crop mode to adjust position'}</span>
          </div>
        </div>
      </div>
    </motion.div>
  );
}