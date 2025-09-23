'use client';

import React from 'react';
import { motion } from 'framer-motion';
import {
  Camera,
  Instagram,
  Briefcase,
  CreditCard,
  Facebook,
  Palette
} from 'lucide-react';

interface ScenarioOption {
  id: string;
  name: string;
  description: string;
  icon: React.ReactNode;
  style: string;
  bgGradient: string;
  targetSize: string;
  usage: string[];
}

const scenarios: ScenarioOption[] = [
  {
    id: 'id-photo',
    name: 'ID Photo',
    description: 'Professional standards',
    icon: <CreditCard size={32} />,
    style: 'professional',
    bgGradient: 'from-korean-blue-500 to-korean-blue-600',
    targetSize: '1" / 2"',
    usage: ['Passport', 'ID Card', 'Resume']
  },
  {
    id: 'instagram',
    name: 'Instagram',
    description: 'Square perfection',
    icon: <Instagram size={32} />,
    style: 'professional',
    bgGradient: 'from-korean-pink-500 to-korean-purple-600',
    targetSize: '1080×1080',
    usage: ['Instagram', 'Social Media']
  },
  {
    id: 'linkedin',
    name: 'LinkedIn',
    description: 'Professional presence',
    icon: <Briefcase size={32} />,
    style: 'professional',
    bgGradient: 'from-korean-blue-600 to-korean-blue-700',
    targetSize: '400×400',
    usage: ['LinkedIn', 'Career']
  },
  {
    id: 'facebook',
    name: 'Facebook',
    description: 'Circle crop',
    icon: <Facebook size={32} />,
    style: 'casual',
    bgGradient: 'from-korean-blue-500 to-korean-blue-700',
    targetSize: '180×180',
    usage: ['Facebook', 'Profile']
  },
  {
    id: 'creative',
    name: 'Creative',
    description: 'Custom dimensions',
    icon: <Palette size={32} />,
    style: 'creative',
    bgGradient: 'from-korean-purple-500 to-korean-pink-500',
    targetSize: 'Tap to set',
    usage: ['Portfolio', 'Art', 'Custom']
  },
  {
    id: 'all-sizes',
    name: 'All Formats',
    description: 'Complete package',
    icon: <Camera size={32} />,
    style: 'professional',
    bgGradient: 'from-gradient-start to-gradient-end',
    targetSize: 'All sizes',
    usage: ['Batch', 'Everything']
  }
];

interface QuickScenariosProps {
  onScenarioSelect: (scenario: ScenarioOption) => void;
}

export default function QuickScenarios({ onScenarioSelect }: QuickScenariosProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6, delay: 0.3 }}
      className="mb-12"
    >
      {/* 標題 */}
      <div className="text-center mb-8">
        <h3 className="text-2xl font-bold text-korean-purple-700 mb-2">
          ⚡ Quick Start Scenarios
        </h3>
        <p className="text-korean-purple-600">
          Choose your purpose. We'll handle the perfect size and style.
        </p>
      </div>

      {/* 場景網格 */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4 max-w-6xl mx-auto">
        {scenarios.map((scenario, index) => (
          <motion.div
            key={scenario.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4, delay: 0.1 * index }}
            className="group"
          >
            <div
              onClick={() => onScenarioSelect(scenario)}
              className={`
                relative cursor-pointer rounded-2xl p-6 text-white transition-all duration-300
                bg-gradient-to-br ${scenario.bgGradient}
                hover:shadow-2xl hover:scale-105 hover:-translate-y-2
                group-hover:shadow-xl overflow-visible
              `}
            >
              {/* 背景光效 */}
              <div className="absolute inset-0 bg-gradient-to-br from-white/20 to-transparent rounded-2xl opacity-0 group-hover:opacity-100 transition-opacity duration-300" />

              {/* 圖標 */}
              <div className="relative z-10 flex flex-col items-center text-center space-y-2">
                <motion.div
                  className="mb-2"
                  whileHover={{ scale: 1.1, rotate: 5 }}
                  transition={{ type: "spring", stiffness: 300 }}
                >
                  {scenario.icon}
                </motion.div>

                {/* 名稱 */}
                <h4 className="font-bold text-sm mb-1">
                  {scenario.name}
                </h4>

                {/* 描述 */}
                <p className="text-xs opacity-90 mb-2">
                  {scenario.description}
                </p>

                {/* 尺寸標籤 */}
                <div className="text-xs bg-white/20 rounded-full px-2 py-1 backdrop-blur-sm">
                  {scenario.targetSize}
                </div>
              </div>

              {/* 懸浮效果 - 使用場景 */}
              <div className="absolute inset-x-0 -bottom-2 opacity-0 group-hover:opacity-100 transition-all duration-300 transform translate-y-2 group-hover:translate-y-0 z-[60]">
                <div className="bg-white rounded-lg shadow-xl p-3 mx-2 border border-korean-gray-200">
                  <div className="text-xs text-gray-600 space-y-1">
                    <div className="font-medium text-gray-800">Perfect for:</div>
                    {scenario.usage.map((use, idx) => (
                      <div key={idx} className="flex items-center gap-1">
                        <div className="w-1 h-1 bg-korean-pink-500 rounded-full" />
                        <span>{use}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              {/* PRO 標籤 (僅限創意風格) */}
              {scenario.id === 'creative' && (
                <div className="absolute -top-2 -right-2 z-[70]">
                  <div className="bg-gradient-to-r from-yellow-400 to-orange-500 text-white text-xs font-bold px-2 py-1 rounded-full shadow-lg">
                    PRO
                  </div>
                </div>
              )}
            </div>
          </motion.div>
        ))}
      </div>

      {/* Meta 風格的提示 */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.8 }}
        className="text-center mt-8"
      >
        <div className="inline-flex items-center gap-2 bg-white/10 backdrop-blur-sm rounded-full px-4 py-2 text-sm text-korean-purple-700">
          <div className="w-2 h-2 bg-korean-pink-500 rounded-full animate-pulse" />
          <span>Tap any scenario to begin, or upload manually for custom settings</span>
        </div>
      </motion.div>
    </motion.div>
  );
}