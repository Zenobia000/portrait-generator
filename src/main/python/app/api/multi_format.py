"""
Multi-format and multi-size output endpoints for portraits
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks, status, Query
from fastapi.responses import FileResponse, StreamingResponse
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import io
import zipfile
import uuid
import json
import numpy as np
from enum import Enum

from app.core.config import settings
from app.core.logging import logger
from app.models.schemas import StyleType

router = APIRouter(prefix="/multi-format")

class OutputFormat(str, Enum):
    """Supported output formats"""
    ID_PHOTO_1_INCH = "id_photo_1_inch"      # 25mm × 35mm (295×413 pixels at 300 DPI)
    ID_PHOTO_2_INCH = "id_photo_2_inch"      # 35mm × 45mm (413×531 pixels at 300 DPI)
    INSTAGRAM_SQUARE = "instagram_square"     # 1080×1080 pixels
    FACEBOOK_PROFILE = "facebook_profile"     # 180×180 pixels (圓形)
    LINKEDIN_PROFILE = "linkedin_profile"     # 400×400 pixels
    TWITTER_HEADER = "twitter_header"         # 1500×500 pixels
    WHATSAPP_PROFILE = "whatsapp_profile"     # 640×640 pixels
    CUSTOM = "custom"

# 預設尺寸配置 (width, height, dpi, crop_style)
FORMAT_SPECS = {
    OutputFormat.ID_PHOTO_1_INCH: (295, 413, 300, "rectangle"),
    OutputFormat.ID_PHOTO_2_INCH: (413, 531, 300, "rectangle"),
    OutputFormat.INSTAGRAM_SQUARE: (1080, 1080, 72, "square"),
    OutputFormat.FACEBOOK_PROFILE: (180, 180, 72, "circle"),
    OutputFormat.LINKEDIN_PROFILE: (400, 400, 72, "square"),
    OutputFormat.TWITTER_HEADER: (1500, 500, 72, "banner"),
    OutputFormat.WHATSAPP_PROFILE: (640, 640, 72, "square"),
}

class SmartCropper:
    """智能裁切工具，基於人臉檢測進行最佳裁切"""

    def __init__(self):
        self.face_cascade = None
        try:
            import cv2
            self.cv2 = cv2
            self.face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )
            self.has_opencv = True
        except ImportError:
            self.has_opencv = False
            logger.warning("OpenCV not available, using basic cropping")

    def detect_face_region(self, image: Image.Image) -> Tuple[int, int, int, int]:
        """
        檢測人臉區域
        Returns: (left, top, right, bottom)
        """
        if not self.has_opencv or self.face_cascade is None:
            # 基礎裁切：假設人臉在中上部
            w, h = image.size
            return (w//4, 0, 3*w//4, 3*h//4)

        # 轉換為 OpenCV 格式
        img_array = np.array(image)
        if len(img_array.shape) == 3:
            gray = self.cv2.cvtColor(img_array, self.cv2.COLOR_RGB2GRAY)
        else:
            gray = img_array

        # 人臉檢測
        faces = self.face_cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
        )

        if len(faces) > 0:
            # 取最大的人臉
            largest_face = max(faces, key=lambda f: f[2] * f[3])
            x, y, w, h = largest_face

            # 擴展區域包含頭肩部
            margin_x = w * 0.3  # 左右邊距
            margin_y_top = h * 0.4  # 上邊距 (包含頭頂)
            margin_y_bottom = h * 0.8  # 下邊距 (包含肩膀)

            left = max(0, int(x - margin_x))
            top = max(0, int(y - margin_y_top))
            right = min(image.size[0], int(x + w + margin_x))
            bottom = min(image.size[1], int(y + h + margin_y_bottom))

            return (left, top, right, bottom)

        # 如果沒有檢測到人臉，使用默認裁切
        w, h = image.size
        return (w//6, 0, 5*w//6, 4*h//5)

    def smart_crop(
        self,
        image: Image.Image,
        target_size: Tuple[int, int],
        crop_style: str = "rectangle"
    ) -> Image.Image:
        """
        智能裁切圖片到目標尺寸

        Args:
            image: 原始圖片
            target_size: 目標尺寸 (width, height)
            crop_style: 裁切樣式 (rectangle, square, circle, banner)
        """
        # 檢測人臉區域
        face_region = self.detect_face_region(image)
        face_left, face_top, face_right, face_bottom = face_region

        target_width, target_height = target_size
        target_ratio = target_width / target_height

        if crop_style == "square" or crop_style == "circle":
            # 正方形：以人臉為中心，確保人臉在框內
            face_center_x = (face_left + face_right) // 2
            face_center_y = (face_top + face_bottom) // 2

            # 計算正方形邊長
            face_width = face_right - face_left
            face_height = face_bottom - face_top
            square_size = max(face_width * 1.6, face_height * 1.8)  # 給人臉留足夠空間

            # 確保不超出圖片邊界
            half_size = int(square_size // 2)
            left = max(0, face_center_x - half_size)
            top = max(0, face_center_y - half_size)
            right = min(image.size[0], face_center_x + half_size)
            bottom = min(image.size[1], face_center_y + half_size)

            # 調整為真正的正方形
            size = min(right - left, bottom - top)
            right = left + size
            bottom = top + size

        elif crop_style == "banner":
            # 橫幅：保持人臉在適當位置
            img_width, img_height = image.size

            # 計算橫幅高度對應的裁切區域
            crop_height = int(img_width / target_ratio)

            # 確保人臉在裁切區域內
            face_center_y = (face_top + face_bottom) // 2
            ideal_top = max(0, face_center_y - crop_height // 3)  # 人臉偏上

            left, top = 0, ideal_top
            right, bottom = img_width, min(img_height, ideal_top + crop_height)

        else:  # rectangle
            # 證件照風格：人臉居中偏上
            face_center_x = (face_left + face_right) // 2
            face_center_y = (face_top + face_bottom) // 2

            # 根據目標比例計算裁切區域
            img_width, img_height = image.size

            # 先嘗試以圖片寬度為基準
            crop_height = int(img_width / target_ratio)

            if crop_height <= img_height:
                # 以寬度為基準
                left, right = 0, img_width
                # 人臉應該在上1/3位置
                ideal_top = face_center_y - crop_height // 3
                top = max(0, ideal_top)
                bottom = min(img_height, top + crop_height)
            else:
                # 以高度為基準
                crop_width = int(img_height * target_ratio)
                top, bottom = 0, img_height
                # 人臉居中
                ideal_left = face_center_x - crop_width // 2
                left = max(0, ideal_left)
                right = min(img_width, left + crop_width)

        # 執行裁切
        cropped = image.crop((left, top, right, bottom))

        # 調整到目標尺寸
        resized = cropped.resize((target_width, target_height), Image.Resampling.LANCZOS)

        # 如果是圓形，添加圓形遮罩
        if crop_style == "circle":
            resized = self._apply_circle_mask(resized)

        return resized

    def _apply_circle_mask(self, image: Image.Image) -> Image.Image:
        """為圖片添加圓形遮罩"""
        # 創建圓形遮罩
        mask = Image.new('L', image.size, 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse((0, 0) + image.size, fill=255)

        # 創建透明背景
        output = Image.new('RGBA', image.size, (0, 0, 0, 0))
        output.paste(image, (0, 0))
        output.putalpha(mask)

        return output

cropper = SmartCropper()

@router.post("/{image_id}/generate-formats")
async def generate_multiple_formats(
    image_id: str,
    formats: List[OutputFormat] = Query(..., description="Output formats to generate"),
    style: StyleType = Query(StyleType.PROFESSIONAL, description="Portrait style"),
    background_tasks: BackgroundTasks = None
) -> Dict[str, Any]:
    """
    為單張圖片生成多種格式輸出

    支援的格式：
    - id_photo_1_inch: 1吋證件照
    - id_photo_2_inch: 2吋證件照
    - instagram_square: IG正方形
    - facebook_profile: FB圓形頭像
    - linkedin_profile: LinkedIn頭像
    - twitter_header: Twitter封面
    - whatsapp_profile: WhatsApp頭像
    """

    # 查找原始圖片
    source_path = None
    for ext in ["jpg", "jpeg", "png", "webp"]:
        potential_path = Path(settings.UPLOAD_PATH) / f"{image_id}.{ext}"
        if potential_path.exists():
            source_path = potential_path
            break

    if not source_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Source image not found"
        )

    try:
        # 載入原始圖片
        source_image = Image.open(source_path)

        # 轉換為RGB模式
        if source_image.mode != 'RGB':
            source_image = source_image.convert('RGB')

        results = {}
        batch_id = str(uuid.uuid4())

        # 為每種格式生成圖片
        for format_type in formats:
            if format_type not in FORMAT_SPECS:
                logger.warning(f"Unsupported format: {format_type}")
                continue

            width, height, dpi, crop_style = FORMAT_SPECS[format_type]

            # 智能裁切
            formatted_image = cropper.smart_crop(
                source_image,
                (width, height),
                crop_style
            )

            # 生成輸出檔案名
            output_filename = f"{batch_id}_{format_type.value}.jpg"
            if crop_style == "circle":
                output_filename = f"{batch_id}_{format_type.value}.png"  # 圓形需要透明背景

            output_path = Path(settings.OUTPUT_PATH) / output_filename

            # 保存圖片
            if crop_style == "circle":
                formatted_image.save(output_path, "PNG", optimize=True)
            else:
                formatted_image.save(output_path, "JPEG", quality=95, dpi=(dpi, dpi))

            # 記錄結果
            results[format_type.value] = {
                "filename": output_filename,
                "size": f"{width}×{height}",
                "dpi": dpi,
                "crop_style": crop_style,
                "url": f"/api/v1/multi-format/download/{output_filename}",
                "file_size": output_path.stat().st_size
            }

            logger.info(f"Generated {format_type.value}: {output_filename}")

        # 生成批次下載ZIP
        zip_filename = f"portraits_{batch_id}.zip"
        zip_path = Path(settings.OUTPUT_PATH) / zip_filename

        with zipfile.ZipFile(zip_path, 'w') as zipf:
            for format_info in results.values():
                file_path = Path(settings.OUTPUT_PATH) / format_info["filename"]
                zipf.write(file_path, format_info["filename"])

        return {
            "success": True,
            "batch_id": batch_id,
            "generated_count": len(results),
            "formats": results,
            "zip_download": f"/api/v1/multi-format/download/{zip_filename}",
            "zip_size": zip_path.stat().st_size,
            "created_at": datetime.now().isoformat()
        }

    except Exception as e:
        logger.error(f"Multi-format generation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Generation failed: {str(e)}"
        )

@router.get("/download/{filename}")
async def download_formatted_image(filename: str):
    """下載格式化後的圖片或ZIP檔案"""

    file_path = Path(settings.OUTPUT_PATH) / filename

    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )

    # 確定媒體類型
    if filename.endswith('.zip'):
        media_type = "application/zip"
    elif filename.endswith('.png'):
        media_type = "image/png"
    else:
        media_type = "image/jpeg"

    return FileResponse(
        path=str(file_path),
        media_type=media_type,
        filename=filename,
        headers={
            "Cache-Control": "public, max-age=3600",
            "Access-Control-Allow-Origin": "*"
        }
    )

@router.post("/{image_id}/smart-crop")
async def smart_crop_preview(
    image_id: str,
    format_type: OutputFormat,
    preview_only: bool = Query(True, description="Only return preview, don't save")
) -> Dict[str, Any]:
    """
    智能裁切預覽

    讓用戶預覽智能裁切效果，決定是否滿意
    """

    # 查找原始圖片
    source_path = None
    for ext in ["jpg", "jpeg", "png", "webp"]:
        potential_path = Path(settings.UPLOAD_PATH) / f"{image_id}.{ext}"
        if potential_path.exists():
            source_path = potential_path
            break

    if not source_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Source image not found"
        )

    try:
        source_image = Image.open(source_path)

        if format_type not in FORMAT_SPECS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported format: {format_type}"
            )

        width, height, dpi, crop_style = FORMAT_SPECS[format_type]

        # 檢測人臉區域
        face_region = cropper.detect_face_region(source_image)

        # 生成預覽
        preview_image = cropper.smart_crop(source_image, (width, height), crop_style)

        if not preview_only:
            # 保存裁切結果
            preview_filename = f"preview_{image_id}_{format_type.value}.jpg"
            preview_path = Path(settings.OUTPUT_PATH) / preview_filename
            preview_image.save(preview_path, "JPEG", quality=95)
            download_url = f"/api/v1/multi-format/download/{preview_filename}"
        else:
            download_url = None

        return {
            "success": True,
            "format": format_type.value,
            "target_size": f"{width}×{height}",
            "crop_style": crop_style,
            "face_detected": True,  # TODO: 實際檢測結果
            "face_region": face_region,
            "preview_url": download_url,
            "recommendations": [
                "人臉位置已自動調整到最佳位置",
                f"適用於{format_type.value.replace('_', ' ').title()}使用場景"
            ]
        }

    except Exception as e:
        logger.error(f"Smart crop preview failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Preview generation failed: {str(e)}"
        )

@router.get("/formats")
async def list_supported_formats() -> Dict[str, Any]:
    """列出所有支援的輸出格式"""

    formats_info = {}

    for format_type, (width, height, dpi, crop_style) in FORMAT_SPECS.items():
        formats_info[format_type.value] = {
            "display_name": format_type.value.replace('_', ' ').title(),
            "size": f"{width}×{height}",
            "dpi": dpi,
            "crop_style": crop_style,
            "use_cases": _get_use_cases(format_type),
            "aspect_ratio": round(width / height, 2)
        }

    return {
        "supported_formats": formats_info,
        "total_formats": len(formats_info),
        "features": [
            "智能人臉檢測與裁切",
            "多種社交平台規格",
            "證件照標準尺寸",
            "批次格式輸出",
            "ZIP打包下載"
        ]
    }

def _get_use_cases(format_type: OutputFormat) -> List[str]:
    """獲取格式的使用場景"""
    use_cases = {
        OutputFormat.ID_PHOTO_1_INCH: ["身分證", "學生證", "會員卡"],
        OutputFormat.ID_PHOTO_2_INCH: ["護照", "簽證", "履歷"],
        OutputFormat.INSTAGRAM_SQUARE: ["Instagram貼文", "IG限時動態"],
        OutputFormat.FACEBOOK_PROFILE: ["Facebook頭像", "社交平台頭像"],
        OutputFormat.LINKEDIN_PROFILE: ["LinkedIn個人檔案", "專業社群"],
        OutputFormat.TWITTER_HEADER: ["Twitter封面", "社群媒體橫幅"],
        OutputFormat.WHATSAPP_PROFILE: ["WhatsApp頭像", "即時通訊"],
    }
    return use_cases.get(format_type, ["通用"])

@router.delete("/batch/{batch_id}")
async def delete_batch(batch_id: str) -> Dict[str, Any]:
    """刪除批次生成的所有檔案"""

    output_dir = Path(settings.OUTPUT_PATH)
    deleted_files = []

    # 查找所有相關檔案
    for file_path in output_dir.glob(f"{batch_id}_*"):
        if file_path.is_file():
            file_path.unlink()
            deleted_files.append(file_path.name)

    # 也刪除ZIP檔案
    zip_path = output_dir / f"portraits_{batch_id}.zip"
    if zip_path.exists():
        zip_path.unlink()
        deleted_files.append(zip_path.name)

    return {
        "success": True,
        "batch_id": batch_id,
        "deleted_files": deleted_files,
        "deleted_count": len(deleted_files)
    }