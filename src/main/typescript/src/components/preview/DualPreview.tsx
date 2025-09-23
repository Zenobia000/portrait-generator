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
      try {
        // 使用 ApiService 獲取正確的下載 URL
        const downloadUrl = `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8002/api/v1'}/images/results/${taskId}?format=${format}`;
        const link = document.createElement('a');
        link.href = downloadUrl;
        link.download = `portrait_${format}_${Date.now()}.${format === 'png' ? 'png' : 'jpg'}`;
        link.target = '_blank'; // 在新窗口打開以防止 CORS 問題
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
      } catch (error) {
        console.error('Download failed:', error);
        // 如果下載失敗，嘗試在新窗口打開
        const downloadUrl = `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8002/api/v1'}/images/results/${taskId}?format=${format}`;
        window.open(downloadUrl, '_blank');
      }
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
    <div className="space-y-6 w-full">
      {/* 雙預覽區域 - 響應式佈局 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 lg:gap-6">
        {/* 原始圖片預覽 */}
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          className="photo-booth-card p-4 lg:p-6"
        >
          <div className="text-center mb-4">
            <h3 className="text-lg font-bold text-korean-purple-700 mb-1">
              原始照片
            </h3>
            <p className="text-sm text-korean-purple-600">
              上傳的原始圖片
            </p>
          </div>

          <div className="relative bg-gray-100 rounded-xl overflow-hidden mb-4 mx-auto max-w-sm">
            <div className="aspect-square flex items-center justify-center">
              {originalImage ? (
                <img
                  src={originalImage}
                  alt="原始照片"
                  className="w-full h-full object-cover rounded-xl"
                  onError={(e) => {
                    console.error('原始圖片載入失敗:', originalImage);
                    const target = e.currentTarget;
                    target.style.display = 'none';
                    target.parentElement?.classList.add('bg-red-50', 'border-2', 'border-red-200');
                    if (target.parentElement) {
                      target.parentElement.innerHTML = `
                        <div class="text-red-500 text-center p-8">
                          <svg class="mx-auto mb-2 w-12 h-12" fill="currentColor" viewBox="0 0 24 24">
                            <path d="M12 2L13.09 8.26L22 9L17 14L18.18 22L12 19L5.82 22L7 14L2 9L10.91 8.26L12 2Z"/>
                          </svg>
                          <p class="text-sm font-medium">圖片載入失敗</p>
                          <p class="text-xs text-red-400 mt-1">請重新上傳照片</p>
                        </div>
                      `;
                    }
                  }}
                />
              ) : (
                <div className="text-gray-400 text-center p-8">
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
          className="photo-booth-card p-4 lg:p-6"
        >
          <div className="text-center mb-4">
            <h3 className="text-lg font-bold text-korean-purple-700 mb-1">
              {selectedMode.name} 預覽
            </h3>
            <p className="text-sm text-korean-purple-600">
              {selectedMode.description} ({selectedMode.size})
            </p>
          </div>

          <div className="relative bg-gray-100 rounded-xl overflow-hidden mb-4 mx-auto max-w-sm">
            <div className={`${selectedMode.aspectRatio} flex items-center justify-center ${selectedMode.cropStyle} overflow-hidden min-h-[200px]`}>
              {isGenerating ? (
                <div className="text-center p-8">
                  <div className="korean-loading mx-auto mb-2" />
                  <p className="text-sm text-gray-500">AI 生成中...</p>
                </div>
              ) : generatedImage ? (
                <img
                  src={generatedImage}
                  alt={`${selectedMode.name} 預覽`}
                  className={`w-full h-full object-cover ${selectedMode.cropStyle}`}
                  onError={(e) => {
                    console.error('生成圖片載入失敗:', generatedImage);
                    const target = e.currentTarget;
                    target.style.display = 'none';
                    target.parentElement?.classList.add('bg-yellow-50', 'border-2', 'border-yellow-200');
                    if (target.parentElement) {
                      target.parentElement.innerHTML = `
                        <div class="text-yellow-600 text-center p-8">
                          <svg class="mx-auto mb-2 w-12 h-12" fill="currentColor" viewBox="0 0 24 24">
                            <path d="M12 2L13.09 8.26L22 9L17 14L18.18 22L12 19L5.82 22L7 14L2 9L10.91 8.26L12 2Z"/>
                          </svg>
                          <p class="text-sm font-medium">生成圖片載入失敗</p>
                          <p class="text-xs text-yellow-500 mt-1">請稍後重試或重新生成</p>
                        </div>
                      `;
                    }
                  }}
                />
              ) : (
                <div className="text-gray-400 text-center p-8">
                  {React.cloneElement(selectedMode.icon as React.ReactElement, { size: 48, className: "mx-auto mb-2" })}
                  <p className="text-sm">等待生成</p>
                </div>
              )}
            </div>
          </div>

          {/* 預覽模式切換 - 響應式設計 */}
          <div className="flex flex-wrap gap-2 justify-center mb-4">
            {previewModes.map((mode) => (
              <button
                key={mode.id}
                onClick={() => setSelectedPreview(mode.id)}
                className={`
                  flex items-center gap-1 px-2 py-1 rounded-lg text-xs font-medium
                  transition-all duration-200 whitespace-nowrap
                  ${selectedPreview === mode.id
                    ? 'bg-korean-pink-500 text-white shadow-lg'
                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                  }
                `}
              >
                {React.cloneElement(mode.icon as React.ReactElement, { size: 16 })}
                <span className="hidden sm:inline">{mode.name}</span>
              </button>
            ))}
          </div>
        </motion.div>
      </div>

      {/* 多平台效果預覽 - 改善響應式設計 */}
      {generatedImage && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="photo-booth-card p-4 lg:p-6"
        >
          <h4 className="text-lg font-bold text-korean-purple-700 mb-6 text-center">
            🌐 各平台效果預覽
          </h4>

          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 lg:gap-6 max-w-4xl mx-auto">
            {/* Facebook 預覽 */}
            <div className="text-center space-y-3">
              <div className="bg-blue-600 p-4 rounded-xl shadow-lg hover:shadow-xl transition-shadow">
                <Facebook className="text-white mx-auto mb-3" size={24} />
                <div className="w-16 h-16 lg:w-20 lg:h-20 mx-auto rounded-full overflow-hidden border-3 border-white shadow-md">
                  <img
                    src={generatedImage}
                    alt="Facebook 頭像預覽"
                    className="w-full h-full object-cover"
                    onError={(e) => {
                      console.error('Facebook 預覽圖片載入失敗:', generatedImage);
                      const target = e.currentTarget;
                      target.style.opacity = '0.5';
                      target.style.filter = 'grayscale(100%)';
                    }}
                  />
                </div>
              </div>
              <p className="text-sm text-gray-600 font-medium">Facebook</p>
              <p className="text-xs text-gray-500">圓形頭像</p>
            </div>

            {/* Instagram 預覽 */}
            <div className="text-center space-y-3">
              <div className="bg-gradient-to-br from-purple-500 to-pink-500 p-4 rounded-xl shadow-lg hover:shadow-xl transition-shadow">
                <Instagram className="text-white mx-auto mb-3" size={24} />
                <div className="w-16 h-16 lg:w-20 lg:h-20 mx-auto rounded-xl overflow-hidden border-3 border-white shadow-md">
                  <img
                    src={generatedImage}
                    alt="Instagram 大頭貼預覽"
                    className="w-full h-full object-cover"
                    onError={(e) => {
                      console.error('Instagram 預覽圖片載入失敗:', generatedImage);
                      const target = e.currentTarget;
                      target.style.opacity = '0.5';
                      target.style.filter = 'grayscale(100%)';
                    }}
                  />
                </div>
              </div>
              <p className="text-sm text-gray-600 font-medium">Instagram</p>
              <p className="text-xs text-gray-500">方形大頭貼</p>
            </div>

            {/* LinkedIn 預覽 */}
            <div className="text-center space-y-3">
              <div className="bg-blue-700 p-4 rounded-xl shadow-lg hover:shadow-xl transition-shadow">
                <Linkedin className="text-white mx-auto mb-3" size={24} />
                <div className="w-16 h-16 lg:w-20 lg:h-20 mx-auto rounded-lg overflow-hidden border-3 border-white shadow-md">
                  <img
                    src={generatedImage}
                    alt="LinkedIn 專業照預覽"
                    className="w-full h-full object-cover"
                    onError={(e) => {
                      console.error('LinkedIn 預覽圖片載入失敗:', generatedImage);
                      const target = e.currentTarget;
                      target.style.opacity = '0.5';
                      target.style.filter = 'grayscale(100%)';
                    }}
                  />
                </div>
              </div>
              <p className="text-sm text-gray-600 font-medium">LinkedIn</p>
              <p className="text-xs text-gray-500">專業頭像</p>
            </div>

            {/* 證件照預覽 */}
            <div className="text-center space-y-3">
              <div className="bg-gray-600 p-4 rounded-xl shadow-lg hover:shadow-xl transition-shadow">
                <Camera className="text-white mx-auto mb-3" size={24} />
                <div className="w-12 h-16 lg:w-16 lg:h-20 mx-auto rounded-lg overflow-hidden border-3 border-white shadow-md">
                  <img
                    src={generatedImage}
                    alt="證件照預覽"
                    className="w-full h-full object-cover"
                    onError={(e) => {
                      console.error('證件照預覽圖片載入失敗:', generatedImage);
                      const target = e.currentTarget;
                      target.style.opacity = '0.5';
                      target.style.filter = 'grayscale(100%)';
                    }}
                  />
                </div>
              </div>
              <p className="text-sm text-gray-600 font-medium">證件照</p>
              <p className="text-xs text-gray-500">2吋標準</p>
            </div>
          </div>

          {/* 平台效果說明 */}
          <div className="mt-6 p-4 bg-korean-blue-50 rounded-xl border border-korean-blue-200">
            <p className="text-sm text-korean-blue-700 text-center">
              💡 每個平台都針對特定尺寸和風格進行了最佳化處理
            </p>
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