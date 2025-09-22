"""
Simple Backend Test Script
使用基本的 Python 庫測試 API
"""

import requests
import json
from io import BytesIO
from PIL import Image, ImageDraw
import base64

# API 基礎 URL
BASE_URL = "http://localhost:8000"
API_V1 = f"{BASE_URL}/api/v1"

def create_test_image():
    """創建測試圖片"""
    # 創建一個簡單的測試圖片（白色背景加簡單圖形）
    img = Image.new('RGB', (512, 512), color='white')
    draw = ImageDraw.Draw(img)

    # 畫一個簡單的臉部圖形
    # 臉部輪廓（圓形）
    draw.ellipse([156, 100, 356, 350], outline='black', width=3, fill='#FFE0BD')
    # 眼睛
    draw.ellipse([190, 180, 230, 220], fill='black')
    draw.ellipse([282, 180, 322, 220], fill='black')
    # 鼻子
    draw.polygon([(256, 230), (246, 250), (266, 250)], outline='black', width=2)
    # 嘴巴
    draw.arc([226, 270, 286, 300], start=0, end=180, fill='black', width=3)

    # 保存到內存
    img_bytes = BytesIO()
    img.save(img_bytes, format='JPEG', quality=95)
    img_bytes.seek(0)

    return img_bytes

def test_health():
    """測試健康檢查"""
    print("\n[Health] Testing Health Check...")
    try:
        response = requests.get(f"{API_V1}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"[OK] Health Check: {data.get('status', 'unknown')}")
            print(f"   Version: {data.get('version', 'unknown')}")
            print(f"   Environment: {data.get('environment', 'unknown')}")
            return True
        else:
            print(f"[FAIL] Health Check Failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("[ERROR] Cannot connect to server. Is it running?")
        print("   Run: python src/main/python/run_server.py")
        return False
    except Exception as e:
        print(f"[ERROR] Health Check Error: {e}")
        return False

def test_styles():
    """測試風格端點"""
    print("\n[Styles] Testing Styles...")
    try:
        response = requests.get(f"{API_V1}/styles")
        if response.status_code == 200:
            data = response.json()
            styles = data.get('styles', [])
            print(f"[OK] Found {len(styles)} styles:")
            for style in styles:
                print(f"   - {style['name']} ({style['id']})")
            return True
        else:
            print(f"[FAIL] Styles API Failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"[ERROR] Styles Test Error: {e}")
        return False

def test_image_upload():
    """測試圖片上傳"""
    print("\n[Upload] Testing Image Upload...")
    try:
        # 創建測試圖片
        test_image = create_test_image()

        # 準備上傳
        files = {'file': ('test_portrait.jpg', test_image, 'image/jpeg')}

        # 上傳圖片
        response = requests.post(f"{API_V1}/images/upload", files=files)

        if response.status_code == 200:
            data = response.json()
            image_id = data.get('image_id')
            print(f"[OK] Image uploaded successfully!")
            print(f"   Image ID: {image_id}")

            # 獲取圖片信息
            info_response = requests.get(f"{API_V1}/images/{image_id}/info")
            if info_response.status_code == 200:
                info = info_response.json()
                print(f"   Dimensions: {info.get('dimensions', 'unknown')}")
                print(f"   Format: {info.get('format', 'unknown')}")

            return image_id
        else:
            error_data = response.json()
            print(f"[FAIL] Upload Failed: {error_data.get('detail', 'Unknown error')}")
            return None
    except Exception as e:
        print(f"[ERROR] Upload Test Error: {e}")
        return None

def test_generation(image_id):
    """測試圖片生成"""
    print("\n[Generation] Testing Portrait Generation...")

    if not image_id:
        print("[ERROR] No image ID available for testing")
        return False

    try:
        # 開始生成
        generation_data = {
            "image_id": image_id,
            "style": "professional",
            "enhancement_level": 0.7
        }

        response = requests.post(
            f"{API_V1}/generation/generate",
            json=generation_data
        )

        if response.status_code == 200:
            data = response.json()
            task_id = data.get('task_id')
            print(f"[OK] Generation started!")
            print(f"   Task ID: {task_id}")
            print(f"   Estimated time: {data.get('estimated_time', 'unknown')}s")

            # 檢查狀態
            import time
            time.sleep(2)

            status_response = requests.get(f"{API_V1}/generation/status/{task_id}")
            if status_response.status_code == 200:
                status = status_response.json()
                print(f"   Status: {status.get('status', 'unknown')}")
                print(f"   Progress: {status.get('progress', 0)}%")
                print(f"   Stage: {status.get('stage', 'unknown')}")

            return True
        else:
            print(f"[FAIL] Generation Failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"[ERROR] Generation Test Error: {e}")
        return False

def main():
    """主測試函數"""
    print("=" * 60)
    print("Portrait Generator Backend API Tests")
    print("=" * 60)

    # 測試服務器連接
    if not test_health():
        print("\n[WARNING] Please start the server first:")
        print("  cd src/main/python")
        print("  python run_server.py")
        return

    # 運行測試
    test_styles()
    image_id = test_image_upload()
    if image_id:
        test_generation(image_id)

    print("\n" + "=" * 60)
    print("[OK] Test completed!")
    print("=" * 60)

    print("\n[Notes]:")
    print("- Face detection requires 'face_recognition' package")
    print("- Gemini API integration requires API key in .env")
    print("- Check http://localhost:8000/api/docs for full API documentation")

if __name__ == "__main__":
    main()