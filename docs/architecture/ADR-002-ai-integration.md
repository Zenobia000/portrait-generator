# ADR-002: AI 整合策略與 Gemini API 使用

**狀態**: 已接受
**日期**: 2025-09-23
**決策者**: AI 團隊、產品經理、技術架構師

## 背景與問題

形象照生成是產品的核心功能，需要選擇合適的 AI 解決方案：
- 如何實現高品質的形象照生成
- 選擇哪個 AI 服務提供商
- 如何處理 AI API 的限制和成本
- 如何確保生成品質的一致性

## 決策驅動因素

1. **生成品質**: 必須達到專業攝影水準
2. **處理速度**: 使用者等待時間 < 30 秒
3. **成本控制**: 每張圖片成本需可控
4. **可靠性**: API 可用性 > 99.9%
5. **擴展性**: 支援未來功能擴展

## 考慮的選項

### 選項 1: 自建 AI 模型 (Stable Diffusion)
**優點**:
- 完全控制
- 無 API 呼叫成本
- 可客製化訓練

**缺點**:
- 需要大量 GPU 資源
- 訓練和維護成本高
- 開發週期長
- 品質不穩定

**成本估算**:
- GPU 伺服器: $3000/月
- 模型訓練: $10000 一次性
- 維護人力: 2 名 AI 工程師

### 選項 2: Google Gemini API
**優點**:
- 高品質生成
- 穩定可靠
- 持續更新
- 良好的文檔支援

**缺點**:
- 按使用量計費
- API 限制
- 無法完全客製化

**成本估算**:
- API 使用: $0.002/1K tokens
- 預估每張圖片: $0.05-0.10

### 選項 3: 混合方案 (Gemini + 後處理)
**優點**:
- 平衡品質和成本
- 可加入自定義優化
- 風險分散

**缺點**:
- 架構複雜度增加
- 需要額外開發

**成本估算**:
- Gemini API: $0.05/張
- 後處理運算: $0.02/張

## 決策

**選擇選項 3: 混合方案 (Gemini API + 自定義後處理)**

## 決策理由

1. **最佳成本效益**: 利用 Gemini 的強大能力，同時控制成本
2. **品質保證**: 後處理確保輸出品質一致性
3. **快速上市**: 不需要訓練自己的模型
4. **彈性架構**: 未來可以更換或增加其他 AI 服務

## 詳細架構設計

### AI 處理管線
```python
class AIProcessingPipeline:
    """
    AI 處理管線架構
    """
    def __init__(self):
        self.stages = [
            PreProcessor(),      # 階段 1: 預處理
            GeminiGenerator(),   # 階段 2: AI 生成
            PostProcessor(),     # 階段 3: 後處理
            QualityChecker()     # 階段 4: 品質檢查
        ]
```

### 階段 1: 預處理 (自建)
```yaml
功能:
  - 臉部偵測與對齊
  - 圖片標準化 (1024x1024)
  - 光線均衡
  - 背景初步處理
技術:
  - OpenCV
  - face_recognition
  - Pillow
```

### 階段 2: Gemini API 呼叫
```yaml
模型: gemini-1.5-pro-vision
功能:
  - 風格轉換
  - 專業化處理
  - 背景生成
提示詞策略:
  - 預設模板
  - 動態參數
  - 負面提示詞
```

### 階段 3: 後處理優化 (自建)
```yaml
功能:
  - 銳化增強
  - 色彩校正
  - 皮膚美化
  - 瑕疵修復
技術:
  - OpenCV
  - 自訓練的輕量模型
```

### 階段 4: 品質檢查
```yaml
檢查項目:
  - 臉部完整性
  - 圖片清晰度
  - 色彩平衡
  - 無明顯瑕疵
失敗處理:
  - 自動重試 (最多 3 次)
  - 降級到備用方案
```

## API 使用策略

### 配額管理
```python
class GeminiQuotaManager:
    """API 配額管理器"""

    daily_limit = 10000  # 每日限額
    rate_limit = 60      # 每分鐘請求數

    def check_quota(self) -> bool:
        """檢查配額"""
        return (
            self.get_daily_usage() < self.daily_limit and
            self.get_minute_rate() < self.rate_limit
        )

    def handle_quota_exceeded(self):
        """配額超出處理"""
        # 1. 切換到備用 API
        # 2. 排隊等待
        # 3. 通知用戶
```

### 成本優化策略

1. **智能快取**
```python
class SmartCache:
    """智能快取系統"""

    def get_cache_key(self, image_hash, style, params):
        """生成快取鍵"""
        return hashlib.sha256(
            f"{image_hash}:{style}:{params}".encode()
        ).hexdigest()

    def should_use_cache(self, similarity_score):
        """決定是否使用快取"""
        return similarity_score > 0.95
```

