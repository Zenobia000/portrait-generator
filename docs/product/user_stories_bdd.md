# 使用者故事與 BDD 場景
## AI 形象照生成器

**文件版本**: v1.0.0
**更新日期**: 2025-09-23
**產品經理**: Sunny Chen

---

## 1. Epic 總覽

### Epic 1: 使用者上傳與圖片處理
讓使用者能輕鬆上傳個人照片並確保圖片品質符合 AI 處理需求

### Epic 2: AI 形象照生成
提供多種專業風格選擇，快速生成高品質形象照

### Epic 3: 結果優化與下載
讓使用者能預覽、調整並下載滿意的形象照

### Epic 4: 使用者帳號管理
提供個人化服務與歷史記錄管理

---

## 2. 使用者故事 (User Stories)

### 🎯 Epic 1: 使用者上傳與圖片處理

#### US-101: 圖片上傳
```
作為一個求職者
我想要上傳我的個人照片
以便生成專業的形象照
```

**驗收標準**:
- 支援拖放上傳
- 支援點擊選擇檔案
- 顯示上傳進度
- 檔案大小限制提示

**BDD 場景**:
```gherkin
Feature: 圖片上傳功能
  作為使用者，我想要上傳照片來生成形象照

  Background:
    Given 我在形象照生成器首頁

  Scenario: 成功上傳有效圖片
    Given 我有一張 JPG 格式的個人照片
    And 檔案大小為 2MB
    When 我拖放照片到上傳區域
    Then 系統應該顯示上傳進度條
    And 上傳完成後顯示圖片預覽
    And 顯示 "上傳成功" 訊息

  Scenario: 上傳過大檔案失敗
    Given 我有一張 15MB 的照片
    When 我嘗試上傳這張照片
    Then 系統應該顯示錯誤訊息 "檔案大小超過 10MB 限制"
    And 不接受該檔案

  Scenario: 上傳不支援格式
    Given 我有一個 BMP 格式的圖片
    When 我嘗試上傳這個檔案
    Then 系統應該顯示錯誤訊息 "不支援 BMP 格式，請上傳 JPG、PNG 或 WEBP"
```

#### US-102: 臉部偵測驗證
```
作為一個使用者
我想要系統自動偵測照片中的臉部
以確保能成功生成形象照
```

**BDD 場景**:
```gherkin
Scenario: 成功偵測單一臉部
  Given 我上傳了一張清晰的個人照
  When 系統進行臉部偵測
  Then 應該成功識別出一張臉
  And 在臉部周圍顯示偵測框
  And 顯示 "臉部偵測成功" 訊息

Scenario: 偵測到多張臉部
  Given 我上傳了一張團體照
  When 系統進行臉部偵測
  Then 應該識別出多張臉
  And 提示我 "偵測到多張臉部，請選擇要處理的臉部"
  And 讓我點選想要的臉部

Scenario: 無法偵測臉部
  Given 我上傳了一張風景照
  When 系統進行臉部偵測
  Then 應該顯示警告 "無法偵測到臉部"
  And 提供重新上傳選項
```

### 🎯 Epic 2: AI 形象照生成

#### US-201: 風格選擇
```
作為一個年輕專業人士
我想要選擇不同的形象照風格
以符合不同的使用場景
```

**BDD 場景**:
```gherkin
Feature: 風格選擇功能
  使用者可以選擇不同的形象照風格

  Scenario: 瀏覽可用風格
    Given 我已成功上傳照片
    When 我進入風格選擇頁面
    Then 我應該看到以下風格選項：
      | 風格名稱 | 描述 | 預覽圖 |
      | 商務專業 | 正式商務場合 | business.jpg |
      | 韓式證件 | 清新自然風格 | korean.jpg |
      | 創意活潑 | 展現個性 | creative.jpg |
      | 休閒日常 | 輕鬆自然 | casual.jpg |

  Scenario: 預覽風格效果
    Given 我在風格選擇頁面
    When 我點擊 "商務專業" 風格
    Then 應該顯示該風格的範例圖片
    And 顯示風格特色說明
    And 預估生成時間

  Scenario: 選擇付費風格
    Given 我是免費用戶
    When 我選擇標記為 "Premium" 的風格
    Then 系統應該顯示升級提示
    And 提供訂閱方案選項
```

#### US-202: 即時生成
```
作為一個急需形象照的使用者
我想要快速獲得生成結果
以節省等待時間
```

