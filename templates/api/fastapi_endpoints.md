# 🚀 FastAPI 端點模板

## 📋 API 架構總覽

```
/api/v1/
├── /auth/          # 身份驗證
├── /images/        # 圖片處理
├── /generation/    # AI 生成
├── /styles/        # 風格管理
├── /users/         # 使用者管理
└── /health/        # 健康檢查
```

## 🔧 基礎設定

### FastAPI 應用程式初始化
```python
# src/main/python/api/main.py
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import uvicorn
from datetime import datetime

# 生命週期管理
@asynccontextmanager
async def lifespan(app: FastAPI):
    """應用程式生命週期管理"""
    # 啟動時執行
    print(f"🚀 Starting Portrait Generator API at {datetime.now()}")
    # 初始化資料庫連線、快取等
    yield
    # 關閉時執行
    print(f"🛑 Shutting down Portrait Generator API at {datetime.now()}")
    # 清理資源

app = FastAPI(
    title="Portrait Generator API",
    description="韓國拍貼機風格的 AI 形象照生成器",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# CORS 設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 信任主機中間件
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "yourdomain.com"]
)

# 全域錯誤處理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "type": type(exc).__name__,
            "message": str(exc)
        }
    )
```

## 📸 圖片上傳端點

```python
# src/main/python/api/routers/images.py
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import StreamingResponse
from typing import Optional, List
from PIL import Image
import io
import hashlib
from datetime import datetime

router = APIRouter(prefix="/api/v1/images", tags=["images"])

# 設定限制
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
MIN_IMAGE_SIZE = (512, 512)
MAX_IMAGE_SIZE = (4096, 4096)

@router.post("/upload", response_model=dict)
async def upload_image(
    file: UploadFile = File(...),
    user_id: Optional[str] = None
):
    """
    上傳圖片並進行預處理

    - 檔案格式驗證
    - 檔案大小檢查
    - 圖片尺寸驗證
    - 生成圖片 hash
    """
    # 檢查檔案格式
    file_extension = file.filename.split(".")[-1].lower()
    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"不支援的檔案格式。請上傳 {', '.join(ALLOWED_EXTENSIONS)} 格式的圖片"
        )

    # 讀取檔案內容
    contents = await file.read()

    # 檢查檔案大小
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"檔案太大。最大允許 {MAX_FILE_SIZE / 1024 / 1024}MB"
        )

    # 開啟圖片並驗證
    try:
        image = Image.open(io.BytesIO(contents))

        # 檢查圖片尺寸
        if image.size[0] < MIN_IMAGE_SIZE[0] or image.size[1] < MIN_IMAGE_SIZE[1]:
            raise HTTPException(
                status_code=400,
                detail=f"圖片太小。最小尺寸為 {MIN_IMAGE_SIZE[0]}x{MIN_IMAGE_SIZE[1]}"
            )

        if image.size[0] > MAX_IMAGE_SIZE[0] or image.size[1] > MAX_IMAGE_SIZE[1]:
            raise HTTPException(
                status_code=400,
                detail=f"圖片太大。最大尺寸為 {MAX_IMAGE_SIZE[0]}x{MAX_IMAGE_SIZE[1]}"
            )

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"無法處理圖片: {str(e)}"
        )

    # 生成圖片 hash
    image_hash = hashlib.sha256(contents).hexdigest()

    # 儲存圖片資訊（實際應儲存到資料庫和物件儲存）
    image_info = {
        "id": image_hash[:12],
        "hash": image_hash,
        "filename": file.filename,
        "size": len(contents),
        "dimensions": image.size,
        "format": image.format,
        "uploaded_at": datetime.now().isoformat(),
        "user_id": user_id
    }

    return {
        "success": True,
        "message": "圖片上傳成功",
        "data": image_info
    }

@router.get("/{image_id}")
async def get_image(image_id: str):
    """取得圖片"""
    # TODO: 從儲存中取得圖片
    pass

@router.delete("/{image_id}")
async def delete_image(image_id: str):
    """刪除圖片"""
    # TODO: 刪除圖片
    pass
```

