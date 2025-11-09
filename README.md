# DeepL Translation API with DrissionPage

A FastAPI wrapper for DeepL translation using DrissionPage to scrape translations from the DeepL web interface.

## Features

- 🚀 FastAPI-based REST API
- 🌐 Real-time translation via DeepL web interface
- 🎭 Human-like behavior with random delays (2-8 seconds)
- 🛡️ **Robust Browser Initialization**: Progressive fallback approach for maximum compatibility
- 🔧 **Multi-fallback Translation**: Multiple extraction methods handle DeepL website changes
- 📝 Comprehensive error handling and logging
- 🌍 Support for 30+ languages
- 📊 Health check and language endpoints
- 🔄 Stateless design (no database required)
- 📚 Auto-generated API documentation
- 🧪 **Built-in Testing**: Comprehensive test suite included

## Supported Languages

The API supports all DeepL languages:

- English (EN), Spanish (ES), French (FR), German (DE)
- Chinese (ZH), Japanese (JA), Korean (KO)
- Russian (RU), Portuguese (PT), Italian (IT)
- And many more...

## Quick Start

### 1. Install Dependencies

```bash
cd deepl-tr-drissionpage
pip install -r requirements.txt
```

### 2. Run the API

```bash
# Primary method (recommended)
python main.py

# Alternative: With dependency checking and startup validation
python start_server.py

# Development mode with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will start on `http://localhost:8000`

### 3. Verify Installation

```bash
# Quick health check
curl http://localhost:8000/health

# Run built-in tests
python test_valid_translation.py
```

### 4. Access Documentation

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### POST /translate

Translate text from source to target language.

**Request Body:**
```json
{
  "text": "Hello, world!",
  "from_lang": "EN",
  "to_lang": "ZH"
}
```

**Response:**
```json
{
  "success": true,
  "translated_text": "你好，世界！",
  "source_lang": "EN",
  "target_lang": "ZH",
  "timestamp": "2025-01-01T12:00:00.000Z"
}
```

### GET /languages

Get list of supported languages.

**Response:**
```json
{
  "success": true,
  "languages": {
    "EN": "English",
    "ZH": "Chinese",
    "ES": "Spanish",
    ...
  },
  "timestamp": "2025-01-01T12:00:00.000Z"
}
```

### GET /health

Check API health status.

**Response:**
```json
{
  "success": true,
  "status": "healthy",
  "timestamp": "2025-01-01T12:00:00.000Z"
}
```

## Usage Examples

### Using Python (requests)

```python
import requests

# Translate text
response = requests.post("http://localhost:8000/translate", json={
    "text": "Hello, how are you?",
    "from_lang": "EN",
    "to_lang": "ES"
})

result = response.json()
print(result["translated_text"])  # Output: ¡Hola! ¿Cómo estás?
```

### Using curl

```bash
# Translate English to Chinese
curl -X POST "http://localhost:8000/translate" \
     -H "Content-Type: application/json" \
     -d '{
       "text": "Hello, world!",
       "from_lang": "EN",
       "to_lang": "ZH"
     }'

# Get supported languages
curl -X GET "http://localhost:8000/languages"

# Health check
curl -X GET "http://localhost:8000/health"
```

### Using JavaScript (fetch)

```javascript
// Translate text
const response = await fetch('http://localhost:8000/translate', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    text: 'Hello, world!',
    from_lang: 'EN',
    to_lang: 'FR'
  })
});

const result = await response.json();
console.log(result.translated_text); // Output: Bonjour, le monde !
```

## Project Structure

```
deepl-tr-drissionpage/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application
│   ├── models/
│   │   ├── __init__.py
│   │   └── translation.py      # Pydantic models
│   ├── services/
│   │   ├── __init__.py
│   │   └── scraper.py         # DeepL scraper with multi-fallback logic
│   └── utils/
│       ├── __init__.py
│       └── languages.py        # Language configuration
├── main.py                     # Application entry point
├── start_server.py             # Startup script with dependency checking
├── test_api.py                # Comprehensive API test suite
├── test_valid_translation.py  # Quick validation test
├── TESTING.md                 # Detailed testing documentation
├── CLAUDE.md                  # AI assistant development guide
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Key Architecture Highlights

### Robust Browser Initialization
The scraper uses a **progressive fallback approach** for maximum compatibility:
1. **Simple**: `ChromiumPage()` - Most reliable across environments
2. **Basic**: `ChromiumPage(ChromiumOptions())` - With minimal options
3. **Explicit**: Chrome path detection with temp directories

### Multi-Fallback Translation System
- **Modern DeepL selectors**: Latest website structure support
- **Classic selectors**: Legacy compatibility
- **Page analysis**: Dynamic element detection
- **Language heuristics**: Character-based validation

## Configuration

### Environment Variables

You can customize the API behavior using environment variables:

```bash
# Set log level (default: INFO)
export LOG_LEVEL=DEBUG

