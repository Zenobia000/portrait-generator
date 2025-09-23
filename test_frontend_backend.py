#!/usr/bin/env python3
"""
測試腳本：驗證前後端集成是否正常工作
"""

import requests
import time
import json
from pathlib import Path

# API 基礎 URL
API_BASE = "http://localhost:8001/api/v1"
FRONTEND_URL = "http://localhost:3000"

def test_backend_health():
    """測試後端健康狀態"""
    print("🔧 測試後端健康狀態...")
    try:
        response = requests.get(f"{API_BASE}/health")
        if response.status_code == 200:
            print("✅ 後端服務正常運行")
            return True
        else:
            print(f"❌ 後端健康檢查失敗: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 無法連接到後端: {e}")
        return False

def test_gemini_status():
    """測試 Gemini API 狀態"""
    print("🤖 測試 Gemini API 狀態...")
    try:
        response = requests.get(f"{API_BASE}/gemini/status")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Gemini API 狀態: {data['status']}")
            print(f"   模型: {data.get('model', 'unknown')}")
            print(f"   可用性: {data.get('api_available', False)}")
            return True
        else:
            print(f"❌ Gemini 狀態檢查失敗: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 無法檢查 Gemini 狀態: {e}")
        return False

def test_styles_endpoint():
    """測試風格端點"""
    print("🎨 測試風格端點...")
    try:
        response = requests.get(f"{API_BASE}/styles")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 風格端點正常，找到 {data['total']} 種風格")
            for style in data['styles']:
                print(f"   - {style['name']} ({style['id']})")
            return True
        else:
            print(f"❌ 風格端點失敗: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 無法獲取風格: {e}")
        return False

def test_image_upload():
    """測試圖片上傳"""
    print("📸 測試圖片上傳...")

    # 使用測試圖片
    test_image_path = Path("sunny.jpg")
    if not test_image_path.exists():
        print("❌ 測試圖片 sunny.jpg 不存在")
        return None

    try:
        with open(test_image_path, 'rb') as f:
            files = {'file': ('test.jpg', f, 'image/jpeg')}
            response = requests.post(f"{API_BASE}/images/upload", files=files)

        if response.status_code == 200:
            data = response.json()
            if data['success']:
                image_id = data['image_id']
                print(f"✅ 圖片上傳成功，ID: {image_id}")
                print(f"   人臉偵測: {data['image_info']['face_detected']}")
                print(f"   人臉數量: {data['image_info']['face_count']}")
                return image_id
            else:
                print(f"❌ 圖片上傳失敗: {data['message']}")
                return None
        else:
            print(f"❌ 圖片上傳失敗: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ 圖片上傳異常: {e}")
        return None

def test_generation(image_id):
    """測試圖片生成"""
    print("🎭 測試圖片生成...")

    if not image_id:
        print("❌ 沒有有效的圖片 ID")
        return None

    try:
        # 發起生成請求
        generation_request = {
            "image_id": image_id,
            "style": "korean",
            "enhancement_level": 0.8
        }

        response = requests.post(f"{API_BASE}/generation/generate", json=generation_request)

        if response.status_code == 200:
            data = response.json()
            task_id = data['task_id']
            print(f"✅ 生成任務創建成功，任務 ID: {task_id}")
            print(f"   預估時間: {data['estimated_time']} 秒")

            # 輪詢狀態
            print("⏳ 等待生成完成...")
            max_attempts = 30
            attempt = 0

            while attempt < max_attempts:
                time.sleep(2)
                attempt += 1

                status_response = requests.get(f"{API_BASE}/generation/status/{task_id}")
                if status_response.status_code == 200:
                    status_data = status_response.json()
                    progress = status_data['progress']
                    stage = status_data.get('stage', 'unknown')
                    status = status_data['status']

                    print(f"   進度: {progress}% - {stage}")

                    if status == 'completed':
                        result_url = status_data.get('result_url')
                        processing_time = status_data.get('processing_time', 0)
                        print(f"✅ 生成完成！處理時間: {processing_time:.1f} 秒")
                        print(f"   結果 URL: {result_url}")
                        return result_url
                    elif status == 'failed':
                        error_msg = status_data.get('error_message', 'Unknown error')
                        print(f"❌ 生成失敗: {error_msg}")
                        return None
                else:
                    print(f"❌ 狀態查詢失敗: {status_response.status_code}")
                    return None

            print("❌ 生成超時")
            return None

        else:
            print(f"❌ 生成請求失敗: {response.status_code}")
            return None

    except Exception as e:
        print(f"❌ 生成異常: {e}")
        return None

def test_result_download(result_url):
    """測試結果下載"""
    print("⬇️ 測試結果下載...")

    if not result_url:
        print("❌ 沒有有效的結果 URL")
        return False

    try:
        # 直接從後端下載
        if result_url.startswith('/api/v1'):
            full_url = f"http://localhost:8001{result_url}"
        else:
            full_url = result_url

        response = requests.get(full_url)

        if response.status_code == 200:
            content_type = response.headers.get('content-type', '')
            if 'image' in content_type:
                print(f"✅ 圖片下載成功，大小: {len(response.content)} bytes")
                print(f"   Content-Type: {content_type}")

                # 保存測試結果
                with open('test_result.jpg', 'wb') as f:
                    f.write(response.content)
                print("   已保存為 test_result.jpg")
                return True
            else:
                print(f"❌ 返回的不是圖片格式: {content_type}")
                return False
        else:
            print(f"❌ 下載失敗: {response.status_code}")
            return False

    except Exception as e:
        print(f"❌ 下載異常: {e}")
        return False

def test_frontend_accessibility():
    """測試前端可訪問性"""
    print("🌐 測試前端可訪問性...")

    try:
        response = requests.get(FRONTEND_URL, timeout=5)
        if response.status_code == 200:
            print("✅ 前端服務可訪問")
            return True
        else:
            print(f"❌ 前端訪問失敗: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 前端無法訪問: {e}")
        return False

def main():
    """主測試函數"""
    print("開始前後端集成測試")
    print("=" * 50)

    # 測試序列
    tests = [
        ("前端可訪問性", test_frontend_accessibility),
        ("後端健康狀態", test_backend_health),
        ("Gemini API 狀態", test_gemini_status),
        ("風格端點", test_styles_endpoint),
    ]

    # 執行基本測試
    all_passed = True
    for test_name, test_func in tests:
        result = test_func()
        if not result:
            all_passed = False
        print()

    if not all_passed:
        print("❌ 基本測試失敗，停止進一步測試")
        return

    # 測試完整流程
    print("測試完整生成流程")
    print("-" * 30)

    # 上傳圖片
    image_id = test_image_upload()
    print()

    # 生成圖片
    result_url = test_generation(image_id)
    print()

    # 下載結果
    test_result_download(result_url)
    print()

    print("=" * 50)
    if image_id and result_url:
        print("所有測試通過！前後端集成正常工作")
        print(f"你可以在瀏覽器中訪問: {FRONTEND_URL}")
    else:
        print("部分測試失敗，請檢查日誌")

if __name__ == "__main__":
    main()