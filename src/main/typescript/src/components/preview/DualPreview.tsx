'use client';

import React from 'react';
import { motion } from 'framer-motion';
import {
  Download,
  Share2,
  Facebook,
  Instagram,
  Linkedin,
  Camera,
  Grid3x3,
  Circle
} from 'lucide-react';

interface PreviewMode {
  id: string;
  name: string;
  size: string;
  description: string;
  icon: React.ReactNode;
  aspectRatio: string;
  cropStyle: string;
}

const previewModes: PreviewMode[] = [
  {
    id: 'id-photo',
    name: '證件照',
    size: '2吋 (35×45mm)',
    description: '標準證件照規格',
    icon: <Camera size={20} />,
    aspectRatio: 'aspect-[35/45]',
    cropStyle: 'rounded-lg'
  },
  {
    id: 'instagram',
    name: 'Instagram',
    size: '1080×1080px',
    description: 'IG 大頭貼',
    icon: <Grid3x3 size={20} />,
    aspectRatio: 'aspect-square',
    cropStyle: 'rounded-lg'
  },
  {
    id: 'facebook',
    name: 'Facebook',
    size: '180×180px',
    description: 'FB 圓形頭像',
    icon: <Circle size={20} />,
    aspectRatio: 'aspect-square',
    cropStyle: 'rounded-full'
  },
  {
    id: 'linkedin',
    name: 'LinkedIn',
    size: '400×400px',
    description: '專業頭像',
    icon: <Linkedin size={20} />,
    aspectRatio: 'aspect-square',
    cropStyle: 'rounded-lg'
  }
];

interface DualPreviewProps {
  originalImage?: string;
  generatedImage?: string;
  isGenerating?: boolean;
  taskId?: string;
}