## 🎨 AI 生成端點

```python
# src/main/python/api/routers/generation.py
from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from pydantic import BaseModel, Field
from typing import Optional, Literal, List
from uuid import uuid4
import asyncio

router = APIRouter(prefix="/api/v1/generation", tags=["generation"])

class GenerationRequest(BaseModel):
    """生成請求模型"""
    image_id: str = Field(..., description="上傳圖片的 ID")
    style: Literal["professional", "korean", "creative", "casual"] = Field(
        "professional",
        description="生成風格"
    )
    enhancement_level: float = Field(
        0.7,
        ge=0.0,
        le=1.0,
        description="增強程度 (0-1)"
    )
    background: Optional[str] = Field(None, description="背景選擇")
    custom_prompt: Optional[str] = Field(None, description="自訂提示詞")

class GenerationResponse(BaseModel):
    """生成回應模型"""
    task_id: str
    status: Literal["pending", "processing", "completed", "failed"]
    message: str
    estimated_time: int  # 秒

# 任務儲存（實際應使用資料庫）
generation_tasks = {}

@router.post("/generate", response_model=GenerationResponse)
async def generate_portrait(
    request: GenerationRequest,
    background_tasks: BackgroundTasks
):
    """
    開始生成專業形象照

    這是一個異步端點，會立即返回任務 ID，
    實際生成在背景執行。
    """
    # 生成任務 ID
    task_id = str(uuid4())

    # 初始化任務狀態
    generation_tasks[task_id] = {
        "status": "pending",
        "created_at": datetime.now(),
        "request": request.dict(),
        "result": None,
        "error": None
    }

    # 加入背景任務
    background_tasks.add_task(
        process_generation,
        task_id,
        request
    )

    return GenerationResponse(
        task_id=task_id,
        status="pending",
        message="生成任務已建立",
        estimated_time=8  # 預估8秒
    )

async def process_generation(task_id: str, request: GenerationRequest):
    """背景處理生成任務"""
    try:
        # 更新狀態為處理中
        generation_tasks[task_id]["status"] = "processing"

        # TODO: 實際呼叫 Gemini API 進行生成
        await asyncio.sleep(5)  # 模擬生成時間

        # 更新完成狀態
        generation_tasks[task_id]["status"] = "completed"
        generation_tasks[task_id]["result"] = {
            "generated_image_id": str(uuid4()),
            "url": f"/api/v1/images/{uuid4()}"
        }

    except Exception as e:
        generation_tasks[task_id]["status"] = "failed"
        generation_tasks[task_id]["error"] = str(e)

@router.get("/status/{task_id}")
async def get_generation_status(task_id: str):
    """查詢生成任務狀態"""
    if task_id not in generation_tasks:
        raise HTTPException(
            status_code=404,
            detail="任務不存在"
        )

    task = generation_tasks[task_id]
    return {
        "task_id": task_id,
        "status": task["status"],
        "result": task.get("result"),
        "error": task.get("error")
    }

@router.post("/regenerate/{task_id}")
async def regenerate_portrait(
    task_id: str,
    background_tasks: BackgroundTasks
):
    """重新生成"""
    if task_id not in generation_tasks:
        raise HTTPException(
            status_code=404,
            detail="原始任務不存在"
        )

    original_request = generation_tasks[task_id]["request"]
    new_request = GenerationRequest(**original_request)

    return await generate_portrait(new_request, background_tasks)
```

## 🎭 風格管理端點

