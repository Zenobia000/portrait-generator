# 形象照生成器 (Professional Portrait Generator)

給任一張個人生活照，透過影像生成 Gemini API 產出專業形象照，配有韓國拍貼機風格的 UI 介面。

## 🎨 功能特色

- 📸 上傳個人生活照，自動生成專業形象照
- 🎭 韓國拍貼機風格 UI 設計
- 🤖 使用 Google Gemini API 進行智能圖片生成
- ⚡ FastAPI 後端提供高效能 API
- 🎨 TypeScript 前端確保類型安全
- 📱 響應式設計，支援手機和平板

## 🚀 快速開始

### 環境需求

- Python 3.8+
- Node.js 16+
- Google Gemini API Key

### 後端設置

```bash
cd src/main/python
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn api.main:app --reload --port 8000
```

### 前端設置

```bash
cd src/main/typescript
npm install
npm run dev
```

### 環境變數設置

創建 `.env` 文件：

```env
GEMINI_API_KEY=your_gemini_api_key
BACKEND_URL=http://localhost:8000
```

## 📁 專案結構

```
├── src/
│   ├── main/
│   │   ├── python/        # FastAPI 後端
│   │   │   ├── api/       # API 端點
│   │   │   ├── core/      # 核心邏輯
│   │   │   └── services/  # 圖片生成服務
│   │   └── typescript/    # 前端應用
│   │       ├── components/# UI 元件
│   │       ├── pages/     # 頁面
│   │       └── styles/    # 韓式風格樣式
│   └── test/              # 測試檔案
├── docs/                  # 文件
└── output/                # 生成的形象照
```

## 🛠️ 技術棧

- **後端**: Python, FastAPI, Pillow, Google Gemini API
- **前端**: TypeScript, React/Next.js, Tailwind CSS
- **部署**: Docker, GitHub Actions

## 📝 開發指南

詳見 [CLAUDE.md](./CLAUDE.md) 了解開發規範和最佳實踐。

## 📄 授權

MIT License