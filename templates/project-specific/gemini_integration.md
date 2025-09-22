# 🤖 Gemini API 整合指南

## 📋 概覽

本指南詳細說明如何整合 Google Gemini API 來實現專業形象照生成功能。

## 🔑 API 設定

### 1. 取得 API 金鑰
```bash
# 1. 前往 Google AI Studio
https://makersuite.google.com/app/apikey

# 2. 建立新的 API 金鑰

# 3. 設定環境變數
export GEMINI_API_KEY="your-api-key-here"
```

### 2. 安裝套件
```bash
pip install google-generativeai pillow aiohttp python-dotenv
```

## 🏗️ 核心實作

### 基礎客戶端設定
```python
# src/main/python/services/gemini_client.py
import os
import google.generativeai as genai
from typing import Optional, Dict, Any
from dataclasses import dataclass
import asyncio
from PIL import Image

@dataclass
class GeminiConfig:
    """Gemini API 配置"""
    api_key: str
    model_name: str = "gemini-1.5-pro-vision"  # 支援圖片輸入的模型
    temperature: float = 0.7
    top_k: int = 40
    top_p: float = 0.95
    max_output_tokens: int = 2048
    safety_settings: Optional[Dict] = None

class GeminiClient:
    """Gemini API 客戶端"""

    def __init__(self, config: GeminiConfig):
        self.config = config
        genai.configure(api_key=config.api_key)
        self.model = genai.GenerativeModel(
            model_name=config.model_name,
            generation_config={
                "temperature": config.temperature,
                "top_k": config.top_k,
                "top_p": config.top_p,
                "max_output_tokens": config.max_output_tokens,
            },
            safety_settings=config.safety_settings or self._default_safety_settings()
        )

    def _default_safety_settings(self):
        """預設安全設定"""
        return [
            {
                "category": "HARM_CATEGORY_HARASSMENT",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
            },
            {
                "category": "HARM_CATEGORY_HATE_SPEECH",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
            },
            {
                "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
            },
            {
                "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
            }
        ]
```

### 形象照生成服務
```python
# src/main/python/services/portrait_generator.py
from typing import Tuple, List, Optional
import io
import base64
from PIL import Image
import numpy as np

class PortraitGenerator:
    """專業形象照生成器"""

    def __init__(self, gemini_client: GeminiClient):
        self.client = gemini_client
        self.prompt_templates = self._load_prompt_templates()

    async def generate_portrait(
        self,
        input_image: Image.Image,
        style: str = "professional",
        custom_prompt: Optional[str] = None
    ) -> Image.Image:
        """
        生成專業形象照

        Args:
            input_image: 原始照片
            style: 風格類型
            custom_prompt: 自訂提示詞

        Returns:
            生成的形象照
        """
        # 準備提示詞
        prompt = custom_prompt or self.prompt_templates.get(style, self.prompt_templates["default"])

        # 準備圖片數據
        img_byte_arr = io.BytesIO()
        input_image.save(img_byte_arr, format='PNG')
        img_byte_arr = img_byte_arr.getvalue()

        # 呼叫 Gemini API
        response = await self._call_gemini_api(img_byte_arr, prompt)

        # 處理回應
        generated_image = self._process_response(response)

        return generated_image

    def _load_prompt_templates(self) -> Dict[str, str]:
        """載入提示詞模板"""
        return {
            "professional": """
            請將這張照片轉換為專業的商務形象照，要求如下：
            1. 保持人物的臉部特徵完全不變
            2. 優化光線，使用專業攝影棚光線效果
            3. 背景改為乾淨的辦公室或純色背景
            4. 服裝調整為正式商務裝
            5. 確保照片看起來自然、專業
            6. 維持高解析度輸出

            重要：必須保持人物的身份特徵可識別。
            """,

            "korean_style": """
            請將這張照片轉換為韓式證件照風格，要求如下：
            1. 保持人物臉部特徵，但進行輕微美顏
            2. 皮膚要有韓式的白皙透亮效果
            3. 柔和的粉色調濾鏡
            4. 背景使用淡藍色或淡粉色漸層
            5. 整體要有柔焦效果但不失清晰度
            6. 表情自然甜美

            風格參考：韓國證件照、韓式拍貼機照片
            """,

            "creative": """
            請將這張照片轉換為創意專業形象照：
            1. 保持人物特徵的同時增加藝術感
            2. 使用有趣的光影效果
            3. 背景可以有創意元素但不搶眼
            4. 色彩可以更活潑但保持專業感
            5. 可以加入輕微的藝術濾鏡效果

            目標：專業但不失個性的形象照
            """,

            "casual": """
            請將這張照片轉換為休閒專業形象照：
            1. 保持人物自然的表情和特徵
            2. 服裝調整為商務休閒風格
            3. 背景使用咖啡廳或現代辦公空間
            4. 光線自然柔和
            5. 整體氛圍輕鬆但專業

            適用場景：LinkedIn、個人網站、社交媒體專業形象
            """,

            "default": "請優化這張照片成為專業形象照，保持人物特徵不變。"
        }

    async def _call_gemini_api(self, image_data: bytes, prompt: str) -> Dict:
        """呼叫 Gemini API"""
        try:
            # 準備圖片
            image_parts = [
                {
                    "mime_type": "image/png",
                    "data": base64.b64encode(image_data).decode()
                }
            ]

            # 生成內容
            response = await asyncio.to_thread(
                self.client.model.generate_content,
                [prompt, image_parts[0]]
            )

            return response

        except Exception as e:
            raise Exception(f"Gemini API 呼叫失敗: {str(e)}")

    def _process_response(self, response) -> Image.Image:
        """處理 API 回應"""
        # 注意：Gemini 目前主要用於圖片理解和文字生成
        # 圖片生成需要結合其他服務如 Imagen API
        # 這裡示範基本的處理流程

        if response.text:
            # 如果回應包含圖片描述，可以用其他服務生成
            description = response.text
            # TODO: 整合圖片生成服務
            return self._generate_from_description(description)

        raise ValueError("無法從 Gemini 回應生成圖片")
```

