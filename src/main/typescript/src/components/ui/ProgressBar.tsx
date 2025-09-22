'use client';

import React from 'react';
import { motion } from 'framer-motion';

interface ProgressBarProps {
  progress: number; // 0-100
  stage?: string;
  showPercentage?: boolean;
  size?: 'sm' | 'md' | 'lg';
  animated?: boolean;
  className?: string;
}

const ProgressBar: React.FC<ProgressBarProps> = ({
  progress,
  stage,
  showPercentage = true,
  size = 'md',
  animated = true,
  className = '',
}) => {
  const sizeClasses = {
    sm: 'h-2',
    md: 'h-3',
    lg: 'h-4',
  };

  const textSizeClasses = {
    sm: 'text-xs',
    md: 'text-sm',
    lg: 'text-base',
  };

  // 限制進度在 0-100 之間
  const clampedProgress = Math.max(0, Math.min(100, progress));

  return (
    <div className={`w-full ${className}`}>
      {/* 進度資訊 */}
      <div className="flex justify-between items-center mb-2">
        {stage && (
          <span className={`text-korean-pink-600 font-medium ${textSizeClasses[size]}`}>
            {stage}
          </span>
        )}
        {showPercentage && (
          <span className={`text-korean-purple-600 font-bold ${textSizeClasses[size]}`}>
            {Math.round(clampedProgress)}%
          </span>
        )}
      </div>

      {/* 進度條背景 */}
      <div className={`w-full bg-gray-200 rounded-full overflow-hidden ${sizeClasses[size]}`}>
        {/* 進度條填充 */}
        <motion.div
          className={`${sizeClasses[size]} bg-gradient-to-r from-korean-pink-400 via-korean-purple-400 to-korean-blue-400 rounded-full relative overflow-hidden`}
          initial={{ width: 0 }}
          animate={{ width: `${clampedProgress}%` }}
          transition={{
            duration: animated ? 0.8 : 0,
            ease: 'easeOut',
          }}
        >
          {/* 閃光效果 */}
          {animated && clampedProgress > 0 && (
            <motion.div
              className="absolute inset-0 bg-gradient-to-r from-transparent via-white/30 to-transparent"
              animate={{
                x: ['-100%', '100%'],
              }}
              transition={{
                duration: 2,
                repeat: Infinity,
                ease: 'linear',
              }}
            />
          )}

          {/* 脈動效果 */}
          {animated && clampedProgress > 0 && (
            <motion.div
              className="absolute inset-0 bg-gradient-to-r from-korean-pink-500/20 to-korean-purple-500/20"
              animate={{
                opacity: [0.3, 0.7, 0.3],
              }}
              transition={{
                duration: 1.5,
                repeat: Infinity,
                ease: 'easeInOut',
              }}
            />
          )}
        </motion.div>
      </div>

      {/* 可愛的進度指示器 */}
      {animated && clampedProgress > 0 && clampedProgress < 100 && (
        <div className="relative mt-2">
          <motion.div
            className="absolute left-0 flex items-center gap-1"
            animate={{
              x: `${clampedProgress * 0.9}%`, // 稍微調整位置避免超出邊界
            }}
            transition={{
              duration: 0.8,
              ease: 'easeOut',
            }}
          >
            <motion.div
              className="w-3 h-3 bg-korean-pink-500 rounded-full"
              animate={{
                scale: [1, 1.3, 1],
                opacity: [0.7, 1, 0.7],
              }}
              transition={{
                duration: 1,
                repeat: Infinity,
                ease: 'easeInOut',
              }}
            />
            <motion.div
              className="text-xs text-korean-pink-600 font-medium whitespace-nowrap"
              animate={{
                y: [-2, 2, -2],
              }}
              transition={{
                duration: 2,
                repeat: Infinity,
                ease: 'easeInOut',
              }}
            >
              ✨
            </motion.div>
          </motion.div>
        </div>
      )}

      {/* 完成慶祝效果 */}
      {clampedProgress === 100 && animated && (
        <motion.div
          className="flex justify-center mt-3"
          initial={{ opacity: 0, scale: 0.5 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.5, ease: 'backOut' }}
        >
          <div className="flex gap-2 text-lg">
            {['🎉', '✨', '🎊', '💖', '🌟'].map((emoji, index) => (
              <motion.span
                key={index}
                animate={{
                  y: [-10, 0, -10],
                  rotate: [-10, 10, -10],
                }}
                transition={{
                  duration: 2,
                  repeat: Infinity,
                  delay: index * 0.2,
                  ease: 'easeInOut',
                }}
              >
                {emoji}
              </motion.span>
            ))}
          </div>
        </motion.div>
      )}
    </div>
  );
};

export default ProgressBar;