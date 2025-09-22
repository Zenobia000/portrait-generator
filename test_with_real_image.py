"""
Test Backend with Real Image
使用實際圖片測試 API
"""

import requests
import json
from pathlib import Path

# API 基礎 URL
BASE_URL = "http://localhost:8000"
API_V1 = f"{BASE_URL}/api/v1"

def test_with_real_image():
    """使用 sunny.jpg 測試完整流程"""

    print("=" * 60)
    print("Testing with Real Image: sunny.jpg")
    print("=" * 60)

    # 1. 測試健康檢查
    print("\n[1/4] Health Check...")
    try:
        response = requests.get(f"{API_V1}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"[OK] Server is {data.get('status', 'unknown')}")
        else:
            print(f"[FAIL] Health check failed: {response.status_code}")
            return
    except Exception as e:
        print(f"[ERROR] Cannot connect to server: {e}")
        return

    # 2. 上傳真實圖片
    print("\n[2/4] Uploading sunny.jpg...")
    image_path = Path("sunny.jpg")

    if not image_path.exists():
        print(f"[ERROR] Image file not found: {image_path}")
        return

    try:
        with open(image_path, 'rb') as f:
            files = {'file': ('sunny.jpg', f, 'image/jpeg')}
            response = requests.post(f"{API_V1}/images/upload", files=files)

        if response.status_code == 200:
            data = response.json()
            image_id = data.get('image_id')
            print(f"[OK] Image uploaded successfully!")
            print(f"     Image ID: {image_id}")

            # 獲取圖片信息
            info_response = requests.get(f"{API_V1}/images/{image_id}/info")
            if info_response.status_code == 200:
                info = info_response.json()
                print(f"     Dimensions: {info.get('dimensions', 'unknown')}")
                print(f"     Format: {info.get('format', 'unknown')}")
                print(f"     Size: {info.get('size_kb', 0):.1f} KB")
        else:
            error_data = response.json()
            print(f"[FAIL] Upload failed: {error_data.get('detail', 'Unknown error')}")
            return None
    except Exception as e:
        print(f"[ERROR] Upload error: {e}")
        return None

    # 3. 測試不同風格的生成
    print("\n[3/4] Testing Generation with Different Styles...")
    styles = ["professional", "korean", "creative", "casual"]

    for style in styles:
        print(f"\n  Testing style: {style}")
        generation_data = {
            "image_id": image_id,
            "style": style,
            "enhancement_level": 0.8
        }

        try:
            response = requests.post(
                f"{API_V1}/generation/generate",
                json=generation_data
            )

            if response.status_code == 200:
                data = response.json()
                task_id = data.get('task_id')
                print(f"  [OK] Generation started")
                print(f"       Task ID: {task_id}")
                print(f"       Estimated time: {data.get('estimated_time', 'unknown')}s")

                # 檢查狀態
                import time
                time.sleep(1)

                status_response = requests.get(f"{API_V1}/generation/status/{task_id}")
                if status_response.status_code == 200:
                    status = status_response.json()
                    print(f"       Status: {status.get('status', 'unknown')}")
                    print(f"       Progress: {status.get('progress', 0)}%")
            else:
                print(f"  [FAIL] Generation failed: {response.status_code}")
        except Exception as e:
            print(f"  [ERROR] Generation error: {e}")

    # 4. 測試批次處理
    print("\n[4/4] Testing Batch Generation...")
    batch_data = {
        "image_ids": [image_id],
        "style": "korean",
        "enhancement_level": 0.9,
        "priority": "high"
    }

    try:
        response = requests.post(
            f"{API_V1}/generation/batch",
            json=batch_data
        )

        if response.status_code == 200:
            data = response.json()
            print(f"[OK] Batch generation started")
            print(f"     Batch ID: {data.get('batch_id')}")
            print(f"     Total images: {data.get('total_images')}")
        elif response.status_code == 404:
            print("[INFO] Batch endpoint not implemented yet")
        else:
            print(f"[FAIL] Batch generation failed: {response.status_code}")
    except Exception as e:
        print(f"[ERROR] Batch generation error: {e}")

    print("\n" + "=" * 60)
    print("Test completed successfully!")
    print("=" * 60)

if __name__ == "__main__":
    test_with_real_image()