2. **批次處理**
```python
class BatchProcessor:
    """批次處理優化"""

    def process_batch(self, requests: List[Request]):
        """批次處理多個請求"""
        # 合併相似請求
        # 優化 API 呼叫
        # 平行處理
```

3. **動態品質調整**
```python
def adjust_quality_by_load():
    """根據負載動態調整品質"""
    if current_load > 80:
        return "fast"  # 快速模式
    elif current_load > 50:
        return "balanced"  # 平衡模式
    else:
        return "quality"  # 高品質模式
```

## 提示詞工程

### 基礎模板結構
```python
PROMPT_TEMPLATE = """
You are a professional portrait photographer AI assistant.

Task: Transform the provided photo into a {style} professional portrait.

Requirements:
1. Maintain facial features and identity
2. Apply {style_specific_requirements}
3. Ensure professional quality output
4. {additional_requirements}

Style Guidelines:
{style_guidelines}

Technical Specifications:
- Resolution: {resolution}
- Lighting: {lighting_style}
- Background: {background_type}

Important: Do NOT alter the person's core facial features or identity.
"""
```

### 風格特定提示詞
```python
STYLE_PROMPTS = {
    "professional": {
        "requirements": "Formal business attire, confident expression",
        "guidelines": "Corporate headshot standards",
        "lighting": "Soft studio lighting",
        "background": "Neutral gradient or office"
    },
    "korean": {
        "requirements": "K-beauty skin treatment, soft focus",
        "guidelines": "Korean ID photo aesthetics",
        "lighting": "Bright, even lighting",
        "background": "Light blue or pink gradient"
    }
}
```

## 監控與品質保證

### 關鍵指標
```yaml
效能指標:
  - P50 生成時間: < 15s
  - P95 生成時間: < 25s
  - P99 生成時間: < 30s

品質指標:
  - 用戶滿意度: > 4.5/5
  - 重新生成率: < 20%
  - AI 品質分數: > 0.85

成本指標:
  - 平均成本/張: < $0.08
  - API 失敗率: < 1%
  - 快取命中率: > 30%
```

### 監控儀表板
```python
class AIMonitoringDashboard:
    """AI 監控儀表板"""

    metrics = {
        "api_calls": Counter("gemini_api_calls_total"),
        "generation_time": Histogram("generation_duration_seconds"),
        "quality_score": Gauge("output_quality_score"),
        "cost_per_image": Summary("cost_per_image_dollars"),
        "cache_hit_rate": Gauge("cache_hit_rate_percent")
    }
```

## 失敗處理與備援

### 分級失敗處理
```python
class FailureHandler:
    """失敗處理機制"""

    def handle_failure(self, error_type):
        if error_type == "QUOTA_EXCEEDED":
            return self.use_fallback_api()
        elif error_type == "TIMEOUT":
            return self.retry_with_lower_quality()
        elif error_type == "QUALITY_CHECK_FAILED":
            return self.regenerate_with_adjusted_params()
        else:
            return self.manual_review_queue()
```

### 備用方案
1. **主要**: Google Gemini API
2. **備用 1**: OpenAI DALL-E API
3. **備用 2**: Stability AI API
4. **緊急**: 預生成的模板匹配

## 成本預測

### 月度成本模型
```
基礎成本:
- 預期月活躍用戶: 10,000
- 平均每用戶生成: 5 張/月
- 總生成量: 50,000 張/月

API 成本:
- Gemini API: 50,000 × $0.05 = $2,500
- 後處理運算: 50,000 × $0.02 = $1,000
- 總計: $3,500/月

優化後 (含快取):
- 有效 API 呼叫: 35,000 張 (30% 快取)
- API 成本: $1,750
- 後處理: $1,000
- 總計: $2,750/月 (節省 21%)
```

## 風險評估

| 風險 | 可能性 | 影響 | 緩解策略 |
|-----|--------|------|---------|
| Gemini API 服務中斷 | 低 | 高 | 多供應商備援 |
| API 價格上漲 | 中 | 中 | 長期合約談判 |
| 生成品質不穩定 | 低 | 高 | 品質檢查機制 |
| 超出配額限制 | 中 | 中 | 動態配額管理 |

## 實施時程

- **Week 1-2**: Gemini API 整合
- **Week 3-4**: 預處理模組開發
- **Week 5-6**: 後處理優化
- **Week 7-8**: 品質檢查系統
- **Week 9-10**: 監控系統建立
- **Week 11-12**: 效能優化與測試

## 成功標準

- [ ] 平均生成時間 < 20 秒
- [ ] 用戶滿意度 > 4.5/5
- [ ] API 成本控制在預算內
- [ ] 系統可用性 > 99.9%
- [ ] 支援每分鐘 100+ 並發請求

---

**決策記錄**:
- 提議: AI 架構師
- 審核: 技術總監
- 批准: 產品副總裁
- 生效日期: 2025-09-23