'use client';

import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Sparkles, Crown, Palette, Coffee } from 'lucide-react';
import toast from 'react-hot-toast';

import LoadingSpinner from '../ui/LoadingSpinner';
import ApiService from '@/services/api';
import type { StyleType, StyleInfo } from '@/types/api';

interface StyleSelectorProps {
  selectedStyle: StyleType | null;
  onStyleSelect: (style: StyleType) => void;
  className?: string;
}

// 預設風格資訊（備用）
const DEFAULT_STYLES: Record<StyleType, StyleInfo> = {
  professional: {
    id: 'professional',
    name: '專業商務',
    description: '正式商務風格，適合履歷和職場使用',
    preview_url: '/styles/professional.jpg',
    emoji: '👔',
    prompt_template: 'Professional business portrait',
    is_premium: false,
    order: 0,
    example_images: [],
  },
  korean: {
    id: 'korean',
    name: '韓式甜美',
    description: '韓國拍貼機風格，柔和甜美的效果',
    preview_url: '/styles/korean.jpg',
    emoji: '🌸',
    prompt_template: 'Korean-style sweet portrait',
    is_premium: false,
    order: 1,
    example_images: [],
  },
  creative: {
    id: 'creative',
    name: '創意藝術',
    description: '充滿創意和個性的藝術風格',
    preview_url: '/styles/creative.jpg',
    emoji: '🎨',
    prompt_template: 'Creative artistic portrait',
    is_premium: true,
    order: 2,
    example_images: [],
  },
  casual: {
    id: 'casual',
    name: '休閒自然',
    description: '輕鬆自然的生活風格',
    preview_url: '/styles/casual.jpg',
    emoji: '☕',
    prompt_template: 'Casual natural portrait',
    is_premium: false,
    order: 3,
    example_images: [],
  },
};

