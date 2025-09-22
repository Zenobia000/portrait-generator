"""
Backend API Testing Script
測試所有 API 端點功能
"""

import asyncio
import aiohttp
import json
from pathlib import Path
import base64
from PIL import Image
import io
import time

# API 基礎 URL
BASE_URL = "http://localhost:8000"
API_V1 = f"{BASE_URL}/api/v1"

# 測試結果
test_results = []

def print_test(name: str, passed: bool, details: str = ""):
    """打印測試結果"""
    status = "✅ PASS" if passed else "❌ FAIL"
    result = f"{status} - {name}"
    if details:
        result += f" - {details}"
    print(result)
    test_results.append({"test": name, "passed": passed, "details": details})

async def test_health_endpoints():
    """測試健康檢查端點"""
    print("\n🏥 Testing Health Endpoints...")

    async with aiohttp.ClientSession() as session:
        # Test basic health
        try:
            async with session.get(f"{API_V1}/health") as resp:
                data = await resp.json()
                print_test(
                    "GET /health",
                    resp.status == 200 and data.get("status") == "healthy",
                    f"Status: {resp.status}"
                )
        except Exception as e:
            print_test("GET /health", False, str(e))

        # Test detailed health
        try:
            async with session.get(f"{API_V1}/health/detailed") as resp:
                data = await resp.json()
                print_test(
                    "GET /health/detailed",
                    resp.status == 200 and "resources" in data,
                    f"CPU: {data.get('resources', {}).get('cpu', {}).get('usage_percent', 'N/A')}%"
                )
        except Exception as e:
            print_test("GET /health/detailed", False, str(e))

        # Test readiness
        try:
            async with session.get(f"{API_V1}/health/ready") as resp:
                data = await resp.json()
                print_test(
                    "GET /health/ready",
                    resp.status == 200 and "ready" in data,
                    f"Ready: {data.get('ready', False)}"
                )
        except Exception as e:
            print_test("GET /health/ready", False, str(e))

async def test_styles_endpoints():
    """測試風格端點"""
    print("\n🎨 Testing Styles Endpoints...")

    async with aiohttp.ClientSession() as session:
        # Get all styles
        try:
            async with session.get(f"{API_V1}/styles") as resp:
                data = await resp.json()
                styles_count = len(data.get("styles", []))
                print_test(
                    "GET /styles",
                    resp.status == 200 and styles_count == 4,
                    f"Found {styles_count} styles"
                )

                # Store style IDs for later tests
                style_ids = [s["id"] for s in data.get("styles", [])]

                # Test individual style endpoints
                for style_id in style_ids[:2]:  # Test first 2 styles
                    async with session.get(f"{API_V1}/styles/{style_id}") as resp:
                        style_data = await resp.json()
                        print_test(
                            f"GET /styles/{style_id}",
                            resp.status == 200 and style_data.get("id") == style_id,
                            style_data.get("name", "")
                        )

        except Exception as e:
            print_test("GET /styles", False, str(e))

        # Test style examples
        try:
            async with session.get(f"{API_V1}/styles/professional/examples") as resp:
                data = await resp.json()
                print_test(
                    "GET /styles/professional/examples",
                    resp.status == 200 and "examples" in data,
                    f"Examples: {len(data.get('examples', []))}"
                )
        except Exception as e:
            print_test("GET /styles/professional/examples", False, str(e))

async def create_test_image():
    """創建測試圖片"""
    # 創建一個簡單的測試圖片
    img = Image.new('RGB', (512, 512), color='white')

    # 添加簡單的臉部特徵（矩形代表臉）
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)
    # 臉部輪廓
    draw.ellipse([156, 100, 356, 350], outline='black', width=2)
    # 眼睛
    draw.ellipse([190, 180, 230, 220], outline='black', width=2)
    draw.ellipse([282, 180, 322, 220], outline='black', width=2)
    # 鼻子
    draw.line([256, 220, 256, 260], fill='black', width=2)
    # 嘴巴
    draw.arc([216, 270, 296, 310], start=0, end=180, fill='black', width=2)

    # 保存到內存
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)

    return img_bytes.getvalue()