### 進階功能實作

#### 1. 批次處理
```python
# src/main/python/services/batch_processor.py
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Tuple
import asyncio

class BatchPortraitProcessor:
    """批次形象照處理器"""

    def __init__(self, generator: PortraitGenerator, max_workers: int = 4):
        self.generator = generator
        self.max_workers = max_workers

    async def process_batch(
        self,
        images: List[Tuple[Image.Image, str]],
        progress_callback=None
    ) -> List[Image.Image]:
        """
        批次處理多張照片

        Args:
            images: (圖片, 風格) 的列表
            progress_callback: 進度回調函數

        Returns:
            生成的圖片列表
        """
        results = []
        total = len(images)

        # 使用異步處理
        tasks = []
        for i, (image, style) in enumerate(images):
            task = asyncio.create_task(
                self._process_single(image, style, i, total, progress_callback)
            )
            tasks.append(task)

        # 等待所有任務完成
        results = await asyncio.gather(*tasks)

        return results

    async def _process_single(
        self,
        image: Image.Image,
        style: str,
        index: int,
        total: int,
        progress_callback
    ) -> Image.Image:
        """處理單張圖片"""
        try:
            result = await self.generator.generate_portrait(image, style)

            if progress_callback:
                await progress_callback(index + 1, total, "success")

            return result

        except Exception as e:
            if progress_callback:
                await progress_callback(index + 1, total, "error", str(e))
            raise
```

