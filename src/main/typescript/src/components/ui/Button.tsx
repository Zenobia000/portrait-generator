'use client';

import React from 'react';
import { motion } from 'framer-motion';
import { LucideIcon } from 'lucide-react';

interface ButtonProps {
  children: React.ReactNode;
  onClick?: () => void;
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost';
  size?: 'sm' | 'md' | 'lg';
  disabled?: boolean;
  loading?: boolean;
  icon?: LucideIcon;
  className?: string;
  type?: 'button' | 'submit' | 'reset';
}

const Button: React.FC<ButtonProps> = ({
  children,
  onClick,
  variant = 'primary',
  size = 'md',
  disabled = false,
  loading = false,
  icon: Icon,
  className = '',
  type = 'button',
}) => {
  const baseClasses = 'inline-flex items-center justify-center font-medium rounded-full transition-all duration-300 focus:outline-none focus:ring-2 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transform hover:scale-105 active:scale-95';

  const variantClasses = {
    primary: 'bg-gradient-to-r from-korean-pink-500 to-korean-purple-500 text-white shadow-lg hover:shadow-xl focus:ring-korean-pink-500 hover:from-korean-pink-600 hover:to-korean-purple-600',
    secondary: 'bg-gradient-to-r from-korean-blue-500 to-korean-purple-500 text-white shadow-lg hover:shadow-xl focus:ring-korean-blue-500 hover:from-korean-blue-600 hover:to-korean-purple-600',
    outline: 'border-2 border-korean-pink-500 text-korean-pink-600 bg-white/80 backdrop-blur-sm hover:bg-korean-pink-50 focus:ring-korean-pink-500',
    ghost: 'text-korean-pink-600 hover:bg-korean-pink-50 focus:ring-korean-pink-500',
  };

  const sizeClasses = {
    sm: 'px-4 py-2 text-sm gap-2',
    md: 'px-6 py-3 text-base gap-2',
    lg: 'px-8 py-4 text-lg gap-3',
  };

  const loadingClasses = loading ? 'cursor-wait' : '';

  const combinedClasses = `${baseClasses} ${variantClasses[variant]} ${sizeClasses[size]} ${loadingClasses} ${className}`;

  return (
    <motion.button
      type={type}
      className={combinedClasses}
      onClick={onClick}
      disabled={disabled || loading}
      whileHover={{ scale: disabled || loading ? 1 : 1.05 }}
      whileTap={{ scale: disabled || loading ? 1 : 0.95 }}
      transition={{ type: 'spring', stiffness: 400, damping: 17 }}
    >
      {loading ? (
        <>
          <div className="korean-loading w-4 h-4" />
          <span>處理中...</span>
        </>
      ) : (
        <>
          {Icon && <Icon size={size === 'sm' ? 16 : size === 'md' ? 20 : 24} />}
          {children}
        </>
      )}
    </motion.button>
  );
};

export default Button;