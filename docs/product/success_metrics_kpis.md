# 成功指標與 KPIs 監控手冊
## AI 形象照生成器

**文件版本**: v1.0.0
**更新日期**: 2025-09-23
**負責人**: 產品經理 Sunny Chen
**監控頻率**: 即時/日/週/月

---

## 1. 指標架構總覽

### 1.1 北極星指標 (North Star Metric)
**月度生成形象照數量 (Monthly Generated Portraits)**

```
目標設定:
- MVP (3個月): 25,000 張/月
- 成長期 (6個月): 100,000 張/月
- 成熟期 (12個月): 500,000 張/月

計算公式:
月度生成數 = Σ(成功生成的形象照)

為什麼重要:
- 直接反映產品核心價值
- 與營收高度相關
- 易於理解和追蹤
```

### 1.2 指標層級結構

```mermaid
graph TD
    A[北極星指標<br/>月度生成數] --> B[領先指標]
    A --> C[滯後指標]

    B --> B1[DAU/MAU]
    B --> B2[上傳成功率]
    B --> B3[風格選擇率]

    C --> C1[留存率]
    C --> C2[NPS]
    C --> C3[營收]
```

---

## 2. 產品指標 (Product Metrics)

### 2.1 用戶活躍度指標

#### 日活躍用戶 (DAU)
```python
# 定義
DAU = 當日有任何互動行為的獨立用戶數

# 目標值
MVP: 500 DAU
6個月: 3,000 DAU
12個月: 10,000 DAU

# 健康標準
DAU/MAU > 20% (良好)
DAU/MAU > 30% (優秀)

# 監控頻率
即時更新，每日報告
```

#### 月活躍用戶 (MAU)
```python
# 定義
MAU = 30天內有任何互動行為的獨立用戶數

# 目標值
MVP: 5,000 MAU
6個月: 20,000 MAU
12個月: 100,000 MAU

# 成長率目標
MoM Growth > 30% (早期)
MoM Growth > 15% (成熟期)
```

### 2.2 用戶參與度指標

#### 漏斗轉換率
```yaml
轉換漏斗:
  訪問首頁: 100%
  開始上傳: 60% (目標 > 50%)
  完成上傳: 50% (目標 > 40%)
  選擇風格: 45% (目標 > 35%)
  生成完成: 40% (目標 > 30%)
  下載圖片: 35% (目標 > 25%)

優化重點:
  - 上傳體驗優化 (如果 < 50%)
  - 風格吸引力 (如果 < 35%)
  - 生成速度 (如果 < 30%)
```

#### 平均使用頻率
```python
# 每用戶每月生成數
avg_generation_per_user = total_generations / unique_users

# 目標
MVP: 2 張/用戶/月
6個月: 4 張/用戶/月
12個月: 8 張/用戶/月

# 分層分析
輕度用戶 (1-2張/月): 60%
中度用戶 (3-5張/月): 30%
重度用戶 (>5張/月): 10%
```

### 2.3 留存率指標

#### 用戶留存率
```python
# 計算公式
retention_rate_d1 = (D1回訪用戶 / D0新用戶) * 100%
retention_rate_d7 = (D7回訪用戶 / D0新用戶) * 100%
retention_rate_d30 = (D30回訪用戶 / D0新用戶) * 100%

# 目標值
D1: > 40%
D7: > 25%
D30: > 15%

# 良好基準
D1: > 50%
D7: > 35%
D30: > 25%
```

#### 用戶流失率
```yaml
月度流失率:
  計算: (本月流失用戶 / 月初活躍用戶) * 100%
  目標: < 10%
  警戒線: > 15%

流失原因分析:
  - 生成品質不滿: 40%
  - 操作太複雜: 25%
  - 價格因素: 20%
  - 其他: 15%
```

---

## 3. 技術指標 (Technical Metrics)

### 3.1 效能指標

#### 系統回應時間
```yaml
API 端點效能:
  /upload:
    P50: < 200ms
    P95: < 500ms
    P99: < 1000ms

  /generate:
    P50: < 15s
    P95: < 25s
    P99: < 30s

  /status:
    P50: < 50ms
    P95: < 100ms
    P99: < 200ms

監控工具: Prometheus + Grafana
警報閾值: P95 超過目標值 10%
```

#### 系統可用性
```python
# 計算公式
availability = (總時間 - 停機時間) / 總時間 * 100%

# SLA 目標
MVP: 99% (月停機 < 7.2 小時)
生產: 99.9% (月停機 < 43 分鐘)
企業: 99.99% (月停機 < 4.3 分鐘)

# 事故分級
P0: 完全無法使用 (< 30分鐘回應)
P1: 核心功能受損 (< 1小時回應)
P2: 部分功能異常 (< 4小時回應)
P3: 小問題 (< 24小時回應)
```

### 3.2 資源使用指標