**BDD 場景**:
```gherkin
Scenario: 開始生成流程
  Given 我已選擇 "商務專業" 風格
  And 確認了所有設定
  When 我點擊 "開始生成" 按鈕
  Then 系統應該顯示生成進度
  And 顯示預計剩餘時間
  And 播放載入動畫

Scenario: 生成進度更新
  Given 生成程序正在進行
  When 處理進入不同階段
  Then 進度條應該更新：
    | 階段 | 進度 | 訊息 |
    | 預處理 | 20% | 正在分析圖片... |
    | AI 處理 | 60% | AI 生成中... |
    | 後處理 | 90% | 優化圖片品質... |
    | 完成 | 100% | 生成完成！ |

Scenario: 生成失敗處理
  Given 生成過程中發生錯誤
  When API 回應錯誤
  Then 顯示友善的錯誤訊息
  And 提供重試選項
  And 保留使用者的設定
```

### 🎯 Epic 3: 結果優化與下載

#### US-301: 結果預覽
```
作為一個注重細節的使用者
我想要仔細檢視生成結果
以確保符合我的期望
```

**BDD 場景**:
```gherkin
Feature: 形象照預覽功能

  Scenario: 查看生成結果
    Given AI 已完成形象照生成
    When 顯示結果頁面
    Then 我應該看到：
      | 元素 | 描述 |
      | 原圖 | 左側顯示原始上傳照片 |
      | 生成圖 | 右側顯示生成的形象照 |
      | 比較滑塊 | 可拖動比較兩張圖片 |
      | 放大功能 | 點擊可放大檢視細節 |

  Scenario: 比較原圖與生成圖
    Given 我在結果預覽頁面
    When 我拖動比較滑塊
    Then 可以無縫切換查看原圖和生成圖
    And 滑塊位置會即時更新顯示比例

  Scenario: 不滿意結果
    Given 我檢視了生成結果
    And 我不滿意現在的效果
    When 我點擊 "重新生成" 按鈕
    Then 返回風格選擇頁面
    And 保留我的原始照片
    And 可以選擇不同風格
```

#### US-302: 圖片下載
```
作為一個滿意結果的使用者
我想要下載高品質的形象照
以用於各種用途
```

**BDD 場景**:
```gherkin
Scenario: 下載高解析度圖片
  Given 我滿意生成結果
  When 我點擊 "下載" 按鈕
  Then 系統應該提供下載選項：
    | 格式 | 解析度 | 用途 |
    | JPG | 2048x2048 | 高品質列印 |
    | PNG | 1024x1024 | 網路使用 |
    | WEBP | 512x512 | 社群媒體 |

  Scenario: 免費用戶下載限制
    Given 我是免費用戶
    And 我已下載 5 張圖片本月
    When 我嘗試下載第 6 張
    Then 顯示 "已達本月免費額度"
    And 提供升級選項

  Scenario: 批次下載
    Given 我生成了多張不同風格的形象照
    When 我選擇多張圖片
    And 點擊 "批次下載"
    Then 系統應該打包成 ZIP 檔案
    And 開始下載
```

### 🎯 Epic 4: 使用者帳號管理

#### US-401: 註冊與登入
```
作為一個新使用者
我想要創建帳號
以保存我的生成歷史
```

**BDD 場景**:
```gherkin
Feature: 使用者認證系統

  Scenario: 社群媒體快速註冊
    Given 我是新訪客
    When 我點擊 "使用 Google 註冊"
    And 授權應用程式存取
    Then 自動創建帳號
    And 登入系統
    And 顯示歡迎訊息

  Scenario: Email 註冊
    Given 我在註冊頁面
    When 我輸入：
      | 欄位 | 值 |
      | Email | user@example.com |
      | 密碼 | SecurePass123! |
      | 確認密碼 | SecurePass123! |
    And 點擊 "註冊"
    Then 發送驗證郵件
    And 顯示 "請檢查您的信箱"

  Scenario: 登入現有帳號
    Given 我有註冊帳號
    When 我輸入正確的帳號密碼
    And 點擊 "登入"
    Then 成功登入系統
    And 顯示個人儀表板
    And 載入歷史記錄
```

#### US-402: 生成歷史管理
```
作為一個經常使用的用戶
我想要查看和管理我的生成歷史
以便重複使用或分享
```

