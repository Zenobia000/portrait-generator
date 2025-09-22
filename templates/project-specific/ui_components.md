# 🎨 韓式拍貼機 UI 元件規格

## 🌸 設計系統總覽

### 品牌定位
- **風格**: 韓國拍貼機 (Purikura/Photo Booth)
- **調性**: 可愛、夢幻、專業
- **目標用戶**: 18-35歲尋求專業形象照的年輕族群

## 🎨 色彩系統

```scss
// src/main/typescript/styles/colors.scss
$colors: (
  // 主色調
  primary: (
    100: #FFF0F5,  // 薰衣草粉
    200: #FFE4E1,  // 霧霾粉
    300: #FFB6C1,  // 淺粉紅
    400: #FF69B4,  // 熱粉紅
    500: #FF1493,  // 深粉紅
  ),

  // 輔助色
  secondary: (
    100: #F0F8FF,  // 愛麗絲藍
    200: #E6E6FA,  // 薰衣草
    300: #DDA0DD,  // 李子色
    400: #BA55D3,  // 中蘭花紫
    500: #9400D3,  // 紫羅蘭
  ),

  // 強調色
  accent: (
    yellow: #FFD700,  // 金色
    mint: #98FB98,   // 薄荷綠
    peach: #FFDAB9,  // 桃色
    sky: #87CEEB,    // 天藍
  ),

  // 中性色
  neutral: (
    white: #FFFFFF,
    gray-100: #F5F5F5,
    gray-300: #E0E0E0,
    gray-500: #9E9E9E,
    gray-700: #616161,
    black: #212121,
  )
);
```

## 🖼️ 核心元件

### 1. 照片上傳元件
```typescript
// src/main/typescript/components/PhotoUploader.tsx
interface PhotoUploaderProps {
  maxSize: number;  // 最大檔案大小 (MB)
  acceptedFormats: string[];  // 接受的檔案格式
  onUpload: (file: File) => void;
}

const PhotoUploader: React.FC<PhotoUploaderProps> = () => {
  return (
    <div className="photo-uploader">
      {/* 拖放區域 */}
      <div className="drop-zone">
        <Icon name="camera" size="large" />
        <p className="upload-text">
          拖放您的照片或點擊上傳
        </p>
        <Button variant="gradient" size="medium">
          選擇照片
        </Button>
      </div>

      {/* 預覽區域 */}
      <div className="preview-container">
        <img className="preview-image" />
        <div className="preview-overlay">
          <Button icon="refresh">重新選擇</Button>
        </div>
      </div>
    </div>
  );
};
```

### 2. 風格選擇器
```typescript
// src/main/typescript/components/StyleSelector.tsx
interface Style {
  id: string;
  name: string;
  preview: string;
  description: string;
  emoji: string;
}

const styles: Style[] = [
  {
    id: 'business',
    name: '商務專業',
    preview: '/previews/business.jpg',
    description: '正式、可靠、專業',
    emoji: '💼'
  },
  {
    id: 'creative',
    name: '創意活潑',
    preview: '/previews/creative.jpg',
    description: '活潑、創新、親切',
    emoji: '🎨'
  },
  {
    id: 'korean',
    name: '韓式證件',
    preview: '/previews/korean.jpg',
    description: '清新、自然、甜美',
    emoji: '🌸'
  },
  {
    id: 'casual',
    name: '休閒日常',
    preview: '/previews/casual.jpg',
    description: '輕鬆、自然、親和',
    emoji: '☕'
  }
];

const StyleSelector: React.FC = () => {
  return (
    <div className="style-selector">
      <h3 className="selector-title">
        <span className="emoji">✨</span>
        選擇您的風格
      </h3>
      <div className="style-grid">
        {styles.map(style => (
          <StyleCard key={style.id} {...style} />
        ))}
      </div>
    </div>
  );
};
```

### 3. 拍照框架元件
```typescript
// src/main/typescript/components/PhotoFrame.tsx
interface PhotoFrameProps {
  image: string;
  frame: 'heart' | 'star' | 'flower' | 'rainbow' | 'none';
  effects: {
    blur: boolean;
    sparkle: boolean;
    sticker: string[];
  };
}

const PhotoFrame: React.FC<PhotoFrameProps> = ({ image, frame, effects }) => {
  return (
    <div className="photo-frame-container">
      {/* 主照片 */}
      <div className={`photo-main ${effects.blur ? 'soft-blur' : ''}`}>
        <img src={image} alt="Portrait" />
      </div>

      {/* 裝飾框 */}
      {frame !== 'none' && (
        <div className={`frame-overlay frame-${frame}`} />
      )}

      {/* 特效層 */}
      {effects.sparkle && (
        <div className="sparkle-effect">
          {[...Array(20)].map((_, i) => (
            <span key={i} className="sparkle" />
          ))}
        </div>
      )}

      {/* 貼紙 */}
      <div className="sticker-container">
        {effects.sticker.map((sticker, i) => (
          <img key={i} src={`/stickers/${sticker}.png`} className="sticker" />
        ))}
      </div>
    </div>
  );
};
```

