# 形象照生成器 (Korean-Style Portrait Generator)

🎭 **韓式拍貼機風格專業形象照生成器**

透過 Google Gemini 2.5 Flash Image API (Nano Banana) 將個人生活照轉換成專業韓式形象照，具備韓國拍貼機 (Purikura) 風格的用戶界面。

## ✨ 核心功能

### 🎨 AI 智能形象照生成
- **Korean Style**: 韓國拍貼機風格，柔和夢幻色調
- **Professional**: 商務專業風格，正式場合適用
- **Creative**: 創意藝術風格，展現個人特色
- **Casual**: 休閒生活風格，社交媒體友善

### 🖼️ 智能圖片處理
- 自動人臉檢測與分析
- 圖片品質驗證（解析度、模糊度、光線條件）
- 自動裁切與尺寸優化
- OpenCV 增強處理（去噪、對比度調整、銳化）

### 💎 韓式美學特色
- 韓國美顏標準的柔焦效果
- 漸層背景（粉紅到紫色、天空藍漸層）
- 韓式攝影光線處理
- Kawaii/可愛美學元素

## 🚀 快速開始

### 📋 環境需求

```
Python 3.8+
Node.js 16+
Google Gemini API Key
OpenCV (可選，用於進階圖片處理)
face_recognition (可選，用於精確人臉檢測)
```

### ⚙️ 後端設置 (FastAPI)

```bash
# 進入後端目錄
cd src/main/python

# 創建虛擬環境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安裝依賴 (新版 Google Gen AI SDK)
pip install fastapi uvicorn
pip install pillow opencv-python face-recognition
pip install google-genai  # 注意：使用新版 SDK，不是 google-generativeai

# 配置環境變數
echo "GEMINI_API_KEY=your_api_key_here" > .env
echo "GEMINI_MODEL=gemini-2.5-flash-image-preview" >> .env

# 啟動服務
python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

### 🎨 前端設置 (TypeScript/React)

```bash
# 進入前端目錄
cd src/main/typescript

# 安裝依賴
npm install

# 啟動開發服務器
npm run dev
```

### 🌐 訪問應用

- **前端**: http://localhost:3000 (韓式拍貼機風格界面)
- **後端 API**: http://localhost:8001 (FastAPI 文檔)
- **API 文檔**: http://localhost:8001/docs (Swagger UI)

## 🏗️ 專案架構

```
portrait-generator/
├── 📁 src/main/
│   ├── 🐍 python/                    # FastAPI 後端
│   │   ├── app/
│   │   │   ├── 🎯 api/               # API 端點
│   │   │   │   ├── images.py         # 圖片上傳/管理
│   │   │   │   └── generation.py     # 形象照生成
│   │   │   ├── ⚙️ core/              # 核心配置
│   │   │   │   ├── config.py         # 應用設定
│   │   │   │   └── logging.py        # 日誌配置
│   │   │   ├── 🤖 services/          # 服務層
│   │   │   │   ├── gemini_image_service.py  # Gemini API 整合
│   │   │   │   ├── generation_service.py    # 生成服務
│   │   │   │   └── image_processor.py       # 圖片處理
│   │   │   ├── 📊 models/            # 數據模型
│   │   │   │   └── schemas.py        # Pydantic 模型
│   │   │   └── main.py               # FastAPI 應用入口
│   │   ├── .env                      # 環境變數
│   │   └── requirements.txt          # Python 依賴
│   └── 🎨 typescript/                # React 前端
│       ├── components/               # UI 元件
│       ├── pages/                    # 頁面
│       ├── styles/                   # 韓式風格 CSS
│       └── package.json              # Node.js 依賴
├── 📤 output/                        # 生成的形象照
├── 📁 uploads/                       # 上傳的原始照片
├── 📚 docs/                          # 項目文檔
├── CLAUDE.md                         # 開發規範
└── README.md                         # 項目說明
```

## 🛠️ 技術棧

### 後端 (Python)
- **框架**: FastAPI (高性能 API 框架)
- **AI API**: Google Gemini 2.5 Flash Image (Nano Banana)
- **SDK**: google-genai 1.38.0+ (新版官方 SDK)
- **圖片處理**:
  - Pillow (基礎圖片操作)
  - OpenCV (進階圖片增強)
  - face_recognition (精確人臉檢測)
- **異步處理**: asyncio
- **數據驗證**: Pydantic

### 前端 (TypeScript)
- **框架**: React/Next.js
- **語言**: TypeScript (類型安全)
- **樣式**:
  - 韓國拍貼機 (Purikura) 風格設計
  - 漸層背景與柔和色調
  - 響應式設計 (手機優先)
- **功能**:
  - 拖拉上傳圖片
  - 即時預覽與下載
  - 多種風格選擇

## 🎭 風格展示

| 風格類型 | 特色描述 | 適用場景 |
|---------|---------|---------|
| **Korean** 🎀 | 韓國拍貼機風格，柔和夢幻，粉色漸層背景 | 社交媒體、個人頭像 |
| **Professional** 👔 | 商務專業風格，中性背景，正式感強 | 履歷、LinkedIn、商務場合 |
| **Creative** 🎨 | 創意藝術風格，獨特色彩，展現個性 | 作品集、藝術展示 |
| **Casual** 😊 | 休閒生活風格，自然光線，親和力強 | 個人品牌、部落格 |

## 🔧 API 端點

### 圖片管理
- `POST /images/upload` - 上傳並驗證圖片
- `GET /images/{image_id}` - 獲取圖片
- `GET /images/{image_id}/info` - 獲取圖片元數據
- `POST /images/{image_id}/validate` - 驗證圖片品質
- `DELETE /images/{image_id}` - 刪除圖片

### 形象照生成
- `POST /generation/generate` - 生成韓式形象照
- `GET /generation/status/{job_id}` - 查詢生成狀態
- `GET /images/results/{image_id}` - 下載生成結果

## 🚨 重要配置

### Gemini API 配置
```python
# 使用新版 SDK (google-genai)
from google import genai