**BDD 場景**:
```gherkin
Scenario: 查看歷史記錄
  Given 我已登入帳號
  When 我進入 "我的作品" 頁面
  Then 顯示我的生成歷史：
    | 日期 | 風格 | 狀態 | 操作 |
    | 2025-09-20 | 商務專業 | 完成 | 下載/分享/刪除 |
    | 2025-09-19 | 韓式證件 | 完成 | 下載/分享/刪除 |
  And 可以按日期排序
  And 可以按風格篩選

Scenario: 重新編輯歷史圖片
  Given 我在歷史記錄頁面
  When 我點擊某張圖片的 "重新編輯"
  Then 載入原始圖片
  And 進入風格選擇頁面
  And 可以選擇新風格生成

Scenario: 分享生成結果
  Given 我想分享一張形象照
  When 我點擊 "分享" 按鈕
  Then 生成分享連結
  And 提供社群媒體分享選項：
    | 平台 | 動作 |
    | Facebook | 開啟分享視窗 |
    | LinkedIn | 開啟分享視窗 |
    | 複製連結 | 複製到剪貼簿 |
```

---

## 3. 非功能性需求場景

### NFR-01: 效能需求
```gherkin
Feature: 系統效能

  Scenario: 頁面載入速度
    Given 使用者訪問網站
    When 頁面開始載入
    Then 首頁應該在 2 秒內完全載入
    And 核心功能在 1 秒內可互動

  Scenario: 並發處理能力
    Given 100 個使用者同時上傳圖片
    When 系統處理這些請求
    Then 所有請求都應該被接受
    And 平均處理時間不超過 30 秒
    And 無系統錯誤發生
```

### NFR-02: 安全性需求
```gherkin
Feature: 資料安全

  Scenario: 圖片隱私保護
    Given 使用者上傳個人照片
    When 圖片儲存在系統中
    Then 使用 AES-256 加密
    And 48 小時後自動刪除
    And 只有使用者本人可存取

  Scenario: 防止惡意使用
    Given 偵測到異常使用模式
    When 單一 IP 1 分鐘內請求超過 10 次
    Then 暫時封鎖該 IP
    And 記錄在安全日誌
    And 通知管理員
```

---

## 4. 測試優先級矩陣

| 功能 | 優先級 | 風險等級 | 測試類型 |
|-----|-------|---------|---------|
| 圖片上傳 | P0 | 高 | 單元測試、整合測試、E2E |
| 臉部偵測 | P0 | 高 | 整合測試、驗收測試 |
| AI 生成 | P0 | 高 | 整合測試、效能測試 |
| 風格選擇 | P1 | 中 | 功能測試、UI 測試 |
| 下載功能 | P1 | 中 | 功能測試、整合測試 |
| 用戶註冊 | P1 | 中 | 整合測試、安全測試 |
| 歷史記錄 | P2 | 低 | 功能測試 |
| 分享功能 | P2 | 低 | 整合測試 |

---

## 5. 驗收測試檢查清單

### 基本功能檢查
- [ ] 可以成功上傳 JPG/PNG/WEBP 圖片
- [ ] 正確顯示檔案大小限制警告
- [ ] 臉部偵測準確率 > 95%
- [ ] 所有風格都能正常生成
- [ ] 生成時間 < 30 秒
- [ ] 可以下載生成的圖片
- [ ] 圖片品質符合預期

### 使用者體驗檢查
- [ ] 介面響應流暢
- [ ] 錯誤訊息清晰友善
- [ ] 載入狀態明確
- [ ] 手機版正常運作
- [ ] 支援主流瀏覽器

### 商業邏輯檢查
- [ ] 免費額度限制正確
- [ ] 付費功能正確解鎖
- [ ] 計費邏輯正確
- [ ] 歷史記錄完整

---

## 6. 端到端測試腳本範例

```typescript
// e2e/portrait-generation.spec.ts
describe('形象照生成完整流程', () => {
  it('新用戶生成第一張形象照', async () => {
    // 1. 訪問首頁
    await page.goto('/');
    await expect(page).toHaveTitle('AI 形象照生成器');

    // 2. 上傳圖片
    await page.setInputFiles('#photo-upload', 'test-photo.jpg');
    await page.waitForSelector('.preview-image');

    // 3. 確認臉部偵測
    await expect(page.locator('.face-detected')).toBeVisible();

    // 4. 選擇風格
    await page.click('[data-style="professional"]');
    await page.click('#generate-button');

    // 5. 等待生成
    await page.waitForSelector('.generation-complete', {
      timeout: 30000
    });

    // 6. 檢查結果
    await expect(page.locator('.result-image')).toBeVisible();
    await expect(page.locator('.download-button')).toBeEnabled();

    // 7. 下載圖片
    const download = await page.waitForEvent('download');
    await page.click('.download-button');
    expect(download.suggestedFilename()).toContain('portrait');
  });
});
```

---

**文件管理**:
- 最後更新: 2025-09-23
- 下次審查: 2025-10-23
- 負責人: 產品團隊