#### 伺服器資源
```yaml
CPU 使用率:
  正常: < 60%
  警告: 60-80%
  危險: > 80%

記憶體使用:
  正常: < 70%
  警告: 70-85%
  危險: > 85%

儲存空間:
  圖片儲存: 自動清理 > 48小時
  快取使用: < 50GB
  日誌保留: 30 天

網路流量:
  入站: 平均 100 Mbps
  出站: 平均 500 Mbps
  CDN 分流: > 80%
```

#### API 使用量
```python
# Gemini API 監控
daily_api_calls = {
    "limit": 10000,
    "used": 0,
    "remaining": 10000,
    "reset_time": "00:00 UTC"
}

# 成本控制
cost_per_generation = $0.05
daily_budget = $500
monthly_budget = $15000

# 告警設定
if daily_usage > daily_budget * 0.8:
    send_alert("接近每日預算上限")
```

---

## 4. 商業指標 (Business Metrics)

### 4.1 營收指標

#### 月度經常性收入 (MRR)
```python
# 計算公式
MRR = Σ(付費用戶數 × 月費)

# 分層計算
MRR_breakdown = {
    "基礎版": users_basic * 6.99,
    "專業版": users_pro * 19.99,
    "企業版": users_enterprise * custom_price
}

# 目標
Month 6: $5,000 MRR
Month 9: $25,000 MRR
Month 12: $75,000 MRR

# 成長率
MoM MRR Growth > 20%
```

#### 用戶生命週期價值 (LTV)
```python
# 計算公式
LTV = ARPU × 平均客戶生命週期(月)

# 實例
ARPU = $10
平均生命週期 = 12 個月
LTV = $120

# LTV/CAC 比率
健康: LTV/CAC > 3
優秀: LTV/CAC > 5
```

### 4.2 獲客指標

#### 客戶獲取成本 (CAC)
```yaml
CAC 計算:
  總行銷支出: $10,000
  新增付費客戶: 500
  CAC: $20

渠道 CAC:
  Google Ads: $25
  Facebook: $18
  自然流量: $5
  推薦計畫: $10

目標 CAC: < $15
```

#### 付費轉換率
```python
# 免費到付費轉換
free_to_paid_conversion = (付費用戶 / 總註冊用戶) * 100%

# 目標
Month 3: 2%
Month 6: 5%
Month 12: 10%

# 轉換漏斗
註冊 → 試用: 100%
試用 → 活躍: 40%
活躍 → 付費: 25%
總轉換率: 10%
```

---

## 5. 用戶體驗指標

### 5.1 滿意度指標

#### 淨推薦值 (NPS)
```yaml
問題: "您有多大可能向朋友推薦我們的服務？"
分數範圍: 0-10

分類:
  推薦者 (9-10): 目標 > 40%
  中立者 (7-8): 目標 < 40%
  批評者 (0-6): 目標 < 20%

NPS 計算:
  NPS = %推薦者 - %批評者

目標 NPS:
  MVP: > 30
  6個月: > 50
  12個月: > 60
```

#### 客戶滿意度 (CSAT)
```python
# 5 分制評價
csat_score = Σ(評分) / 評分總數

# 目標
整體滿意度: > 4.3/5
功能滿意度:
  - 生成品質: > 4.5/5
  - 操作簡單: > 4.4/5
  - 生成速度: > 4.2/5
  - 風格多樣: > 4.3/5
```

### 5.2 使用體驗指標

#### 錯誤率
```yaml
用戶端錯誤:
  上傳失敗率: < 2%
  生成失敗率: < 1%
  下載失敗率: < 0.5%

系統端錯誤:
  API 錯誤率: < 0.1%
  超時率: < 1%
  崩潰率: < 0.01%

錯誤恢復時間:
  平均修復時間: < 4 小時
  用戶通知: < 30 分鐘
```

#### 載入時間
```javascript
// 關鍵頁面載入時間
const loadingMetrics = {
  firstContentfulPaint: '< 1.5s',
  timeToInteractive: '< 3.5s',
  largestContentfulPaint: '< 2.5s',
  cumulativeLayoutShift: '< 0.1'
};

// 監控工具
- Google Lighthouse
- Web Vitals
- Real User Monitoring (RUM)
```

---

## 6. 成長指標

### 6.1 病毒式成長

#### 病毒係數 (K-Factor)
```python
# 計算公式
k_factor = 平均邀請數 × 邀請轉換率

# 實例
平均每用戶邀請: 3 人
邀請轉換率: 25%
K = 3 × 0.25 = 0.75

# 目標
MVP: K > 0.3
成長期: K > 0.5
病毒式: K > 1.0
```

#### 分享率
```yaml
分享管道:
  Facebook: 35%
  Instagram: 30%
  LinkedIn: 20%
  WhatsApp: 10%
  其他: 5%

分享轉換:
  查看分享: 100%
  點擊連結: 30%
  註冊: 10%
  生成: 5%
```

### 6.2 內容指標

#### 生成內容品質
```python
# 品質評分系統
quality_metrics = {
    "臉部清晰度": 0.92,  # 0-1
    "背景合適度": 0.88,
    "整體協調性": 0.90,
    "用戶評分": 4.5      # 1-5
}

# AI 品質檢查
def quality_check(image):
    if face_clarity < 0.8:
        return "需要重新生成"
    if overall_score < 0.85:
        return "建議優化"
    return "品質合格"
```