client = genai.Client(api_key="your-api-key")
model_name = "gemini-2.5-flash-image-preview"  # Nano Banana 模型
```

### 圖片處理配置
```python
# 支援的圖片格式
ALLOWED_EXTENSIONS = ["jpg", "jpeg", "png", "webp"]

# 圖片尺寸限制
MAX_UPLOAD_SIZE = 10 * 1024 * 1024  # 10MB
MAX_IMAGE_SIZE = (2048, 2048)
MIN_IMAGE_SIZE = (512, 512)  # 可調整
```

## 🧪 測試與驗證

### 圖片品質檢測
- ✅ 人臉檢測 (支援多人照片處理)
- ✅ 解析度驗證
- ✅ 模糊度分析 (Laplacian 方差)
- ✅ 光線條件評估
- ✅ 適用性評分

### API 測試
```bash
# 測試圖片上傳
curl -X POST "http://localhost:8001/images/upload" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@test_photo.jpg"

# 測試形象照生成
curl -X POST "http://localhost:8001/generation/generate" \
     -H "Content-Type: application/json" \
     -d '{"image_id": "your-image-id", "style": "korean", "enhancement_level": 0.8}'
```

## 🔄 開發工作流程

1. **代碼規範**: 遵循 [CLAUDE.md](./CLAUDE.md) 開發指南
2. **提交規範**: Conventional Commits 格式
3. **測試**: 確保 API 和圖片生成功能正常
4. **部署**: 自動推送到 GitHub 進行版本管理

## 📈 效能優化

- 異步圖片處理，避免阻塞
- 智能圖片預處理，提升生成品質
- 快取機制，減少重複 API 調用
- 壓縮優化，平衡品質與檔案大小

## 🛡️ 安全性

- API 金鑰環境變數管理
- 圖片格式與大小驗證
- 防止惡意檔案上傳
- CORS 配置，安全的跨域存取

## 📱 用戶體驗

- 韓式美學的直觀界面
- 拖拉上傳，操作簡便
- 即時預覽，所見即所得
- 一鍵下載，分享便利

## 🚀 部署選項

### Docker 部署
```bash
# 構建並運行容器
docker build -t portrait-generator .
docker run -p 8001:8001 -p 3000:3000 portrait-generator
```

### 雲端部署
- **後端**: Railway, Heroku, Google Cloud Run
- **前端**: Vercel, Netlify
- **儲存**: Google Cloud Storage, AWS S3

## 🤝 貢獻指南

1. Fork 此儲存庫
2. 創建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 開啟 Pull Request

## 📞 支援與反饋

- 🐛 **問題回報**: 請使用 GitHub Issues
- 💡 **功能建議**: 歡迎提出改進意見
- 📧 **聯繫方式**: 透過 GitHub 討論區交流

## 📄 授權資訊

MIT License - 詳見 [LICENSE](LICENSE) 檔案

---

🎨 **讓每張生活照都能變成專業韓式形象照！** 🎭

*Powered by Google Gemini 2.5 Flash Image API (Nano Banana)*