#### 2. 提示詞優化器
```python
# src/main/python/core/prompt_optimizer.py
class PromptOptimizer:
    """提示詞優化器"""

    def __init__(self):
        self.style_keywords = self._load_style_keywords()
        self.quality_modifiers = self._load_quality_modifiers()

    def optimize_prompt(
        self,
        base_prompt: str,
        user_preferences: Dict[str, Any]
    ) -> str:
        """
        根據使用者偏好優化提示詞

        Args:
            base_prompt: 基礎提示詞
            user_preferences: 使用者偏好設定

        Returns:
            優化後的提示詞
        """
        optimized = base_prompt

        # 加入風格關鍵字
        if style := user_preferences.get("style"):
            style_keywords = self.style_keywords.get(style, [])
            optimized += f" Style keywords: {', '.join(style_keywords)}."

        # 加入品質修飾詞
        if quality := user_preferences.get("quality", "high"):
            quality_modifiers = self.quality_modifiers.get(quality, [])
            optimized += f" Quality: {', '.join(quality_modifiers)}."

        # 加入特定要求
        if requirements := user_preferences.get("specific_requirements"):
            optimized += f" Additional requirements: {requirements}"

        # 加入負面提示詞（要避免的元素）
        if negative := user_preferences.get("negative_prompt"):
            optimized += f" Avoid: {negative}"

        return optimized

    def _load_style_keywords(self) -> Dict[str, List[str]]:
        """載入風格關鍵字"""
        return {
            "professional": [
                "corporate", "business", "formal",
                "clean", "sharp", "polished"
            ],
            "korean": [
                "K-beauty", "soft focus", "pastel",
                "dreamy", "glowing skin", "natural beauty"
            ],
            "creative": [
                "artistic", "vibrant", "unique",
                "modern", "innovative", "expressive"
            ],
            "casual": [
                "relaxed", "approachable", "friendly",
                "natural", "comfortable", "authentic"
            ]
        }

    def _load_quality_modifiers(self) -> Dict[str, List[str]]:
        """載入品質修飾詞"""
        return {
            "high": [
                "8K resolution", "ultra detailed",
                "professional photography", "studio lighting"
            ],
            "medium": [
                "high quality", "well-lit",
                "clear", "professional"
            ],
            "fast": [
                "quick render", "efficient",
                "standard quality"
            ]
        }
```

#### 3. 快取機制
```python
# src/main/python/services/cache_service.py
import hashlib
import pickle
from typing import Optional, Any
from datetime import datetime, timedelta
import redis
import json

class PortraitCache:
    """形象照生成快取服務"""

    def __init__(self, redis_client: redis.Redis, ttl: int = 3600):
        self.redis = redis_client
        self.ttl = ttl  # 快取存活時間（秒）

    def generate_key(
        self,
        image_hash: str,
        style: str,
        params: Dict
    ) -> str:
        """生成快取鍵"""
        params_str = json.dumps(params, sort_keys=True)
        combined = f"{image_hash}:{style}:{params_str}"
        return hashlib.sha256(combined.encode()).hexdigest()

    async def get(self, key: str) -> Optional[Image.Image]:
        """從快取獲取圖片"""
        try:
            data = await self.redis.get(key)
            if data:
                return pickle.loads(data)
        except Exception as e:
            print(f"Cache get error: {e}")
        return None

    async def set(
        self,
        key: str,
        image: Image.Image,
        ttl: Optional[int] = None
    ):
        """將圖片存入快取"""
        try:
            data = pickle.dumps(image)
            await self.redis.setex(
                key,
                ttl or self.ttl,
                data
            )
        except Exception as e:
            print(f"Cache set error: {e}")

    async def invalidate(self, pattern: str):
        """使符合模式的快取失效"""
        try:
            keys = await self.redis.keys(pattern)
            if keys:
                await self.redis.delete(*keys)
        except Exception as e:
            print(f"Cache invalidate error: {e}")
```

## 🔒 安全性考量

### 1. API 金鑰管理
```python
# src/main/python/config/security.py
import os
from cryptography.fernet import Fernet

class SecureConfig:
    """安全配置管理"""

    def __init__(self):
        self.cipher_suite = Fernet(os.environ.get("ENCRYPTION_KEY"))

    def get_api_key(self) -> str:
        """安全地獲取 API 金鑰"""
        encrypted_key = os.environ.get("ENCRYPTED_GEMINI_KEY")
        if encrypted_key:
            return self.cipher_suite.decrypt(encrypted_key.encode()).decode()
        return os.environ.get("GEMINI_API_KEY", "")

    def validate_api_key(self, key: str) -> bool:
        """驗證 API 金鑰格式"""
        if not key or len(key) < 30:
            return False
        if not key.startswith("AI"):
            return False
        return True
```

