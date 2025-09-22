# 🎨 形象照生成流程設計

## 📋 流程概覽

```mermaid
graph TD
    A[使用者上傳照片] --> B[圖片預處理]
    B --> C[臉部偵測與分析]
    C --> D[風格選擇]
    D --> E[Gemini API 生成]
    E --> F[後處理優化]
    F --> G[結果展示]
    G --> H{使用者滿意?}
    H -->|是| I[下載/分享]
    H -->|否| J[重新生成]
    J --> D
```

## 🔄 詳細流程步驟

### 1. 圖片上傳階段
```python
# src/main/python/api/upload.py
@app.post("/api/upload")
async def upload_image(file: UploadFile):
    """
    接收使用者上傳的原始照片
    - 檔案格式驗證 (JPG, PNG, WEBP)
    - 檔案大小限制 (最大 10MB)
    - 圖片尺寸檢查 (最小 512x512)
    """
    pass
```

### 2. 圖片預處理
```python
# src/main/python/core/preprocessing.py
class ImagePreprocessor:
    """
    圖片預處理器
    - 自動裁切到正方形
    - 調整至標準尺寸 (1024x1024)
    - 增強圖片品質
    - 臉部區域偵測
    """
    def process(self, image: PIL.Image) -> ProcessedImage:
        pass
```

### 3. 臉部分析
```python
# src/main/python/services/face_analysis.py
class FaceAnalyzer:
    """
    臉部特徵分析
    - 臉部定位
    - 特徵提取
    - 表情識別
    - 光線分析
    """
    def analyze(self, image: ProcessedImage) -> FaceFeatures:
        pass
```

### 4. 風格生成參數
```python
# src/main/python/models/style_params.py
@dataclass
class StyleParameters:
    """專業形象照風格參數"""
    style_type: Literal["business", "creative", "casual", "formal"]
    background: Literal["office", "studio", "outdoor", "gradient"]
    lighting: Literal["natural", "studio", "dramatic", "soft"]
    color_tone: Literal["warm", "cool", "neutral", "vintage"]
    enhancement_level: float  # 0.0 - 1.0
```

### 5. Gemini API 整合
```python
# src/main/python/services/gemini_service.py
class GeminiPortraitGenerator:
    """
    使用 Gemini API 生成專業形象照
    """
    async def generate(
        self,
        original_image: ProcessedImage,
        style_params: StyleParameters,
        prompt_template: str
    ) -> GeneratedImage:
        """
        呼叫 Gemini API 進行圖片生成
        """
        prompt = self._build_prompt(original_image, style_params)
        response = await self.gemini_client.generate_image(
            image=original_image,
            prompt=prompt,
            **style_params.to_dict()
        )
        return response
```

### 6. 提示詞模板
```python
# src/main/python/core/prompts.py
PORTRAIT_PROMPTS = {
    "business": """
    Transform this photo into a professional business portrait:
    - Clean, sharp appearance
    - Professional attire
    - Office or neutral background
    - Confident expression
    - High-quality lighting
    Keep the person's facial features intact.
    """,

    "creative": """
    Create an artistic professional portrait:
    - Creative but professional look
    - Interesting background or lighting
    - Maintain professionalism
    - Enhance natural features
    Keep the person's identity recognizable.
    """,

    "korean_style": """
    Generate a Korean photo booth style portrait:
    - Soft, glowing skin effect
    - Pastel color tones
    - Cute decorative elements
    - Heart or star effects
    - Dreamy atmosphere
    Maintain natural facial features.
    """
}
```

### 7. 後處理優化
```python
# src/main/python/core/postprocessing.py
class ImagePostProcessor:
    """
    生成圖片的後處理
    """
    def enhance(self, generated_image: GeneratedImage) -> FinalImage:
        """
        - 銳化處理
        - 色彩校正
        - 雜訊去除
        - 邊緣優化
        """
        pass
```

## 🎯 韓式拍貼機風格特色

### 視覺元素
- 柔焦美肌效果
- 粉嫩色調
- 裝飾性貼紙元素
- 愛心、星星等特效
- 漸層背景

### UI/UX 設計
```typescript
// src/main/typescript/components/KoreanPhotoBoothUI.tsx
interface PhotoBoothTheme {
  colors: {
    primary: '#FFB6C1',      // 淡粉紅
    secondary: '#E6E6FA',    // 薰衣草色
    accent: '#FFD700',       // 金色
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
  };
  effects: {
    blur: 'soft',
    glow: true,
    sparkles: true,
    frames: ['heart', 'star', 'flower', 'rainbow']
  };
  animations: {
    entrance: 'bounceIn',
    hover: 'pulse',
    capture: 'flash'
  };
}
```

## 📊 效能指標

### 目標規格
- 圖片上傳: < 2 秒
- 預處理: < 1 秒
- Gemini 生成: < 5 秒
- 後處理: < 1 秒
- 總處理時間: < 10 秒

### 優化策略
1. **快取機制**: 快取常用的風格參數
2. **批次處理**: 支援多張照片排隊處理
3. **漸進式渲染**: 先顯示低解析度預覽
4. **CDN 加速**: 使用 CDN 儲存生成結果

## 🔒 安全考量

### 隱私保護
- 上傳照片加密傳輸
- 處理後自動刪除原始檔案
- 不儲存使用者臉部資料
- GDPR 合規

### 內容審核
- 不當內容過濾
- 年齡限制檢查
- 版權保護機制

## 📈 擴展計畫

### Phase 1: MVP (當前)
- 基本形象照生成
- 4 種預設風格
- 單張處理

### Phase 2: 進階功能
- 批次處理
- 自訂風格
- 社群分享

### Phase 3: AI 增強
- 智能風格推薦
- 表情優化
- 背景替換
- 服裝更換

## 🧪 測試場景

### 單元測試
```python
# src/test/unit/test_preprocessing.py
def test_image_resize():
    """測試圖片尺寸調整"""
    pass

def test_face_detection():
    """測試臉部偵測"""
    pass
```

### 整合測試
```python
# src/test/integration/test_generation_flow.py
async def test_full_generation_flow():
    """測試完整生成流程"""
    pass
```

### E2E 測試
```typescript
// src/test/e2e/portrait-generation.spec.ts
describe('Portrait Generation Flow', () => {
  it('should generate professional portrait from uploaded photo', async () => {
    // 測試完整使用者流程
  });
});
```