### 4. 進度指示器
```typescript
// src/main/typescript/components/GenerationProgress.tsx
interface ProgressStep {
  id: string;
  label: string;
  emoji: string;
  duration: number;  // 預估秒數
}

const steps: ProgressStep[] = [
  { id: 'upload', label: '上傳中', emoji: '📤', duration: 2 },
  { id: 'analyze', label: '分析臉部', emoji: '👤', duration: 1 },
  { id: 'generate', label: 'AI 生成中', emoji: '🎨', duration: 5 },
  { id: 'enhance', label: '優化中', emoji: '✨', duration: 2 },
  { id: 'complete', label: '完成!', emoji: '🎉', duration: 0 }
];

const GenerationProgress: React.FC = () => {
  return (
    <div className="generation-progress">
      <div className="progress-track">
        {steps.map((step, index) => (
          <div key={step.id} className="progress-step">
            <div className="step-indicator">
              <span className="emoji">{step.emoji}</span>
            </div>
            <span className="step-label">{step.label}</span>
          </div>
        ))}
      </div>
      <div className="progress-bar">
        <div className="progress-fill" />
      </div>
    </div>
  );
};
```

### 5. 結果展示卡片
```typescript
// src/main/typescript/components/ResultCard.tsx
interface ResultCardProps {
  original: string;
  generated: string;
  style: string;
  onDownload: () => void;
  onShare: () => void;
  onRegenerate: () => void;
}

const ResultCard: React.FC<ResultCardProps> = (props) => {
  return (
    <div className="result-card">
      {/* 比較滑塊 */}
      <div className="comparison-slider">
        <div className="image-before">
          <img src={props.original} />
          <span className="label">原始</span>
        </div>
        <div className="image-after">
          <img src={props.generated} />
          <span className="label">生成</span>
        </div>
        <div className="slider-handle">
          <Icon name="arrows-h" />
        </div>
      </div>

      {/* 操作按鈕 */}
      <div className="action-buttons">
        <Button
          variant="primary"
          icon="download"
          onClick={props.onDownload}
        >
          下載
        </Button>
        <Button
          variant="secondary"
          icon="share"
          onClick={props.onShare}
        >
          分享
        </Button>
        <Button
          variant="outline"
          icon="refresh"
          onClick={props.onRegenerate}
        >
          重新生成
        </Button>
      </div>
    </div>
  );
};
```

## 🎭 動畫效果

```scss
// src/main/typescript/styles/animations.scss

// 彈跳進入
@keyframes bounceIn {
  0% { transform: scale(0.3); opacity: 0; }
  50% { transform: scale(1.05); }
  70% { transform: scale(0.9); }
  100% { transform: scale(1); opacity: 1; }
}

// 脈動效果
@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.05); }
}

// 閃光效果
@keyframes sparkle {
  0%, 100% { opacity: 0; transform: scale(0); }
  50% { opacity: 1; transform: scale(1); }
}

// 漸層移動
@keyframes gradientShift {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

// 載入中旋轉
@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

// 漂浮效果
@keyframes float {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-10px); }
}
```

## 📱 響應式設計

```scss
// src/main/typescript/styles/breakpoints.scss
$breakpoints: (
  mobile: 320px,
  tablet: 768px,
  desktop: 1024px,
  wide: 1440px
);

@mixin responsive($breakpoint) {
  @media (min-width: map-get($breakpoints, $breakpoint)) {
    @content;
  }
}

// 使用範例
.photo-booth-container {
  padding: 16px;

  @include responsive(tablet) {
    padding: 24px;
  }

  @include responsive(desktop) {
    padding: 32px;
    max-width: 1200px;
    margin: 0 auto;
  }
}
```

## 🌈 特殊效果

### 柔焦美肌效果
```css
.soft-blur {
  filter: blur(0.5px);
  image-rendering: smooth;
}

.beauty-filter {
  filter:
    brightness(1.1)
    contrast(0.95)
    saturate(1.2);
}
```

### 夢幻光暈
```css
.dreamy-glow {
  box-shadow:
    0 0 20px rgba(255, 182, 193, 0.3),
    0 0 40px rgba(255, 182, 193, 0.2),
    0 0 60px rgba(255, 182, 193, 0.1);
}
```

### 漸層背景
```css
.gradient-bg {
  background: linear-gradient(
    135deg,
    #667eea 0%,
    #764ba2 100%
  );
  background-size: 200% 200%;
  animation: gradientShift 15s ease infinite;
}
```

## 🎯 無障礙設計

### ARIA 標籤
```tsx
<button
  aria-label="上傳照片"
  aria-describedby="upload-description"
  role="button"
  tabIndex={0}
>
  <Icon name="camera" aria-hidden="true" />
  <span id="upload-description">點擊或拖放照片以上傳</span>
</button>
```

### 鍵盤導航
```typescript
const handleKeyPress = (e: KeyboardEvent) => {
  switch(e.key) {
    case 'Enter':
    case ' ':
      handleUpload();
      break;
    case 'Escape':
      handleCancel();
      break;
  }
};
```

## 📦 元件庫整合

推薦使用的 UI 庫：
- **Ant Design**: 企業級 UI 設計
- **Material-UI**: Material Design 元件
- **Chakra UI**: 模組化元件系統
- **Framer Motion**: 動畫效果庫
- **React Spring**: 物理動畫庫