### 2. 請求限流
```python
# src/main/python/middleware/rate_limiter.py
from fastapi import HTTPException
from collections import defaultdict
from datetime import datetime, timedelta
import asyncio

class RateLimiter:
    """API 請求限流器"""

    def __init__(self, max_requests: int = 10, window: int = 60):
        self.max_requests = max_requests
        self.window = timedelta(seconds=window)
        self.requests = defaultdict(list)

    async def check_rate_limit(self, client_id: str) -> bool:
        """檢查請求是否超過限制"""
        now = datetime.now()

        # 清理過期的請求記錄
        self.requests[client_id] = [
            req_time for req_time in self.requests[client_id]
            if now - req_time < self.window
        ]

        # 檢查是否超過限制
        if len(self.requests[client_id]) >= self.max_requests:
            raise HTTPException(
                status_code=429,
                detail=f"Too many requests. Max {self.max_requests} per {self.window.seconds} seconds"
            )

        # 記錄新請求
        self.requests[client_id].append(now)
        return True
```

## 📊 監控與日誌

```python
# src/main/python/services/monitoring.py
import logging
from datetime import datetime
from typing import Dict, Any
import json

class GeminiMonitor:
    """Gemini API 使用監控"""

    def __init__(self, logger: logging.Logger):
        self.logger = logger
        self.metrics = {
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "total_tokens": 0,
            "average_latency": 0
        }

    async def log_request(
        self,
        request_id: str,
        style: str,
        start_time: datetime,
        end_time: datetime,
        success: bool,
        tokens_used: int = 0,
        error: Optional[str] = None
    ):
        """記錄 API 請求"""
        latency = (end_time - start_time).total_seconds()

        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "request_id": request_id,
            "style": style,
            "latency": latency,
            "success": success,
            "tokens_used": tokens_used
        }

        if error:
            log_entry["error"] = error

        # 更新指標
        self.metrics["total_requests"] += 1
        if success:
            self.metrics["successful_requests"] += 1
        else:
            self.metrics["failed_requests"] += 1
        self.metrics["total_tokens"] += tokens_used

        # 計算平均延遲
        n = self.metrics["total_requests"]
        avg = self.metrics["average_latency"]
        self.metrics["average_latency"] = (avg * (n - 1) + latency) / n

        # 記錄日誌
        self.logger.info(json.dumps(log_entry))

    def get_metrics(self) -> Dict[str, Any]:
        """獲取監控指標"""
        return self.metrics.copy()
```

## 🧪 測試範例

```python
# src/test/integration/test_gemini_integration.py
import pytest
from PIL import Image
import io

@pytest.mark.asyncio
async def test_portrait_generation():
    """測試形象照生成"""
    # 準備測試圖片
    test_image = Image.new('RGB', (512, 512), color='white')

    # 初始化生成器
    generator = PortraitGenerator(gemini_client)

    # 生成形象照
    result = await generator.generate_portrait(
        test_image,
        style="professional"
    )

    # 驗證結果
    assert result is not None
    assert isinstance(result, Image.Image)
    assert result.size == (1024, 1024)

@pytest.mark.asyncio
async def test_batch_processing():
    """測試批次處理"""
    # 準備多張測試圖片
    images = [
        (Image.new('RGB', (512, 512), color='white'), "professional"),
        (Image.new('RGB', (512, 512), color='gray'), "korean"),
        (Image.new('RGB', (512, 512), color='black'), "creative")
    ]

    # 初始化批次處理器
    processor = BatchPortraitProcessor(generator)

    # 處理批次
    results = await processor.process_batch(images)

    # 驗證結果
    assert len(results) == 3
    for result in results:
        assert isinstance(result, Image.Image)
```

## 📚 參考資源

- [Gemini API 官方文件](https://ai.google.dev/docs)
- [Google AI Studio](https://makersuite.google.com/)
- [Gemini 模型能力](https://ai.google.dev/models/gemini)
- [最佳實踐指南](https://ai.google.dev/gemini-api/docs/best-practices)