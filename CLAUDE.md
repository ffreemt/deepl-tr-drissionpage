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
├── test_api.py            # API testing utilities
└── requirements.txt         # Python dependencies
```

**Key Design Patterns:**
- **Dependency Injection**: FastAPI `Depends()` for scraper lifecycle management
- **Stateless Design**: No database, browser session managed in memory
- **Human-like Behavior**: Random delays (2-8 seconds) to avoid rate limiting
- **Comprehensive Validation**: Language codes, text length, error handling

## Common Development Commands

### Running the Application
```bash
# Primary development server
python main.py

# With dependency checking (recommended)
python start_server.py

# In development mode with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Testing
```bash
# Run API tests
python test_api.py

# Test individual scraper (non-headless for debugging)
python -c "
from app.services.scraper import DeepLScraper
scraper = DeepLScraper(headless=False)
result = scraper.translate('Hello', 'EN', 'ES')
print(f'Translation: {result}')
scraper.close()
"
```

### Dependency Management
```bash
# Install/update dependencies
pip install -r requirements.txt

# Check specific dependency versions
pip show drissionpage fastapi pydantic
```

## Development Guidelines

### DrissionPage Integration
- **Constructor Parameter**: The scraper uses `ChromiumPage()` without deprecated parameters
- **URL Construction**: DeepL URLs use format `#{from}/{to}/{text}`
- **Element Selection**: Wait for `d-textarea` elements with timeout
- **Session Management**: Single browser instance reused across requests
- **Error Recovery**: Return empty string on failure, log for debugging

### API Development
- **Endpoint Structure**: `/translate`, `/languages`, `/health`
- **Response Format**: Consistent JSON responses with success/error states
- **Validation**: Pydantic models enforce input constraints (text length, language codes)
- **Language Codes**: Use DeepL's specific 2-character codes (EN, ZH, ES, etc.)

### Error Handling Strategy
- **Input Validation**: Raise HTTPException for invalid requests
- **Translation Failures**: Return success=False with error_message in response
- **Logging**: Comprehensive logging at INFO level, ERROR with stack traces
- **Graceful Degradation**: Never crash API, always return structured response

## Key Implementation Notes

### Language Support
The `app/utils/languages.py` contains DeepL's complete language mapping. Always validate against this dictionary rather than hardcoding values.

### Random Delay Implementation
Human-like behavior is implemented via:
```python
import random
import time

def _apply_random_delay(self):
    delay = random.uniform(2, 8)  # 2-8 seconds
    time.sleep(delay)
```

### FastAPI Lifecycle Management
```python
# Dependency injection pattern
def get_scraper():
    global scraper
    if scraper is None:
        scraper = DeepLScraper(headless=True)
    return scraper

# Startup/shutdown handlers
@app.on_event("startup")
async def startup_event():
    get_scraper()  # Initialize browser

@app.on_event("shutdown")
async def shutdown_event():
    if scraper:
        scraper.close()  # Clean browser session
```

## Important Dependencies

- **DrissionPage**: Web automation framework for Chromium control
- **FastAPI**: Modern async web framework with automatic OpenAPI docs
- **Pydantic**: Data validation and serialization (v2.5+ uses `@validator` decorator)
- **uvicorn**: ASGI server for development and production

## Browser Configuration

The scraper runs headless by default but can be configured for debugging:
```python
# For visual debugging
scraper = DeepLScraper(headless=False)

# Production default
scraper = DeepLScraper(headless=True)
```

## Rate Limiting Considerations

DeepL may implement rate limiting. Current mitigation:
- Random delays between requests (2-8 seconds)
- Single browser session reuse
- No concurrent requests (sequential processing)

For production deployment, consider implementing:
- Request queuing system
- Exponential backoff on failures
- Multiple browser instances with rotation