```python
# src/main/python/api/routers/styles.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter(prefix="/api/v1/styles", tags=["styles"])

class Style(BaseModel):
    """風格模型"""
    id: str
    name: str
    description: str
    preview_url: str
    emoji: str
    prompt_template: str
    is_premium: bool = False
    order: int = 0

# 預設風格
DEFAULT_STYLES = [
    Style(
        id="professional",
        name="商務專業",
        description="正式、可靠、專業的企業形象",
        preview_url="/assets/styles/professional.jpg",
        emoji="💼",
        prompt_template="Professional business portrait...",
        is_premium=False,
        order=1
    ),
    Style(
        id="korean",
        name="韓式證件",
        description="清新自然的韓國證件照風格",
        preview_url="/assets/styles/korean.jpg",
        emoji="🌸",
        prompt_template="Korean ID photo style...",
        is_premium=False,
        order=2
    ),
    Style(
        id="creative",
        name="創意活潑",
        description="展現個性的創意形象照",
        preview_url="/assets/styles/creative.jpg",
        emoji="🎨",
        prompt_template="Creative professional portrait...",
        is_premium=True,
        order=3
    ),
    Style(
        id="casual",
        name="休閒日常",
        description="輕鬆自然的日常形象",
        preview_url="/assets/styles/casual.jpg",
        emoji="☕",
        prompt_template="Casual professional look...",
        is_premium=False,
        order=4
    )
]

@router.get("/", response_model=List[Style])
async def get_all_styles(
    include_premium: bool = True
):
    """取得所有可用風格"""
    styles = DEFAULT_STYLES
    if not include_premium:
        styles = [s for s in styles if not s.is_premium]

    return sorted(styles, key=lambda x: x.order)

@router.get("/{style_id}", response_model=Style)
async def get_style(style_id: str):
    """取得特定風格詳情"""
    style = next((s for s in DEFAULT_STYLES if s.id == style_id), None)
    if not style:
        raise HTTPException(
            status_code=404,
            detail=f"風格 {style_id} 不存在"
        )
    return style

@router.get("/{style_id}/examples")
async def get_style_examples(
    style_id: str,
    limit: int = 6
):
    """取得風格範例"""
    # TODO: 從資料庫取得實際範例
    return {
        "style_id": style_id,
        "examples": [
            {
                "id": f"example_{i}",
                "before_url": f"/examples/{style_id}/before_{i}.jpg",
                "after_url": f"/examples/{style_id}/after_{i}.jpg"
            }
            for i in range(limit)
        ]
    }
```

## 👤 使用者管理端點

```python
# src/main/python/api/routers/users.py
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime, timedelta
import jwt

router = APIRouter(prefix="/api/v1/users", tags=["users"])
security = HTTPBearer()

class UserCreate(BaseModel):
    """使用者註冊模型"""
    email: EmailStr
    name: str
    password: str

class UserLogin(BaseModel):
    """使用者登入模型"""
    email: EmailStr
    password: str

class UserProfile(BaseModel):
    """使用者檔案模型"""
    id: str
    email: EmailStr
    name: str
    created_at: datetime
    generation_count: int = 0
    is_premium: bool = False

@router.post("/register", response_model=dict)
async def register_user(user: UserCreate):
    """註冊新使用者"""
    # TODO: 實際實作使用者註冊
    return {
        "success": True,
        "message": "註冊成功",
        "user_id": "new_user_id"
    }

@router.post("/login", response_model=dict)
async def login_user(credentials: UserLogin):
    """使用者登入"""
    # TODO: 驗證使用者憑證
    # 生成 JWT token
    token_data = {
        "user_id": "user_123",
        "email": credentials.email,
        "exp": datetime.utcnow() + timedelta(hours=24)
    }

    token = jwt.encode(
        token_data,
        "SECRET_KEY",  # 應從環境變數讀取
        algorithm="HS256"
    )

    return {
        "success": True,
        "token": token,
        "user": {
            "id": "user_123",
            "email": credentials.email,
            "name": "User Name"
        }
    }

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> str:
    """從 token 取得當前使用者"""
    token = credentials.credentials
    try:
        payload = jwt.decode(
            token,
            "SECRET_KEY",
            algorithms=["HS256"]
        )
        return payload["user_id"]
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication credentials"
        )

@router.get("/profile", response_model=UserProfile)
async def get_user_profile(
    user_id: str = Depends(get_current_user)
):
    """取得使用者檔案"""
    # TODO: 從資料庫取得使用者資料
    return UserProfile(
        id=user_id,
        email="user@example.com",
        name="User Name",
        created_at=datetime.now(),
        generation_count=42,
        is_premium=False
    )

@router.get("/history")
async def get_user_history(
    user_id: str = Depends(get_current_user),
    skip: int = 0,
    limit: int = 10
):
    """取得使用者生成歷史"""
    # TODO: 從資料庫取得歷史記錄
    return {
        "total": 42,
        "items": [
            {
                "id": f"gen_{i}",
                "created_at": datetime.now() - timedelta(days=i),
                "style": "professional",
                "image_url": f"/api/v1/images/gen_{i}"
            }
            for i in range(skip, min(skip + limit, 42))
        ]
    }
```

