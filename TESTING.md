# Testing Strategy for DeepL Translation API

## Current Testing Analysis

**Existing Test Infrastructure:**
- `test_api.py`: Basic HTTP endpoint tests using `requests` library
- Manual testing approach with single test file
- No test framework detected (pytest, unittest, etc.)
- No dedicated test directory structure

**Test Coverage Analysis:**
- ✅ Basic HTTP endpoint connectivity
- ✅ Health check endpoint
- ✅ Languages endpoint
- ✅ Translation endpoint (happy path)
- ❌ Error case testing
- ❌ Scraper unit testing
- ❌ Language validation testing
- ❌ Pydantic model validation testing

## Comprehensive Test Strategy

### 1. Test Categories & Commands

#### **A. HTTP Endpoint Tests** (test_api.py)
```bash
# Run all HTTP tests
python test_api.py

# Run specific endpoint tests
python -c "
import requests
import json

# Test health
r = requests.get('http://localhost:8000/health')
print('Health:', r.status_code == 200)

# Test languages
r = requests.get('http://localhost:8000/languages')
print('Languages:', r.status_code == 200)

# Test translation
payload = {'text': 'Hello', 'from_lang': 'EN', 'to_lang': 'ES'}
r = requests.post('http://localhost:8000/translate', json=payload)
print('Translation:', r.status_code == 200)
"
```

#### **B. Scraper Unit Tests** (needs creation)
```bash
# Test scraper in isolation (non-headless for debugging)
python -c "
from app.services.scraper import DeepLScraper
scraper = DeepLScraper(headless=False)
result = scraper.translate('Hello', 'EN', 'ES')
print(f'Scraper result: {result}')
scraper.close()
"
```

#### **C. Language Validation Tests** (needs creation)
```bash
# Test language code validation
python -c "
from app.utils.languages import is_language_supported, validate_language_pair
print('EN supported:', is_language_supported('EN'))
print('XX supported:', is_language_supported('XX'))
print('Valid EN->ES:', validate_language_pair('EN', 'ES'))
print('Invalid EN->EN:', validate_language_pair('EN', 'EN'))
"
```

### 2. Test Execution Environment Setup

#### **Prerequisites for Testing**
```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Set test environment variables
export TESTING=true
export LOG_LEVEL=DEBUG
```

#### **Test Data & Scenarios**
- **Valid Language Pairs**: EN↔ES, EN↔ZH, EN↔FR, etc.
- **Invalid Language Codes**: XX, YY, invalid formats
- **Edge Cases**: Empty text, max length text (5000 chars)
- **Error Scenarios**: Network failures, scraper timeouts
- **Character Sets**: Unicode text, special characters, emojis

### 3. Development Workflow Integration

#### **Before Running Tests**
```bash
# 1. Start API in test mode
python main.py &
sleep 5  # Wait for startup

# 2. Run tests in separate terminal
python test_api.py

# 3. Check logs for errors
tail -f logs/application.log
```

#### **Continuous Testing During Development**
```bash
# Watch for changes and re-run tests
watch -n 1 --recursive app/
while inotifywait -e modify app/; do
    python test_api.py
    echo "Tests completed at $(date)"
done
```

### 4. Advanced Testing Scenarios

#### **E2E Browser Testing** (requires Playwright MCP)
```bash
# Full end-to-end testing
/sc:test --type e2e

# Test actual browser automation
# Verify DeepL website interactions
# Validate translation extraction
```

#### **Load Testing** (manual implementation)
```bash
# Concurrent request testing
for i in {1..10}; do
    curl -X POST http://localhost:8000/translate \
         -H "Content-Type: application/json" \
         -d '{"text": "test '$i'", "from_lang": "EN", "to_lang": "ES"}' &
done

wait
# Check server logs for rate limiting behavior
```

### 5. Test Coverage Requirements

#### **Critical Test Areas**
- [ ] HTTP status codes (200, 400, 500)
- [ ] Request validation (text length, language codes)
- [ ] Response format validation
- **Scraper Instability**: The current scraper relies on finding text on the page, which can be brittle if DeepL changes its website structure. The implemented solution has multiple fallbacks, but it's not guaranteed to be 100% reliable long-term.
- **Permission Errors**: DrissionPage requires write access to a temporary directory. If you encounter `Permission Denied` errors, try running your terminal as an administrator.
- [ ] Browser session management
- [ ] DeepL website structure changes
- [ ] Rate limiting behavior

#### **Coverage Goals**
- **Endpoint Coverage**: 100% of /health, /languages, /translate
- **Error Path Coverage**: All error conditions and validation failures
- **Integration Coverage**: Full request → scraper → response workflow

### 6. Test Data Management

#### **Test Fixtures**
```python
# Create test_data.py for reusable test cases
TEST_TRANSLATIONS = [
    {'text': 'Hello', 'from': 'EN', 'to': 'ES', 'expected': 'Hola'},
    {'text': 'Goodbye', 'from': 'EN', 'to': 'FR', 'expected': 'Au revoir'},
    {'text': 'Thank you', 'from': 'EN', 'to': 'DE', 'expected': 'Vielen Dank'},
]

INVALID_REQUESTS = [
    {'text': '', 'from': 'EN', 'to': 'ES'},  # Empty text
    {'text': 'test', 'from': 'XX', 'to': 'ES'},  # Invalid language
    {'text': 'x' * 6000, 'from': 'EN', 'to': 'ES'},  # Over limit
]
```

### 7. Quality Gates & CI/CD

#### **Pre-commit Testing**
```bash
# Run tests before commits
python test_api.py
if [ $? -eq 0 ]; then
    echo "✅ All tests passed"
    exit 0
else
    echo "❌ Tests failed"
    exit 1
fi
```

#### **Automated Test Pipeline**
```yaml
# .github/workflows/test.yml (example)
name: Test API
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.11'
    - name: Install dependencies
      run: pip install -r requirements.txt
    - name: Run tests
      run: python test_api.py
```

## Immediate Test Commands

### **Quick Health Check**
```bash
curl -f http://localhost:8000/health
```

### **Basic Translation Test**
```bash
curl -X POST http://localhost:8000/translate \
     -H "Content-Type: application/json" \
     -d '{"text": "Hello world", "from_lang": "EN", "to_lang": "ES"}'
```

### **Scraper Debug Mode**
```bash
# Run scraper with visible browser for debugging
python -c "
from app.services.scraper import DeepLScraper
scraper = DeepLScraper(headless=False)
result = scraper.translate('Hello world', 'EN', 'ES')
print(f'Result: {result}')
input('Press Enter to continue...')
scraper.close()
"
```

## Testing Recommendations

### **Priority 1: Fix DrissionPage Constructor**
- Update scraper.py to use correct ChromiumPage() constructor
- Test with both headless=True and headless=False

### **Priority 2: Implement Test Framework**
- Create `tests/` directory structure
- Add pytest configuration
- Implement unit tests for models, services, utils

### **Priority 3: Error Case Testing**
- Test invalid language codes
- Test network failure scenarios
- Test malformed requests

### **Priority 4: Continuous Integration**
- Add pre-commit test hooks
- Implement automated test execution
- Coverage reporting and quality gates