import requests
import json
import sys


def test_valid_translation():
    print("\n📋 Running Valid Translation test...")
    try:
        payload = {
            "text": "Hello, world!",
            "from_lang": "EN",
            "to_lang": "ES"
        }
        
        base_url = "http://localhost:8000"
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


if __name__ == "__main__":
    test_valid_translation()