# Set API host (default: 0.0.0.0)
export API_HOST=127.0.0.1

# Set API port (default: 8000)
export API_PORT=8080
```

### Delay Configuration

The scraper automatically applies random delays (2-8 seconds) between requests to mimic human behavior and avoid rate limiting. This can be modified in `app/services/scraper.py`.

## Error Handling

The API includes comprehensive error handling:

- **400 Bad Request**: Invalid language codes or same source/target language
- **500 Internal Server Error**: Scraping failures or unexpected errors
- **Detailed Logging**: All errors are logged with context for debugging

## Performance Considerations

- **Random Delays**: 2-8 second delays mimic human behavior
- **Headless Browser**: Runs in background without GUI
- **Connection Reuse**: Single browser session for efficiency
- **Graceful Shutdown**: Proper cleanup on API shutdown

## Development

### Running in Development Mode

```bash
# Install development dependencies
pip install -r requirements.txt

# Run with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Enable debug logging
LOG_LEVEL=DEBUG python main.py
```

### Testing

The project includes comprehensive testing capabilities:

```bash
# Quick validation test
python test_valid_translation.py

# Full API test suite
python test_api.py

# Individual component testing
python -c "
from app.utils.languages import is_language_supported, validate_language_pair
print('EN supported:', is_language_supported('EN'))
print('Valid EN->ES:', validate_language_pair('EN', 'ES'))
"
```

### Debugging the Scraper

```python
from app.services.scraper import DeepLScraper
import logging

# Enable debug logging
logging.basicConfig(level=logging.DEBUG)

# Test with visible browser for debugging
scraper = DeepLScraper(headless=False)
result = scraper.translate("Hello", "EN", "ES")
print(f"Translation: {result}")
input('Press Enter to continue...')
scraper.close()
```

## Production Deployment

### Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for Chromium
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    unzip \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8000

# Run the application
CMD ["python", "main.py"]
```

### Docker Compose

```yaml
version: '3.8'
services:
  deepl-api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - LOG_LEVEL=INFO
    restart: unless-stopped
```

## Limitations

- **Rate Limiting**: Subject to DeepL's rate limiting and anti-bot measures
- **Dependency**: Requires internet connection to DeepL.com
- **Speed**: Translation speed depends on DeepL's response time
- **No Authentication**: This is a public API (as requested)

## Troubleshooting

### Common Issues & Solutions

#### 1. **WebSocket Handshake Failures**
**Symptoms**: `Handshake status 404 Not Found` or browser initialization errors
**Solution**: The progressive fallback initialization handles this automatically. If issues persist:
```bash
# Test DrissionPage installation
python -c "from DrissionPage import ChromiumPage; print('DrissionPage OK')"
```

#### 2. **Translation Fails**
**Symptoms**: Empty translation results or success=false responses
**Solutions**:
- Check internet connection and DeepL.com availability
- Verify language codes are valid (use `/languages` endpoint)
- Test with visible browser to debug: `DeepLScraper(headless=False)`

#### 3. **Browser Errors**
**Symptoms**: Chrome/Chromium not found or permission errors
**Solutions**:
- Ensure Chrome/Chromium is installed
- Try running as administrator (for temp directory access)
- The system automatically detects Chrome in common locations

#### 4. **Timeout Issues**
**Symptoms**: Requests timing out during translation
**Solutions**:
- DeepL website may be slow or undergoing maintenance
- Network connectivity issues
- Try again after a short delay

#### 5. **Rate Limiting**
**Symptoms**: Translation quality degrades or fails after multiple requests
**Solutions**:
- Built-in random delays (2-8 seconds) help prevent this
- Wait longer between requests if needed
- Consider implementing request queuing for high-volume usage

### Debug Mode

Enable comprehensive debugging:

```bash
# Enable debug logging
LOG_LEVEL=DEBUG python main.py

# Run scraper with visible browser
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

### Quick Diagnostics

```bash
# Check API health
curl http://localhost:8000/health

# Test basic translation
curl -X POST http://localhost:8000/translate \
     -H "Content-Type: application/json" \
     -d '{"text": "Hello", "from_lang": "EN", "to_lang": "ES"}'

# Run validation tests
python test_valid_translation.py
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is for educational purposes. Please respect DeepL's terms of service when using this API.

## Disclaimer

This tool scrapes the DeepL web interface. Use responsibly and in accordance with DeepL's terms of service. The authors are not responsible for any misuse of this software.