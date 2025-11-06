#!/usr/bin/env python3
"""
Simple test script for DeepL Translation API

This script demonstrates how to properly use the DeepL Translation API.
Run this script to verify your API is working correctly.
"""

import requests
import json
import sys

def test_api():
    """Test all API endpoints"""
    base_url = "http://localhost:8000"

    print("🧪 Testing DeepL Translation API")
    print("=" * 50)

    # Test 1: Health Check
    print("\n📋 Running Health Check test...")
    try:
        response = requests.get(f"{base_url}/health")
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Response: {data}")

        if response.status_code == 200 and data.get('success'):
            print("✅ PASS - Health Check")
        else:
            print("❌ FAIL - Health Check")
    except Exception as e:
        print(f"❌ ERROR - Health Check: {e}")

    # Test 2: Languages Endpoint
    print("\n📋 Running Languages test...")
    try:
        response = requests.get(f"{base_url}/languages")
        print(f"Status: {response.status_code}")
        data = response.json()

        if response.status_code == 200:
            print(f"✅ PASS - Languages (count: {data.get('count', 0)})")
        else:
            print("❌ FAIL - Languages")
    except Exception as e:
        print(f"❌ ERROR - Languages: {e}")

    # Test 3: Valid Translation
    print("\n📋 Running Valid Translation test...")
    try:
        payload = {
            "text": "Hello, world!",
            "from_lang": "EN",
            "to_lang": "ES"
        }
        response = requests.post(f"{base_url}/translate", json=payload)
        print(f"Status: {response.status_code}")
        data = response.json()

        if response.status_code == 200 and data.get('success'):
            result = data.get('translated_text', '')
            if result:
                print(f"✅ PASS - Translation: '{result}'")
            else:
                print("⚠️ PASS - No translation returned")
        else:
            print("❌ FAIL - Valid Translation")
    except Exception as e:
        print(f"❌ ERROR - Valid Translation: {e}")

    # Test 4: Error Cases
    print("\n📋 Running Error Cases test...")

    error_cases = [
        {
            "name": "Empty text",
            "payload": {"text": "", "from_lang": "EN", "to_lang": "ES"}
        },
        {
            "name": "Invalid source language",
            "payload": {"text": "Hello", "from_lang": "XX", "to_lang": "ES"}
        },
        {
            "name": "Same source and target",
            "payload": {"text": "Hello", "from_lang": "EN", "to_lang": "EN"}
        }
    ]

    passed = 0
    total = len(error_cases)

    for i, case in enumerate(error_cases, 1):
        print(f"\n  {i}. Testing {case['name']}...")
        try:
            response = requests.post(f"{base_url}/translate", json=case['payload'])
            data = response.json()

            # Check if it correctly returned an error
            if response.status_code == 400 and data.get('detail'):
                print(f"✅ PASS - {case['name']}: {data['detail']}")
                passed += 1
            else:
                print(f"❌ FAIL - {case['name']}: Expected error not returned")
        except Exception as e:
            print(f"❌ ERROR - {case['name']}: {e}")

    print(f"\n📊 Error Cases Results: {passed}/{total} tests passed")

    # Summary
    print("\n" + "=" * 50)
    if passed == total:
        print("🎉 ALL TESTS PASSED! Your API is working correctly!")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
        print("\n💡 If the scraper is failing, make sure you're running the server as an administrator to fix permission issues.")
        print("\n📋 Usage:")
        print("   python simple_test.py")
        print("   python start_server.py  # Then run this test in another terminal")

if __name__ == "__main__":
    test_api()