## 🏥 健康檢查端點

```python
# src/main/python/api/routers/health.py
from fastapi import APIRouter
from datetime import datetime
import psutil
import platform

router = APIRouter(prefix="/api/v1/health", tags=["health"])

@router.get("/")
async def health_check():
    """基本健康檢查"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Portrait Generator API",
        "version": "1.0.0"
    }

@router.get("/detailed")
async def detailed_health_check():
    """詳細健康檢查"""
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("/")

    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "system": {
            "platform": platform.system(),
            "python_version": platform.python_version()
        },
        "resources": {
            "cpu": {
                "usage_percent": cpu_percent,
                "cores": psutil.cpu_count()
            },
            "memory": {
                "total_gb": round(memory.total / (1024**3), 2),
                "used_gb": round(memory.used / (1024**3), 2),
                "percent": memory.percent
            },
            "disk": {
                "total_gb": round(disk.total / (1024**3), 2),
                "used_gb": round(disk.used / (1024**3), 2),
                "percent": disk.percent
            }
        },
        "services": {
            "database": "connected",  # TODO: 實際檢查
            "redis": "connected",      # TODO: 實際檢查
            "gemini_api": "available"  # TODO: 實際檢查
        }
    }

@router.get("/ready")
async def readiness_check():
    """就緒檢查"""
    # 檢查所有必要的服務是否就緒
    checks = {
        "database": await check_database(),
        "cache": await check_cache(),
        "gemini_api": await check_gemini_api()
    }

    all_ready = all(checks.values())

    return {
        "ready": all_ready,
        "checks": checks,
        "timestamp": datetime.now().isoformat()
    }

async def check_database() -> bool:
    """檢查資料庫連線"""
    # TODO: 實際檢查資料庫
    return True

async def check_cache() -> bool:
    """檢查快取服務"""
    # TODO: 實際檢查 Redis
    return True

async def check_gemini_api() -> bool:
    """檢查 Gemini API 可用性"""
    # TODO: 實際檢查 API
    return True
```

## 🔌 WebSocket 端點