---

## 7. 監控儀表板設計

### 7.1 即時監控儀表板

```yaml
即時指標 (每 5 秒更新):
  - 當前在線用戶
  - 正在生成數量
  - API 回應時間
  - 錯誤率
  - 系統負載

即時告警:
  - 系統異常
  - API 配額警告
  - 效能降級
  - 安全威脅
```

### 7.2 日常營運儀表板

```python
# 每日關鍵指標
daily_dashboard = {
    "用戶指標": {
        "DAU": 3256,
        "新註冊": 423,
        "活躍率": "32%"
    },
    "產品指標": {
        "生成數": 8734,
        "成功率": "96.5%",
        "平均時間": "22s"
    },
    "營收指標": {
        "日收入": "$342",
        "新訂閱": 12,
        "流失": 3
    }
}
```

### 7.3 管理層儀表板

```yaml
週報指標:
  - 週增長率
  - 留存趨勢
  - NPS 分數
  - 營收達成率

月報指標:
  - MRR 成長
  - CAC/LTV
  - 市占率
  - 競爭分析

季度 OKR:
  - 目標達成度
  - 關鍵成果進度
  - 風險評估
  - 下季規劃
```

---

## 8. 數據收集與分析

### 8.1 數據收集架構

```python
# 事件追蹤架構
class EventTracker:
    def track_event(self, event_name, properties):
        """
        追蹤用戶事件

        事件範例:
        - page_view
        - button_click
        - image_uploaded
        - style_selected
        - generation_completed
        - image_downloaded
        """
        send_to_analytics(event_name, properties)

# 實作範例
tracker.track_event('generation_completed', {
    'user_id': '12345',
    'style': 'professional',
    'duration': 23.5,
    'quality_score': 0.92
})
```

### 8.2 分析工具堆疊

```yaml
產品分析:
  - Google Analytics 4
  - Mixpanel
  - Amplitude

技術監控:
  - Prometheus
  - Grafana
  - Sentry

商業智能:
  - Tableau
  - Looker
  - Custom Dashboard

A/B 測試:
  - Optimizely
  - Google Optimize
```

---

## 9. 行動計畫與優化

### 9.1 指標審查節奏

```yaml
每日站會 (10 分鐘):
  - 昨日 DAU
  - 系統狀態
  - 緊急問題

週會 (1 小時):
  - 週指標回顧
  - A/B 測試結果
  - 優化建議

月度業務審查 (2 小時):
  - 月度 KPI 達成
  - 趨勢分析
  - 策略調整

季度 OKR 審查 (半天):
  - OKR 進度
  - 策略檢討
  - 下季規劃
```

### 9.2 指標驅動優化

```python
def metric_driven_optimization(metric, value, target):
    """
    根據指標自動觸發優化行動
    """
    if metric == "conversion_rate" and value < target * 0.8:
        actions = [
            "啟動 A/B 測試新上傳流程",
            "優化載入速度",
            "簡化操作步驟"
        ]

    elif metric == "generation_time" and value > target:
        actions = [
            "增加伺服器資源",
            "優化 AI 模型",
            "啟用更多快取"
        ]

    elif metric == "churn_rate" and value > target:
        actions = [
            "用戶訪談了解原因",
            "改進 onboarding",
            "推出留存活動"
        ]

    return actions
```

---

## 10. 報告模板

### 10.1 週報模板

```markdown
# 週度數據報告
**期間**: 2025-09-16 至 2025-09-22

## 核心指標
- DAU: 3,256 (+12% WoW)
- 生成數: 45,231 (+18% WoW)
- NPS: 52 (+3)

## 本週亮點
- 韓式風格使用率提升 25%
- 生成時間優化至平均 20 秒
- 新用戶留存率達到 45%

## 需要關注
- API 成本上升 15%
- 移動端轉換率偏低

## 下週計畫
- 發布批次處理功能
- 優化移動端體驗
- A/B 測試新風格
```

### 10.2 月報模板

```markdown
# 月度業務審查
**月份**: 2025-09

## 執行摘要
本月 MAU 達到 15,234，超越目標 12%
MRR 成長至 $8,500，付費轉換率 3.2%

## KPI 達成情況
| 指標 | 目標 | 實際 | 達成率 |
|-----|------|------|--------|
| MAU | 14,000 | 15,234 | 109% |
| MRR | $8,000 | $8,500 | 106% |
| NPS | 50 | 52 | 104% |

## 關鍵洞察
1. 韓式風格最受歡迎 (35% 使用率)
2. 週二、週四為使用高峰
3. 推薦用戶價值高出 40%

## 行動項目
- [ ] 增加韓式風格變化
- [ ] 優化高峰期效能
- [ ] 強化推薦計畫
```

---

**文件管理**:
- 更新頻率: 每月
- 負責人: 數據分析團隊
- 下次審查: 2025-10-23