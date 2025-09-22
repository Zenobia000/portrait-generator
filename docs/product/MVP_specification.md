# MVP 功能規格書
## AI 形象照生成器 - 最小可行產品

**文件版本**: v1.0.0
**發布目標**: 2025-12-23 (3個月)
**產品經理**: Sunny Chen
**目標用戶**: 5,000 早期使用者

---

## 1. MVP 範圍定義

### 1.1 核心價值主張
**一句話描述**: 30 秒內將自拍照轉換成專業形象照

### 1.2 MVP 必要功能 (Must Have)
✅ 包含在 MVP 中的功能：
- 單張照片上傳
- 4 種預設風格
- 即時生成 (<30秒)
- 高品質輸出
- 直接下載

### 1.3 非 MVP 功能 (Nice to Have)
❌ 不包含在 MVP 中，但未來會加入：
- 使用者帳號系統
- 批次處理
- 自定義風格
- 社群分享
- 付費功能

---

## 2. 詳細功能規格

### 2.1 首頁體驗

#### 2.1.1 頁面元素
```yaml
標題區:
  主標題: "AI 形象照生成器"
  副標題: "30 秒打造專業形象"
  行動呼籲按鈕: "立即開始" (粉色漸層)

價值展示:
  - Before/After 滑動比較
  - 4 種風格預覽圖
  - "完全免費試用" 標籤

操作區:
  - 大型拖放上傳區域
  - 韓式拍貼機視覺設計
  - 動態引導提示

信任標誌:
  - "已生成 10,000+ 張形象照"
  - "平均滿意度 4.8/5"
  - "資料 100% 安全"
```

#### 2.1.2 互動設計
```typescript
interface HomePage {
  // 首次訪問動畫
  onFirstVisit(): Animation {
    showWelcomeAnimation();
    highlightUploadArea();
    return bounceEffect;
  }

  // 拖放互動
  onDragOver(): void {
    uploadArea.addClass('active');
    showUploadHint("放開以上傳");
  }

  // 檔案驗證
  onFileSelect(file: File): ValidationResult {
    if (!isValidImage(file)) {
      return {
        success: false,
        message: "請上傳 JPG/PNG 圖片"
      };
    }
    return { success: true };
  }
}
```

### 2.2 圖片上傳模組

#### 2.2.1 功能規格
| 項目 | 規格 |
|-----|------|
| 檔案格式 | JPG, PNG, WEBP |
| 大小限制 | 10MB |
| 最小解析度 | 512×512 |
| 最大解析度 | 4096×4096 |
| 上傳方式 | 拖放、點擊選擇、貼上 |

#### 2.2.2 上傳流程
```mermaid
graph TD
    A[選擇圖片] --> B{格式檢查}
    B -->|通過| C{大小檢查}
    B -->|失敗| D[顯示格式錯誤]
    C -->|通過| E{解析度檢查}
    C -->|失敗| F[顯示大小錯誤]
    E -->|通過| G[上傳並預覽]
    E -->|失敗| H[顯示解析度錯誤]
    G --> I[臉部偵測]
    I -->|成功| J[進入風格選擇]
    I -->|失敗| K[提示重新上傳]
```

#### 2.2.3 錯誤處理
```javascript
const ERROR_MESSAGES = {
  FILE_TOO_LARGE: "檔案超過 10MB，請選擇較小的圖片",
  INVALID_FORMAT: "不支援此格式，請上傳 JPG 或 PNG",
  RESOLUTION_TOO_LOW: "圖片解析度過低，需至少 512×512",
  NO_FACE_DETECTED: "未偵測到臉部，請上傳清晰的個人照",
  MULTIPLE_FACES: "偵測到多張臉，請上傳單人照片"
};
```

### 2.3 風格選擇介面

#### 2.3.1 四種預設風格

##### 風格 1: 商務專業
```yaml
ID: professional
名稱: 商務專業
描述: 適合 LinkedIn、履歷、公司官網
特色:
  - 正裝感
  - 自信表情
  - 中性背景
  - 專業打光
預覽: /assets/styles/professional_preview.jpg
```

##### 風格 2: 韓式證件
```yaml
ID: korean
名稱: 韓式證件
描述: 清新自然的韓國證件照風格
特色:
  - 美肌效果
  - 粉嫩色調
  - 柔和光線
  - 漸層背景
預覽: /assets/styles/korean_preview.jpg
```

##### 風格 3: 創意活潑
```yaml
ID: creative
名稱: 創意活潑
描述: 展現個性的創意形象
特色:
  - 色彩豐富
  - 藝術感
  - 個性表達
  - 創意背景
預覽: /assets/styles/creative_preview.jpg
```

##### 風格 4: 休閒日常
```yaml
ID: casual
名稱: 休閒日常
描述: 輕鬆自然的日常形象
特色:
  - 自然感
  - 親和力
  - 生活化
  - 溫暖色調
預覽: /assets/styles/casual_preview.jpg
```