```python
# src/main/python/api/routers/websocket.py
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, Set
import json
import asyncio

router = APIRouter(prefix="/api/v1/ws", tags=["websocket"])

# 連線管理器
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.user_connections: Dict[str, Set[str]] = {}

    async def connect(self, websocket: WebSocket, client_id: str, user_id: str = None):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        if user_id:
            if user_id not in self.user_connections:
                self.user_connections[user_id] = set()
            self.user_connections[user_id].add(client_id)

    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
        # 從使用者連線中移除
        for user_id, connections in self.user_connections.items():
            if client_id in connections:
                connections.remove(client_id)

    async def send_personal_message(self, message: dict, client_id: str):
        if client_id in self.active_connections:
            websocket = self.active_connections[client_id]
            await websocket.send_json(message)

    async def broadcast_to_user(self, message: dict, user_id: str):
        if user_id in self.user_connections:
            for client_id in self.user_connections[user_id]:
                await self.send_personal_message(message, client_id)

manager = ConnectionManager()

@router.websocket("/generation/{client_id}")
async def generation_updates(websocket: WebSocket, client_id: str):
    """
    WebSocket 連線用於即時生成更新

    客戶端可以透過此連線接收：
    - 生成進度更新
    - 生成完成通知
    - 錯誤訊息
    """
    await manager.connect(websocket, client_id)

    try:
        while True:
            # 接收客戶端訊息
            data = await websocket.receive_json()

            # 處理不同類型的訊息
            if data["type"] == "subscribe":
                # 訂閱特定任務的更新
                task_id = data["task_id"]
                await subscribe_to_task(client_id, task_id)

            elif data["type"] == "ping":
                # 心跳檢測
                await manager.send_personal_message(
                    {"type": "pong", "timestamp": datetime.now().isoformat()},
                    client_id
                )

    except WebSocketDisconnect:
        manager.disconnect(client_id)
        print(f"Client {client_id} disconnected")

async def subscribe_to_task(client_id: str, task_id: str):
    """訂閱任務更新"""
    # 模擬生成過程的進度更新
    stages = [
        {"stage": "preprocessing", "progress": 20, "message": "預處理圖片中..."},
        {"stage": "analyzing", "progress": 40, "message": "分析臉部特徵..."},
        {"stage": "generating", "progress": 60, "message": "AI 生成中..."},
        {"stage": "enhancing", "progress": 80, "message": "優化圖片品質..."},
        {"stage": "completed", "progress": 100, "message": "生成完成！"}
    ]

    for stage in stages:
        await asyncio.sleep(2)  # 模擬處理時間
        await manager.send_personal_message(
            {
                "type": "progress",
                "task_id": task_id,
                **stage
            },
            client_id
        )
```

## 📊 分析端點

```python
# src/main/python/api/routers/analytics.py
from fastapi import APIRouter, Depends
from typing import List, Dict
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])

@router.get("/statistics")
async def get_statistics(
    days: int = 7,
    user_id: Optional[str] = None
):
    """取得使用統計"""
    # TODO: 從資料庫取得實際數據
    return {
        "period": f"Last {days} days",
        "total_generations": 1234,
        "unique_users": 89,
        "popular_styles": [
            {"style": "professional", "count": 456},
            {"style": "korean", "count": 389},
            {"style": "creative", "count": 234},
            {"style": "casual", "count": 155}
        ],
        "average_processing_time": 7.3,  # 秒
        "success_rate": 98.5  # 百分比
    }

@router.get("/trends")
async def get_trends(days: int = 30):
    """取得使用趨勢"""
    trends = []
    for i in range(days):
        date = datetime.now() - timedelta(days=i)
        trends.append({
            "date": date.date().isoformat(),
            "generations": 40 + (i % 10) * 5,
            "users": 10 + (i % 5) * 2
        })
    return trends
```

## 🚀 啟動設定

```python
# src/main/python/api/run.py
import uvicorn
from api.main import app

if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=True,  # 開發模式自動重載
        log_level="info",
        access_log=True
    )
```

## 📝 環境變數設定

```env
# .env
# API 設定
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4

# 安全設定
SECRET_KEY=your-super-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# Gemini API
GEMINI_API_KEY=your-gemini-api-key

# 資料庫
DATABASE_URL=postgresql://user:password@localhost/portrait_db

# Redis
REDIS_URL=redis://localhost:6379/0

# CORS
ALLOWED_ORIGINS=http://localhost:3000,https://yourdomain.com

# 檔案上傳
MAX_UPLOAD_SIZE=10485760  # 10MB
UPLOAD_PATH=/tmp/uploads

# 監控
SENTRY_DSN=your-sentry-dsn
LOG_LEVEL=INFO
```