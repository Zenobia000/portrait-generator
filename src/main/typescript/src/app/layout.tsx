import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import './globals.css'
import { Toaster } from 'react-hot-toast'

const inter = Inter({ subsets: ['latin'] })

export const metadata: Metadata = {
  title: '✨ AI 形象照生成器 | 韓式拍貼機風格',
  description: '給任一張個人生活照，透過 AI 影像生成技術產出專業韓式拍貼機風格形象照',
  keywords: ['AI', '形象照', '韓式', '拍貼機', '照片生成', 'Portrait', 'Korean Style'],
  authors: [{ name: 'Portrait Generator Team' }],
  creator: 'Portrait Generator',
  publisher: 'Portrait Generator',
  formatDetection: {
    email: false,
    address: false,
    telephone: false,
  },
  metadataBase: new URL('http://localhost:3000'),
  openGraph: {
    title: '✨ AI 形象照生成器 | 韓式拍貼機風格',
    description: '給任一張個人生活照，透過 AI 影像生成技術產出專業韓式拍貼機風格形象照',
    url: 'http://localhost:3000',
    siteName: 'AI Portrait Generator',
    images: [
      {
        url: '/og-image.png',
        width: 1200,
        height: 630,
        alt: 'AI 形象照生成器',
      },
    ],
    locale: 'zh_TW',
    type: 'website',
  },
  twitter: {
    card: 'summary_large_image',
    title: '✨ AI 形象照生成器 | 韓式拍貼機風格',
    description: '給任一張個人生活照，透過 AI 影像生成技術產出專業韓式拍貼機風格形象照',
    images: ['/og-image.png'],
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      'max-video-preview': -1,
      'max-image-preview': 'large',
      'max-snippet': -1,
    },
  },
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="zh-TW">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link
          href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;700&display=swap"
          rel="stylesheet"
        />
      </head>
      <body className={`${inter.className} font-korean`}>
        <div className="min-h-screen relative">
          {/* 背景漸層動畫 */}
          <div className="fixed inset-0 -z-10">
            <div className="absolute inset-0 bg-gradient-to-br from-korean-pink-100 via-korean-purple-50 to-korean-blue-100 animate-gradient"></div>
            <div className="absolute inset-0 bg-[url('/patterns/dots.svg')] opacity-10"></div>
          </div>

          {/* 主要內容 */}
          <main className="relative z-10">
            {children}
          </main>

          {/* Toast 通知 */}
          <Toaster
            position="top-center"
            toastOptions={{
              duration: 4000,
              style: {
                background: 'rgba(255, 255, 255, 0.9)',
                backdropFilter: 'blur(10px)',
                color: '#374151',
                border: '1px solid rgba(244, 114, 182, 0.2)',
                borderRadius: '16px',
                fontSize: '14px',
                fontWeight: '500',
                padding: '12px 16px',
                boxShadow: '0 10px 40px rgba(0, 0, 0, 0.1)',
              },
              success: {
                iconTheme: {
                  primary: '#10b981',
                  secondary: '#ffffff',
                },
              },
              error: {
                iconTheme: {
                  primary: '#ef4444',
                  secondary: '#ffffff',
                },
              },
              loading: {
                iconTheme: {
                  primary: '#f472b6',
                  secondary: '#ffffff',
                },
              },
            }}
          />
        </div>
      </body>
    </html>
  )
}