#### 2.3.2 選擇介面設計
```html
<div class="style-selector">
  <h2>選擇您的風格 ✨</h2>
  <div class="style-grid">
    <div class="style-card" v-for="style in styles">
      <img :src="style.preview" />
      <h3>{{ style.name }}</h3>
      <p>{{ style.description }}</p>
      <button @click="selectStyle(style)">
        選擇此風格
      </button>
    </div>
  </div>
</div>
```

### 2.4 生成流程

#### 2.4.1 生成階段
```python
class GenerationStages:
    STAGES = [
        {
            "id": "preprocessing",
            "name": "預處理中",
            "duration": 3,  # 秒
            "progress": 20
        },
        {
            "id": "face_analysis",
            "name": "分析臉部特徵",
            "duration": 2,
            "progress": 40
        },
        {
            "id": "ai_generation",
            "name": "AI 生成中",
            "duration": 15,
            "progress": 70
        },
        {
            "id": "post_processing",
            "name": "優化處理",
            "duration": 5,
            "progress": 90
        },
        {
            "id": "finalization",
            "name": "完成！",
            "duration": 1,
            "progress": 100
        }
    ]
```

#### 2.4.2 進度展示
```typescript
interface ProgressDisplay {
  // 視覺元素
  elements: {
    progressBar: ProgressBar;      // 進度條
    stageIndicator: StageList;     // 階段指示
    timeRemaining: CountDown;      // 剩餘時間
    loadingAnimation: Animation;   // 載入動畫
  };

  // 更新方法
  updateProgress(stage: Stage): void {
    this.progressBar.setProgress(stage.progress);
    this.stageIndicator.setCurrent(stage.id);
    this.timeRemaining.update(stage.remaining);
  }

  // 完成處理
  onComplete(): void {
    this.showSuccessAnimation();
    this.displayResult();
  }
}
```

### 2.5 結果展示

#### 2.5.1 展示介面
```yaml
佈局:
  - 左側: 原始照片 (40%)
  - 中間: 比較滑塊 (20%)
  - 右側: 生成結果 (40%)

功能按鈕:
  - 下載 (主要按鈕)
  - 重新生成
  - 選擇其他風格

互動元素:
  - 滑動比較
  - 放大檢視
  - 全螢幕預覽
```

#### 2.5.2 下載選項
```typescript
interface DownloadOptions {
  formats: [
    {
      type: "original",
      resolution: "2048x2048",
      format: "JPG",
      quality: 95
    },
    {
      type: "web",
      resolution: "1024x1024",
      format: "JPG",
      quality: 85
    },
    {
      type: "social",
      resolution: "800x800",
      format: "JPG",
      quality: 80
    }
  ];

  filename: "portrait_${style}_${timestamp}.jpg";
}
```

---

## 3. 技術實作規格

### 3.1 前端架構
```typescript
// src/main/typescript/App.tsx
const App = () => {
  const [stage, setStage] = useState<AppStage>('upload');
  const [image, setImage] = useState<File | null>(null);
  const [style, setStyle] = useState<StyleType | null>(null);
  const [result, setResult] = useState<GeneratedImage | null>(null);

  return (
    <div className="app korean-style">
      {stage === 'upload' && <UploadComponent />}
      {stage === 'style' && <StyleSelector />}
      {stage === 'generating' && <GenerationProgress />}
      {stage === 'result' && <ResultDisplay />}
    </div>
  );
};
```

### 3.2 API 端點設計
```python
# src/main/python/api/routes.py

@app.post("/api/v1/upload")
async def upload_image(file: UploadFile) -> Dict:
    """圖片上傳端點"""
    return {
        "image_id": "uuid",
        "status": "ready",
        "face_detected": True
    }

@app.post("/api/v1/generate")
async def generate_portrait(
    image_id: str,
    style: str
) -> Dict:
    """開始生成"""
    return {
        "task_id": "uuid",
        "estimated_time": 25
    }

@app.get("/api/v1/status/{task_id}")
async def get_status(task_id: str) -> Dict:
    """查詢生成狀態"""
    return {
        "status": "processing",
        "progress": 60,
        "stage": "ai_generation"
    }

@app.get("/api/v1/result/{task_id}")
async def get_result(task_id: str) -> Dict:
    """獲取結果"""
    return {
        "status": "completed",
        "image_url": "/images/result.jpg",
        "download_url": "/download/uuid"
    }
```

### 3.3 資料模型
```python
# src/main/python/models/schemas.py
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Literal

class ImageUpload(BaseModel):
    """上傳圖片模型"""
    id: str
    filename: str
    size: int
    format: str
    resolution: tuple[int, int]
    upload_time: datetime
    face_detected: bool

class GenerationTask(BaseModel):
    """生成任務模型"""
    id: str
    image_id: str
    style: Literal["professional", "korean", "creative", "casual"]
    status: Literal["pending", "processing", "completed", "failed"]
    progress: int
    created_at: datetime
    completed_at: Optional[datetime]
    result_url: Optional[str]
    error_message: Optional[str]

class StyleConfig(BaseModel):
    """風格配置模型"""
    id: str
    name: str
    prompt_template: str
    processing_params: dict
    example_images: list[str]
```