async def test_image_endpoints():
    """測試圖片端點"""
    print("\n📸 Testing Image Endpoints...")

    async with aiohttp.ClientSession() as session:
        # Create test image
        test_image = await create_test_image()

        # Test image upload
        try:
            data = aiohttp.FormData()
            data.add_field('file',
                          test_image,
                          filename='test_portrait.jpg',
                          content_type='image/jpeg')

            async with session.post(f"{API_V1}/images/upload", data=data) as resp:
                result = await resp.json()

                if resp.status == 200:
                    image_id = result.get("image_id")
                    print_test(
                        "POST /images/upload",
                        True,
                        f"Image ID: {image_id[:8]}..."
                    )

                    # Test get image info
                    async with session.get(f"{API_V1}/images/{image_id}/info") as resp:
                        info = await resp.json()
                        print_test(
                            f"GET /images/{image_id}/info",
                            resp.status == 200,
                            f"Size: {info.get('dimensions', [])}"
                        )

                    # Test image validation
                    async with session.post(f"{API_V1}/images/{image_id}/validate") as resp:
                        validation = await resp.json()
                        print_test(
                            f"POST /images/{image_id}/validate",
                            resp.status == 200,
                            f"Valid: {validation.get('valid', False)}"
                        )

                    return image_id
                else:
                    print_test(
                        "POST /images/upload",
                        False,
                        result.get("detail", "Unknown error")
                    )

        except Exception as e:
            print_test("POST /images/upload", False, str(e))

        return None

async def test_generation_endpoints(image_id: str = None):
    """測試生成端點"""
    print("\n🎨 Testing Generation Endpoints...")

    if not image_id:
        print_test("Generation tests", False, "No image ID available")
        return

    async with aiohttp.ClientSession() as session:
        # Start generation
        try:
            generation_request = {
                "image_id": image_id,
                "style": "professional",
                "enhancement_level": 0.7
            }

            async with session.post(
                f"{API_V1}/generation/generate",
                json=generation_request
            ) as resp:
                result = await resp.json()

                if resp.status == 200:
                    task_id = result.get("task_id")
                    print_test(
                        "POST /generation/generate",
                        True,
                        f"Task ID: {task_id[:8]}..."
                    )

                    # Check status
                    await asyncio.sleep(2)  # Wait a bit

                    async with session.get(f"{API_V1}/generation/status/{task_id}") as resp:
                        status = await resp.json()
                        print_test(
                            f"GET /generation/status/{task_id}",
                            resp.status == 200,
                            f"Status: {status.get('status', 'unknown')}, Progress: {status.get('progress', 0)}%"
                        )

                    # Check queue
                    async with session.get(f"{API_V1}/generation/queue") as resp:
                        queue = await resp.json()
                        print_test(
                            "GET /generation/queue",
                            resp.status == 200,
                            f"Queue size: {queue.get('queue_size', 0)}, Processing: {queue.get('processing', 0)}"
                        )

                else:
                    print_test(
                        "POST /generation/generate",
                        False,
                        result.get("detail", "Unknown error")
                    )

        except Exception as e:
            print_test("POST /generation/generate", False, str(e))

async def test_root_endpoint():
    """測試根端點"""
    print("\n🏠 Testing Root Endpoint...")

    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(BASE_URL) as resp:
                data = await resp.json()
                print_test(
                    "GET /",
                    resp.status == 200 and data.get("status") == "operational",
                    f"Version: {data.get('version', 'unknown')}"
                )
        except Exception as e:
            print_test("GET /", False, str(e))

async def check_server_running():
    """檢查服務器是否運行"""
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(BASE_URL) as resp:
                return resp.status == 200
        except:
            return False

async def main():
    """主測試函數"""
    print("=" * 60)
    print("🧪 Portrait Generator Backend API Tests")
    print("=" * 60)

    # Check if server is running
    server_running = await check_server_running()
    if not server_running:
        print("\n⚠️  Server is not running!")
        print("Please start the server with:")
        print("  cd src/main/python")
        print("  python -m uvicorn app.main:app --reload")
        return

    print(f"\n✅ Server is running at {BASE_URL}")

    # Run all tests
    await test_root_endpoint()
    await test_health_endpoints()
    await test_styles_endpoints()
    image_id = await test_image_endpoints()
    await test_generation_endpoints(image_id)

    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Summary")
    print("=" * 60)

    passed = sum(1 for r in test_results if r["passed"])
    total = len(test_results)

    print(f"Passed: {passed}/{total} ({passed*100//total if total > 0 else 0}%)")

    if passed < total:
        print("\nFailed tests:")
        for result in test_results:
            if not result["passed"]:
                print(f"  - {result['test']}: {result['details']}")

if __name__ == "__main__":
    asyncio.run(main())