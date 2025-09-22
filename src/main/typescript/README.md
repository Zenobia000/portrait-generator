# AI 形象照生成器 - 前端

韓式拍貼機風格的 AI 形象照生成器前端應用程式。

## 技術棧

- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Animation**: Framer Motion
- **HTTP Client**: Axios
- **File Upload**: React Dropzone
- **Notifications**: React Hot Toast

## 功能特色

- 🎨 韓國拍貼機風格的精美 UI 介面
- 📸 拖拉式圖片上傳功能
- 🎭 多種風格選擇（專業、韓式、創意、休閒）
- ⚡ 即時生成進度追蹤
- 📱 完全響應式設計
- ✨ 流暢的動畫效果

## 開始使用

### 安裝依賴

```bash
npm install
```

### 環境設定

複製 `.env.local.example` 並設定後端 API URL：

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

### 開發模式

```bash
npm run dev
```

在瀏覽器中開啟 [http://localhost:3000](http://localhost:3000)

### 建置產品版本

```bash
npm run build
npm start
```

## 專案結構

```
src/
├── app/                    # Next.js App Router
│   ├── globals.css        # 全域樣式
│   ├── layout.tsx         # 根佈局
│   └── page.tsx          # 主頁面
├── components/            # React 元件
│   ├── ui/               # 基礎 UI 元件
│   ├── upload/           # 圖片上傳相關
│   ├── styles/           # 風格選擇器
│   └── generation/       # 生成進度追蹤
├── services/             # API 服務
├── types/               # TypeScript 類型定義
├── utils/               # 工具函式
└── hooks/               # 自定義 Hooks
```

## 主要元件

### ImageUpload
- 支援拖拉上傳
- 即時圖片預覽
- 檔案格式和大小驗證
- 人臉偵測結果顯示

### StyleSelector
- 4種預設風格選擇
- 動態風格預覽
- 響應式網格佈局
- Premium 風格標識

### GenerationProgress
- 即時進度追蹤
- 階段性狀態顯示
- 結果圖片預覽
- 下載和重新生成功能

## 風格系統

### 韓國拍貼機風格特色
- 柔和的粉色和紫色漸層
- 圓角設計和陰影效果
- 可愛的動畫和互動效果
- 韓文字體 (Noto Sans KR)

### 色彩配置
- Korean Pink: `#f472b6` ~ `#831843`
- Korean Purple: `#a855f7` ~ `#581c87`
- Korean Blue: `#3b82f6` ~ `#1e3a8a`

## API 整合

與後端 FastAPI 服務完全整合：

- 圖片上傳: `POST /images/upload`
- 風格列表: `GET /styles`
- 開始生成: `POST /generation/generate`
- 進度查詢: `GET /generation/status/{task_id}`

## 開發指南

### 新增元件
1. 在適當的資料夾建立元件檔案
2. 使用 TypeScript 和 Tailwind CSS
3. 加入 Framer Motion 動畫（如需要）
4. 匯出到上層 index 檔案

### 樣式規範
- 使用 Tailwind CSS 工具類別
- 遵循韓國拍貼機風格設計
- 保持響應式設計
- 優先使用預定義的 Korean 色彩

### 性能優化
- 使用 Next.js Image 元件
- 實作適當的載入狀態
- 錯誤邊界處理
- SEO 友善的 metadata

## 部署

### Vercel (推薦)
```bash
npm run build
vercel --prod
```

### Docker
```bash
docker build -t portrait-generator-frontend .
docker run -p 3000:3000 portrait-generator-frontend
```

## 貢獻

1. Fork 此專案
2. 建立功能分支
3. 提交變更
4. 發起 Pull Request

## 授權

MIT License