---

## 4. 使用者體驗設計

### 4.1 韓式拍貼機 UI 主題
```scss
// src/main/typescript/styles/theme.scss

// 色彩系統
$colors: (
  primary: #FFB6C1,      // 淺粉紅
  secondary: #E6E6FA,    // 薰衣草
  accent: #FFD700,       // 金色
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%),

  // 功能色
  success: #98FB98,      // 薄荷綠
  warning: #FFDAB9,      // 桃色
  error: #FFB6C1,        // 粉紅
  info: #87CEEB          // 天藍
);

// 動畫效果
@keyframes sparkle {
  0%, 100% { opacity: 0; transform: scale(0) rotate(0deg); }
  50% { opacity: 1; transform: scale(1) rotate(180deg); }
}

.sparkle-effect {
  &::before, &::after {
    content: "✨";
    position: absolute;
    animation: sparkle 2s infinite;
  }
}

// 按鈕樣式
.btn-korean {
  background: linear-gradient(45deg, #FFB6C1, #E6E6FA);
  border: 2px solid white;
  border-radius: 25px;
  box-shadow: 0 4px 15px rgba(255, 182, 193, 0.3);
  font-weight: bold;
  transition: all 0.3s;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(255, 182, 193, 0.4);
  }
}
```

### 4.2 響應式設計
```css
/* 手機優先設計 */
.container {
  padding: 16px;
  max-width: 100%;
}

/* 平板 */
@media (min-width: 768px) {
  .container {
    padding: 24px;
    max-width: 768px;
  }

  .style-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

/* 桌面 */
@media (min-width: 1024px) {
  .container {
    padding: 32px;
    max-width: 1200px;
  }

  .style-grid {
    grid-template-columns: repeat(4, 1fr);
  }
}
```

### 4.3 載入狀態設計
```typescript
const LoadingStates = {
  upload: {
    icon: "📤",
    text: "上傳中...",
    animation: "pulse"
  },
  processing: {
    icon: "🎨",
    text: "AI 魔法施展中...",
    animation: "spin"
  },
  almostDone: {
    icon: "✨",
    text: "即將完成...",
    animation: "bounce"
  }
};
```

---

## 5. 效能指標

### 5.1 前端效能
| 指標 | 目標值 | 測量方法 |
|-----|--------|---------|
| FCP | < 1.5s | Lighthouse |
| TTI | < 3.5s | Lighthouse |
| CLS | < 0.1 | Lighthouse |
| Bundle Size | < 500KB | Webpack |

### 5.2 API 效能
| 端點 | 目標回應時間 | 併發支援 |
|-----|------------|---------|
| /upload | < 500ms | 100 req/s |
| /generate | < 1s | 50 req/s |
| /status | < 100ms | 500 req/s |
| /result | < 200ms | 200 req/s |

### 5.3 生成效能
| 階段 | 目標時間 | 最大時間 |
|-----|---------|---------|
| 預處理 | 3s | 5s |
| AI 生成 | 15s | 20s |
| 後處理 | 5s | 8s |
| 總計 | 23s | 33s |

---

## 6. MVP 測試計畫

### 6.1 內部測試 (Week 11)
- 團隊內部 20 人測試
- 收集初步反饋
- 修復關鍵 Bug

### 6.2 封閉測試 (Week 12)
- 邀請 100 位測試用戶
- A/B 測試不同風格
- 效能壓力測試

### 6.3 軟啟動 (Week 13)
- 開放 500 個名額
- 監控系統穩定性
- 收集用戶反饋

---

## 7. 成功標準

### 7.1 技術指標
- [ ] 生成成功率 > 95%
- [ ] 平均生成時間 < 25 秒
- [ ] 系統可用性 > 99%
- [ ] 並發支援 > 100 用戶

### 7.2 用戶指標
- [ ] 完成率 > 70% (上傳到下載)
- [ ] 滿意度 > 4.0/5
- [ ] 回訪率 > 30%
- [ ] 推薦意願 > 60%

### 7.3 商業指標
- [ ] 獲得 5,000 註冊用戶
- [ ] 生成 25,000 張形象照
- [ ] 社群分享 1,000 次
- [ ] 媒體報導 3 篇

---

## 8. 發布計畫

### 8.1 發布時程
```
2025-12-16: 內部測試版
2025-12-20: 封閉測試版
2025-12-23: MVP 公開發布
```

### 8.2 發布檢查清單
- [ ] 所有 P0 功能完成
- [ ] 通過所有測試案例
- [ ] 效能指標達標
- [ ] 監控系統就位
- [ ] 客服準備完成
- [ ] 行銷素材準備

### 8.3 發布後監控
- 即時錯誤追蹤 (Sentry)
- 用戶行為分析 (Google Analytics)
- 系統效能監控 (Prometheus)
- 用戶反饋收集 (Hotjar)

---

**文件審核**:
- 產品經理: Sunny Chen
- 技術主管: _________
- 設計主管: _________
- 批准日期: _________