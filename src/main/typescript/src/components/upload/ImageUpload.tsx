'use client';

import React, { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { motion, AnimatePresence } from 'framer-motion';
import { Upload, Image as ImageIcon, X, Check, AlertCircle } from 'lucide-react';
import toast from 'react-hot-toast';
import Image from 'next/image';

import Button from '../ui/Button';
import LoadingSpinner from '../ui/LoadingSpinner';
import ApiService from '@/services/api';
import type { ImageInfo } from '@/types/api';

interface ImageUploadProps {
  onImageUploaded: (imageInfo: ImageInfo) => void;
  className?: string;
}

const ImageUpload: React.FC<ImageUploadProps> = ({
  onImageUploaded,
  className = '',
}) => {
  const [uploading, setUploading] = useState(false);
  const [uploadedImage, setUploadedImage] = useState<string | null>(null);
  const [imageInfo, setImageInfo] = useState<ImageInfo | null>(null);
  const [dragActive, setDragActive] = useState(false);

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (!file) return;

    // 檢查檔案大小 (10MB)
    if (file.size > 10 * 1024 * 1024) {
      toast.error('檔案太大！請選擇小於 10MB 的圖片');
      return;
    }

    // 檢查檔案類型
    if (!file.type.startsWith('image/')) {
      toast.error('請選擇圖片檔案');
      return;
    }

    setUploading(true);

    try {
      // 顯示預覽
      const reader = new FileReader();
      reader.onload = (e) => {
        setUploadedImage(e.target?.result as string);
      };
      reader.readAsDataURL(file);

      // 上傳圖片
      const response = await ApiService.uploadImage(file);

      if (response.success) {
        setImageInfo(response.image_info);
        onImageUploaded(response.image_info);
        toast.success('🎉 圖片上傳成功！');
      } else {
        toast.error('上傳失敗：' + response.message);
        setUploadedImage(null);
      }
    } catch (error: any) {
      console.error('Upload error:', error);
      const errorMessage = error.response?.data?.detail || error.message || '上傳失敗，請重試';
      toast.error(errorMessage);
      setUploadedImage(null);
    } finally {
      setUploading(false);
    }
  }, [onImageUploaded]);

  const {
    getRootProps,
    getInputProps,
    isDragActive,
    isDragReject,
  } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.jpeg', '.jpg', '.png', '.webp']
    },
    maxFiles: 1,
    disabled: uploading,
    onDragEnter: () => setDragActive(true),
    onDragLeave: () => setDragActive(false),
  });

  const clearImage = () => {
    setUploadedImage(null);
    setImageInfo(null);
    setDragActive(false);
  };

  const dropzoneClassName = `
    upload-zone cursor-pointer transition-all duration-300
    ${isDragActive || dragActive ? 'active' : ''}
    ${isDragReject ? 'border-red-400 bg-red-50/20' : ''}
    ${uploading ? 'pointer-events-none opacity-75' : ''}
    ${uploadedImage ? 'border-green-400 bg-green-50/20' : ''}
    ${className}
  `;

  return (
    <div className="w-full">
      <AnimatePresence mode="wait">
        {!uploadedImage ? (
          <motion.div
            key="upload-zone"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.3 }}
          >
            <div {...getRootProps()} className={dropzoneClassName}>
              <input {...getInputProps()} />

              {uploading ? (
                <LoadingSpinner size="lg" text="正在上傳圖片..." />
              ) : (
                <motion.div
                  className="flex flex-col items-center gap-6"
                  whileHover={{ scale: 1.02 }}
                  transition={{ type: 'spring', stiffness: 300, damping: 20 }}
                >
                  {/* 上傳圖示 */}
                  <motion.div
                    className="relative"
                    animate={{
                      y: isDragActive ? -10 : 0,
                    }}
                    transition={{ type: 'spring', stiffness: 400, damping: 17 }}
                  >
                    <div className="w-24 h-24 bg-gradient-to-br from-korean-pink-100 to-korean-purple-100 rounded-full flex items-center justify-center shadow-lg">
                      <Upload
                        size={40}
                        className={`text-korean-pink-500 transition-transform duration-300 ${
                          isDragActive ? 'scale-110' : ''
                        }`}
                      />
                    </div>

                    {/* 裝飾性元素 */}
                    <motion.div
                      className="absolute -top-2 -right-2 w-6 h-6 bg-korean-purple-400 rounded-full"
                      animate={{ scale: [1, 1.2, 1] }}
                      transition={{ duration: 2, repeat: Infinity }}
                    />
                    <motion.div
                      className="absolute -bottom-1 -left-1 w-4 h-4 bg-korean-pink-400 rounded-full"
                      animate={{ scale: [1, 1.3, 1] }}
                      transition={{ duration: 2, repeat: Infinity, delay: 0.5 }}
                    />
                  </motion.div>

                  {/* 標題和說明 */}
                  <div className="text-center space-y-2">
                    <h3 className="text-2xl font-bold text-korean-pink-600">
                      {isDragActive ? '📸 放開來上傳' : '📷 上傳你的照片'}
                    </h3>
                    <p className="text-korean-purple-600 font-medium">
                      {isDragActive
                        ? '就快好了！'
                        : '拖拉圖片到這裡，或點擊選擇檔案'
                      }
                    </p>
                    <div className="text-sm text-gray-500 space-y-1">
                      <p>支援 JPG、PNG、WebP 格式</p>
                      <p>檔案大小限制：10MB</p>
                      <p>建議尺寸：800x800 像素以上</p>
                    </div>
                  </div>

                  {/* 選擇檔案按鈕 */}
                  <Button
                    variant="primary"
                    size="lg"
                    icon={ImageIcon}
                    className="shadow-lg hover:shadow-xl"
                  >
                    選擇照片
                  </Button>

                  {/* 提示動畫 */}
                  <motion.div
                    className="flex gap-2 text-korean-pink-400"
                    animate={{ opacity: [0.5, 1, 0.5] }}
                    transition={{ duration: 2, repeat: Infinity }}
                  >
                    <span>✨</span>
                    <span>讓我們來創造美麗的形象照吧</span>
                    <span>✨</span>
                  </motion.div>
                </motion.div>
              )}
            </div>
          </motion.div>
        ) : (
          <motion.div
            key="uploaded-image"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.9 }}
            transition={{ duration: 0.3 }}
            className="photo-booth-card p-6"
          >
            {/* 上傳成功標題 */}
            <div className="flex items-center gap-3 mb-6">
              <div className="w-8 h-8 bg-green-500 rounded-full flex items-center justify-center">
                <Check size={20} className="text-white" />
              </div>
              <h3 className="text-xl font-bold text-green-600">上傳成功！</h3>
            </div>

            {/* 圖片預覽 */}
            <div className="relative">
              <div className="relative w-full h-64 bg-gray-100 rounded-2xl overflow-hidden">
                <Image
                  src={uploadedImage}
                  alt="Uploaded image"
                  fill
                  className="object-cover"
                  priority
                />

                {/* 移除按鈕 */}
                <button
                  onClick={clearImage}
                  className="absolute top-3 right-3 w-8 h-8 bg-red-500 hover:bg-red-600 text-white rounded-full flex items-center justify-center transition-colors duration-200 shadow-lg"
                  title="移除圖片"
                >
                  <X size={16} />
                </button>
              </div>

              {/* 圖片資訊 */}
              {imageInfo && (
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.2 }}
                  className="mt-4 bg-white/50 rounded-xl p-4 backdrop-blur-sm"
                >
                  <h4 className="font-semibold text-korean-purple-700 mb-2">圖片資訊</h4>
                  <div className="grid grid-cols-2 gap-3 text-sm text-gray-600">
                    <div>
                      <span className="font-medium">檔案名稱：</span>
                      <br />
                      {imageInfo.filename}
                    </div>
                    <div>
                      <span className="font-medium">尺寸：</span>
                      <br />
                      {imageInfo.dimensions[0]} × {imageInfo.dimensions[1]}
                    </div>
                    <div>
                      <span className="font-medium">格式：</span>
                      <br />
                      {imageInfo.format}
                    </div>
                    <div>
                      <span className="font-medium">檔案大小：</span>
                      <br />
                      {(imageInfo.size / 1024 / 1024).toFixed(2)} MB
                    </div>
                  </div>

                  {/* 人臉偵測結果 */}
                  <div className="mt-3 flex items-center gap-2">
                    {imageInfo.face_detected ? (
                      <>
                        <div className="w-4 h-4 bg-green-500 rounded-full flex items-center justify-center">
                          <Check size={10} className="text-white" />
                        </div>
                        <span className="text-green-600 font-medium">
                          ✓ 偵測到人臉 (信心度: {Math.round(imageInfo.face_confidence * 100)}%)
                        </span>
                      </>
                    ) : (
                      <>
                        <AlertCircle size={16} className="text-red-500" />
                        <span className="text-red-600 font-medium">未偵測到人臉</span>
                      </>
                    )}
                  </div>
                </motion.div>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default ImageUpload;