# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Architecture

This is a **FastAPI-based DeepL translation API** that uses DrissionPage to scrape translations from DeepL's web interface. The application follows a clean, modular architecture:

```
deepl-tr-drissionpage/
├── app/
│   ├── main.py              # FastAPI application with endpoints
│   ├── models/
│   │   └── translation.py  # Pydantic models for request/response
│   ├── services/
│   │   └── scraper.py      # DeepL web scraper using DrissionPage
│   └── utils/
│       └── languages.py    # Language validation and configuration
├── main.py                 # Application entry point
├── start_server.py         # Startup script with dependency checking
├── test_api.py            # Comprehensive API test suite
├── test_valid_translation.py  # Quick validation test
└── requirements.txt         # Python dependencies
```

**Key Design Patterns:**
- **Dependency Injection**: FastAPI `Depends()` for scraper lifecycle management
- **Stateless Design**: No database, browser session managed in memory
- **Human-like Behavior**: Random delays (2-8 seconds) to avoid rate limiting
- **Multi-fallback Browser**: Progressive initialization (simple → basic → explicit path)

## Common Development Commands

### Running the Application
```bash
# Primary development server (recommended)
python main.py

# With dependency checking and startup validation
python start_server.py

# In development mode with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Testing Commands
```bash
# Full API test suite (comprehensive)
python test_api.py

# Quick validation test
python test_valid_translation.py

# Individual scraper testing (non-headless for debugging)
python -c "
from app.services.scraper import DeepLScraper
scraper = DeepLScraper(headless=False)
result = scraper.translate('Hello', 'EN', 'ES')
print(f'Translation: {result}')
scraper.close()
"

# Test individual components
python -c "
from app.utils.languages import is_language_supported, validate_language_pair
print('EN supported:', is_language_supported('EN'))
print('Valid EN->ES:', validate_language_pair('EN', 'ES'))
"
```

### Dependency Management
```bash
# Install/update dependencies
pip install -r requirements.txt

# Check specific dependency versions
pip show drissionpage fastapi pydantic

# Verify DrissionPage installation
python -c "from DrissionPage import ChromiumPage; print('DrissionPage OK')"
```

### Development Debugging
```bash
# Enable debug logging
LOG_LEVEL=DEBUG python main.py

# Test scraper with visible browser for debugging
python -c "
from app.services.scraper import DeepLScraper
import logging
logging.basicConfig(level=logging.DEBUG)
scraper = DeepLScraper(headless=False)
result = scraper.translate('Hello world', 'EN', 'ES')
print(f'Result: {result}')
input('Press Enter to continue...')
scraper.close()
"
```

## Critical Development Notes

### Browser Initialization Strategy
The scraper uses a **progressive fallback approach** for browser initialization:
1. **Simple**: `ChromiumPage()` - Most reliable method
2. **Basic**: `ChromiumPage(ChromiumOptions())` - With minimal options
3. **Explicit**: With Chrome path detection and temp directories

**Key Implementation Details:**
- WebSocket handshake issues are common with explicit Chrome paths
- Simple initialization works reliably across environments
- Headless mode may not be available post-initialization on all systems

### Translation Method Architecture
Current implementation uses **URL-based approach**:
```python
# DeepL URL format for automatic translation
url = f"https://www.deepl.com/translator#{from_lang.lower()}/{to_lang.lower()}/{text}"
```

**Fallback Strategy:**
1. Modern DeepL selectors (`[data-testid="translator-target-input"]`)
2. Classic selectors (`.lmt__textarea_container`)
3. Page analysis for any editable divs/textareas
4. Language-specific heuristics (Spanish character detection)

### Language Validation
The `app/utils/languages.py` contains DeepL's complete language mapping. Always validate against this dictionary rather than hardcoding values.

## API Development Guidelines

### Endpoint Structure
- **POST /translate**: Main translation endpoint with comprehensive validation
- **GET /languages**: Returns supported languages dictionary
- **GET /health**: Service health check

### Response Format Standard
All responses follow consistent JSON structure:
```json
{
  "success": true/false,
  "timestamp": "ISO-8601 timestamp",
  "error_message": "null or error description",
  "...": "endpoint-specific fields"
}
```

### Error Handling Strategy
- **Input Validation**: HTTPException for invalid requests (400 status)
- **Translation Failures**: success=False with error_message in response
- **Logging**: Comprehensive logging at INFO level, ERROR with stack traces
- **Graceful Degradation**: Never crash API, always return structured response

## Browser Configuration & Debugging

### Headless vs Visible Mode
```python
# Production default
scraper = DeepLScraper(headless=True)

# Visual debugging (helps understand DeepL website changes)
scraper = DeepLScraper(headless=False)
```

### Common Browser Issues & Solutions
- **WebSocket Handshake Failures**: Use simple ChromiumPage() initialization
- **Chrome Path Not Found**: Progressive path detection automatically handles this
- **Permission Denied**: May require admin rights for temporary directory creation
- **DeepL Website Changes**: Multi-fallback selectors handle most structural changes

## Rate Limiting & Performance

### Current Mitigation Strategy
- Random delays between requests (2-8 seconds)
- Single browser session reuse across requests
- Sequential processing (no concurrent requests)

### Performance Considerations
- Translation latency depends on DeepL's response time + random delay
- Browser initialization happens once at startup
- Connection reuse through browser session persistence

## Important Dependencies

- **DrissionPage (4.1.1.2)**: Web automation framework for Chromium control
- **FastAPI (0.104.1)**: Modern async web framework with automatic OpenAPI docs
- **Pydantic (2.5.0)**: Data validation and serialization
- **uvicorn (0.24.0)**: ASGI server for development and production

## Testing Strategy

### Test Files Organization
- `test_api.py`: Comprehensive endpoint testing
- `test_valid_translation.py`: Quick smoke test
- `TESTING.md`: Detailed testing documentation

### Test Coverage Areas
- HTTP endpoint connectivity and response formats
- Language validation and error handling
- Scraper functionality with multiple fallback methods
- Browser initialization across different environments