export default function DualPreview({
  originalImage,
  generatedImage,
  isGenerating = false,
  taskId
}: DualPreviewProps) {
  const [selectedPreview, setSelectedPreview] = React.useState<string>('id-photo');
  const selectedMode = previewModes.find(mode => mode.id === selectedPreview) || previewModes[0];

  const handleDownload = (format: string) => {
    if (generatedImage && taskId) {
      // 下載指定格式的圖片
      const downloadUrl = `/api/v1/images/results/${taskId}?format=${format}`;
      const link = document.createElement('a');
      link.href = downloadUrl;
      link.download = `portrait_${format}_${Date.now()}.jpg`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    }
  };

  const handleShare = (platform: string) => {
    if (!generatedImage) return;

    const shareText = '我用 AI 生成了專業形象照！快來試試看 ✨';
    const shareUrl = window.location.href;

    switch (platform) {
      case 'facebook':
        window.open(`https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(shareUrl)}&quote=${encodeURIComponent(shareText)}`, '_blank');
        break;
      case 'instagram':
        // Instagram 不支援直接分享連結，提供下載提示
        handleDownload('instagram');
        break;
      case 'linkedin':
        window.open(`https://www.linkedin.com/sharing/share-offsite/?url=${encodeURIComponent(shareUrl)}`, '_blank');
        break;
    }
  };

  return (
    <div className="space-y-6">
      {/* 雙預覽區域 */}
      <div className="grid md:grid-cols-2 gap-6">
        {/* 原始圖片預覽 */}
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          className="photo-booth-card p-6"
        >
          <div className="text-center mb-4">
            <h3 className="text-lg font-bold text-korean-purple-700 mb-1">
              原始照片
            </h3>
            <p className="text-sm text-korean-purple-600">
              上傳的原始圖片
            </p>
          </div>

          <div className="relative bg-gray-100 rounded-xl overflow-hidden mb-4">
            <div className="aspect-square flex items-center justify-center">
              {originalImage ? (
                <img
                  src={originalImage}
                  alt="原始照片"
                  className="w-full h-full object-cover"
                />
              ) : (
                <div className="text-gray-400 text-center">
                  <Camera size={48} className="mx-auto mb-2" />
                  <p>尚未上傳照片</p>
                </div>
              )}
            </div>
          </div>
        </motion.div>

        {/* 生成結果預覽 */}
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          className="photo-booth-card p-6"
        >
          <div className="text-center mb-4">
            <h3 className="text-lg font-bold text-korean-purple-700 mb-1">
              {selectedMode.name} 預覽
            </h3>
            <p className="text-sm text-korean-purple-600">
              {selectedMode.description} ({selectedMode.size})
            </p>
          </div>

          <div className="relative bg-gray-100 rounded-xl overflow-hidden mb-4">
            <div className={`${selectedMode.aspectRatio} flex items-center justify-center ${selectedMode.cropStyle} overflow-hidden`}>
              {isGenerating ? (
                <div className="text-center">
                  <div className="korean-loading mx-auto mb-2" />
                  <p className="text-sm text-gray-500">AI 生成中...</p>
                </div>
              ) : generatedImage ? (
                <img
                  src={generatedImage}
                  alt={`${selectedMode.name} 預覽`}
                  className={`w-full h-full object-cover ${selectedMode.cropStyle}`}
                />
              ) : (
                <div className="text-gray-400 text-center">
                  <selectedMode.icon.type size={48} className="mx-auto mb-2" />
                  <p className="text-sm">等待生成</p>
                </div>
              )}
            </div>
          </div>

          {/* 預覽模式切換 */}
          <div className="flex gap-2 justify-center mb-4 overflow-x-auto">
            {previewModes.map((mode) => (
              <button
                key={mode.id}
                onClick={() => setSelectedPreview(mode.id)}
                className={`
                  flex items-center gap-2 px-3 py-2 rounded-lg text-xs font-medium
                  transition-all duration-200 whitespace-nowrap
                  ${selectedPreview === mode.id
                    ? 'bg-korean-pink-500 text-white shadow-lg'
                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                  }
                `}
              >
                {mode.icon}
                {mode.name}
              </button>
            ))}
          </div>
        </motion.div>
      </div>

      {/* 多平台效果預覽 */}
      {generatedImage && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="photo-booth-card p-6"
        >
          <h4 className="text-lg font-bold text-korean-purple-700 mb-4 text-center">
            🌐 各平台效果預覽
          </h4>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {/* Facebook 預覽 */}
            <div className="text-center space-y-2">
              <div className="bg-blue-600 p-3 rounded-lg">
                <Facebook className="text-white mx-auto mb-2" size={20} />
                <div className="w-12 h-12 mx-auto rounded-full overflow-hidden border-2 border-white">
                  <img src={generatedImage} alt="FB" className="w-full h-full object-cover" />
                </div>
              </div>
              <p className="text-xs text-gray-600">Facebook 頭像</p>
            </div>

            {/* Instagram 預覽 */}
            <div className="text-center space-y-2">
              <div className="bg-gradient-to-br from-purple-500 to-pink-500 p-3 rounded-lg">
                <Instagram className="text-white mx-auto mb-2" size={20} />
                <div className="w-12 h-12 mx-auto rounded-lg overflow-hidden border-2 border-white">
                  <img src={generatedImage} alt="IG" className="w-full h-full object-cover" />
                </div>
              </div>
              <p className="text-xs text-gray-600">Instagram 大頭貼</p>
            </div>

            {/* LinkedIn 預覽 */}
            <div className="text-center space-y-2">
              <div className="bg-blue-700 p-3 rounded-lg">
                <Linkedin className="text-white mx-auto mb-2" size={20} />
                <div className="w-12 h-12 mx-auto rounded-lg overflow-hidden border-2 border-white">
                  <img src={generatedImage} alt="LinkedIn" className="w-full h-full object-cover" />
                </div>
              </div>
              <p className="text-xs text-gray-600">LinkedIn 專業照</p>
            </div>

            {/* 證件照預覽 */}
            <div className="text-center space-y-2">
              <div className="bg-gray-600 p-3 rounded-lg">
                <Camera className="text-white mx-auto mb-2" size={20} />
                <div className="w-8 h-10 mx-auto rounded overflow-hidden border-2 border-white">
                  <img src={generatedImage} alt="證件照" className="w-full h-full object-cover" />
                </div>
              </div>
              <p className="text-xs text-gray-600">2吋證件照</p>
            </div>
          </div>
        </motion.div>
      )}

      {/* 操作按鈕 */}
      {generatedImage && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="flex flex-wrap gap-3 justify-center"
        >
          {/* 下載按鈕 */}
          <div className="flex gap-2">
            <button
              onClick={() => handleDownload('jpg')}
              className="korean-button flex items-center gap-2"
            >
              <Download size={16} />
              JPG高解析
            </button>
            <button
              onClick={() => handleDownload('png')}
              className="korean-button-secondary flex items-center gap-2"
            >
              <Download size={16} />
              PNG透明
            </button>
          </div>

          {/* 分享按鈕 */}
          <div className="flex gap-2">
            <button
              onClick={() => handleShare('facebook')}
              className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-full flex items-center gap-2 transition-all duration-200"
            >
              <Facebook size={16} />
              FB分享
            </button>
            <button
              onClick={() => handleShare('instagram')}
              className="bg-gradient-to-r from-purple-500 to-pink-500 hover:from-purple-600 hover:to-pink-600 text-white px-4 py-2 rounded-full flex items-center gap-2 transition-all duration-200"
            >
              <Instagram size={16} />
              下載IG版
            </button>
          </div>

          {/* 批次下載 */}
          <button
            onClick={() => handleDownload('zip')}
            className="bg-korean-purple-500 hover:bg-korean-purple-600 text-white px-6 py-2 rounded-full flex items-center gap-2 transition-all duration-200"
          >
            <Share2 size={16} />
            下載全尺寸 ZIP
          </button>
        </motion.div>
      )}
    </div>
  );
}