const StyleSelector: React.FC<StyleSelectorProps> = ({
  selectedStyle,
  onStyleSelect,
  className = '',
}) => {
  const [styles, setStyles] = useState<StyleInfo[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStyles = async () => {
      try {
        const response = await ApiService.getStyles();
        setStyles(response.styles);
      } catch (error) {
        console.error('Failed to fetch styles:', error);
        // 使用預設風格作為備用
        setStyles(Object.values(DEFAULT_STYLES));
        toast.error('載入風格選項失敗，使用預設選項');
      } finally {
        setLoading(false);
      }
    };

    fetchStyles();
  }, []);

  const getStyleIcon = (styleId: string) => {
    switch (styleId) {
      case 'professional':
        return <Crown size={24} className="text-korean-blue-500" />;
      case 'korean':
        return <Sparkles size={24} className="text-korean-pink-500" />;
      case 'creative':
        return <Palette size={24} className="text-korean-purple-500" />;
      case 'casual':
        return <Coffee size={24} className="text-amber-500" />;
      default:
        return <Sparkles size={24} className="text-korean-pink-500" />;
    }
  };

  const getStyleGradient = (styleId: string) => {
    switch (styleId) {
      case 'professional':
        return 'from-korean-blue-100 to-korean-blue-200';
      case 'korean':
        return 'from-korean-pink-100 to-korean-pink-200';
      case 'creative':
        return 'from-korean-purple-100 to-korean-purple-200';
      case 'casual':
        return 'from-amber-100 to-amber-200';
      default:
        return 'from-korean-pink-100 to-korean-pink-200';
    }
  };

  if (loading) {
    return (
      <div className={`flex justify-center ${className}`}>
        <LoadingSpinner size="lg" text="載入風格選項..." />
      </div>
    );
  }

  return (
    <div className={`w-full ${className}`}>
      <div className="text-center mb-8">
        <h2 className="korean-title mb-3">選擇你喜歡的風格</h2>
        <p className="korean-subtitle">每種風格都有獨特的魅力，選擇最適合你的吧！</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <AnimatePresence>
          {styles.map((style, index) => {
            const isSelected = selectedStyle === style.id;
            const isPremium = style.is_premium;

            return (
              <motion.div
                key={style.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                transition={{
                  duration: 0.3,
                  delay: index * 0.1,
                  type: 'spring',
                  stiffness: 300,
                  damping: 20,
                }}
                whileHover={{ y: -5 }}
                whileTap={{ scale: 0.98 }}
                className={`style-card relative p-6 ${isSelected ? 'selected' : ''}`}
                onClick={() => onStyleSelect(style.id as StyleType)}
              >
                {/* Premium 標籤 */}
                {isPremium && (
                  <div className="absolute top-3 right-3 bg-gradient-to-r from-yellow-400 to-orange-500 text-white text-xs px-2 py-1 rounded-full font-bold shadow-lg">
                    <Crown size={12} className="inline mr-1" />
                    PRO
                  </div>
                )}

                {/* 風格圖示和 emoji */}
                <div className={`w-full h-32 bg-gradient-to-br ${getStyleGradient(style.id)} rounded-xl mb-4 flex flex-col items-center justify-center relative overflow-hidden`}>
                  {/* 背景裝飾 */}
                  <div className="absolute inset-0 opacity-10">
                    <div className="absolute top-2 left-2 w-4 h-4 bg-white rounded-full" />
                    <div className="absolute bottom-3 right-3 w-6 h-6 bg-white rounded-full" />
                    <div className="absolute top-1/2 right-2 w-2 h-2 bg-white rounded-full" />
                  </div>

                  {/* 主要圖示 */}
                  <motion.div
                    animate={{
                      scale: isSelected ? [1, 1.2, 1] : 1,
                      rotate: isSelected ? [0, 360, 0] : 0,
                    }}
                    transition={{ duration: 0.6 }}
                    className="z-10"
                  >
                    {getStyleIcon(style.id)}
                  </motion.div>

                  {/* Emoji */}
                  <motion.div
                    className="text-3xl mt-2 z-10"
                    animate={{
                      y: isSelected ? [-5, 5, -5] : 0,
                    }}
                    transition={{
                      duration: 2,
                      repeat: isSelected ? Infinity : 0,
                    }}
                  >
                    {style.emoji}
                  </motion.div>
                </div>

                {/* 風格資訊 */}
                <div className="text-center space-y-2">
                  <h3 className="text-lg font-bold text-gray-800">
                    {style.name}
                  </h3>
                  <p className="text-sm text-gray-600 leading-relaxed">
                    {style.description}
                  </p>
                </div>

                {/* 選中指示器 */}
                <AnimatePresence>
                  {isSelected && (
                    <motion.div
                      initial={{ scale: 0, opacity: 0 }}
                      animate={{ scale: 1, opacity: 1 }}
                      exit={{ scale: 0, opacity: 0 }}
                      transition={{ type: 'spring', stiffness: 400, damping: 20 }}
                      className="absolute inset-0 border-4 border-korean-pink-400 rounded-2xl pointer-events-none"
                    >
                      <div className="absolute -top-2 -right-2 w-8 h-8 bg-korean-pink-500 rounded-full flex items-center justify-center shadow-lg">
                        <motion.div
                          initial={{ scale: 0 }}
                          animate={{ scale: 1 }}
                          transition={{ delay: 0.1 }}
                          className="text-white text-sm font-bold"
                        >
                          ✓
                        </motion.div>
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>

                {/* 懸停效果 */}
                <motion.div
                  className="absolute inset-0 bg-gradient-to-t from-korean-pink-500/10 to-transparent rounded-2xl opacity-0 pointer-events-none"
                  whileHover={{ opacity: 1 }}
                  transition={{ duration: 0.3 }}
                />
              </motion.div>
            );
          })}
        </AnimatePresence>
      </div>

      {/* 風格說明 */}
      <AnimatePresence>
        {selectedStyle && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.3 }}
            className="mt-8 photo-booth-card p-6 text-center"
          >
            <div className="flex items-center justify-center gap-3 mb-4">
              {getStyleIcon(selectedStyle)}
              <h3 className="text-xl font-bold text-korean-purple-700">
                已選擇：{styles.find(s => s.id === selectedStyle)?.name}
              </h3>
              <span className="text-2xl">
                {styles.find(s => s.id === selectedStyle)?.emoji}
              </span>
            </div>
            <p className="text-korean-purple-600 font-medium">
              {styles.find(s => s.id === selectedStyle)?.description}
            </p>

            {/* 閃爍提示 */}
            <motion.div
              className="mt-4 text-sm text-korean-pink-500"
              animate={{ opacity: [0.5, 1, 0.5] }}
              transition={{ duration: 2, repeat: Infinity }}
            >
              ✨ 太棒了！現在可以開始生成你的專屬形象照囉 ✨
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default StyleSelector;