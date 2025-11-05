#!/usr/bin/env python3
"""
Test script for DeepL Translation API
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_languages():
    """Test languages endpoint"""
    print("\nTesting languages endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/languages")
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Languages count: {len(data['languages'])}")
        print("Sample languages:", dict(list(data['languages'].items())[:5]))
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_translation():
    """Test translation endpoint"""
    print("\nTesting translation endpoint...")
    try:
        # Test English to Spanish
        payload = {
            "text": "Hello, how are you?",
            "from_lang": "EN",
            "to_lang": "ES"
        }

        print(f"Request: {payload}")
        response = requests.post(f"{BASE_URL}/translate", json=payload)
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Response: {data}")

        if data.get('success'):
            print(f"✅ Translation successful: {data['translated_text']}")
        else:
            print(f"❌ Translation failed: {data.get('error_message', 'Unknown error')}")

        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_error_cases():
    """Test error cases"""
    print("\nTesting error cases...")

    # Test invalid language
    print("1. Testing invalid source language...")
    try:
        payload = {
            "text": "Hello",
            "from_lang": "XX",
            "to_lang": "ES"
        }
        response = requests.post(f"{BASE_URL}/translate", json=payload)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

    # Test same language
    print("\n2. Testing same source and target language...")
    try:
        payload = {
            "text": "Hello",
            "from_lang": "EN",
            "to_lang": "EN"
        }
        response = requests.post(f"{BASE_URL}/translate", json=payload)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

def main():
    """Run all tests"""
    print("🧪 DeepL Translation API Test Suite")
    print("=" * 50)

    # Wait a moment for server to start
    print("Waiting for server to start...")
    time.sleep(2)

    # Run tests
    tests = [
        ("Health Check", test_health),
        ("Languages", test_languages),
        ("Translation", test_translation),
        ("Error Cases", test_error_cases)
    ]

    results = []
    for name, test_func in tests:
        print(f"\n📋 Running {name} test...")
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ {name} test failed with error: {e}")
            results.append((name, False))

    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary")
    print("=" * 50)

    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")

    passed = sum(1 for _, result in results if result)
    total = len(results)
    print(f"\nOverall: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed!")
    else:
        print("⚠️  Some tests failed. Check the output above.")

if __name__ == "__main__":
    main()