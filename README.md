# DeepL Translation API with DrissionPage

A FastAPI wrapper for DeepL translation using DrissionPage to scrape translations from the DeepL web interface.

## Features

- 🚀 FastAPI-based REST API
- 🌐 Real-time translation via DeepL web interface
- 🎭 Human-like behavior with random delays
- 📝 Comprehensive error handling and logging
- 🌍 Support for 30+ languages
- 📊 Health check and language endpoints
- 🔄 Stateless design (no database required)
- 📚 Auto-generated API documentation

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
python main.py
```

The API will start on `http://localhost:8000`

### 3. Access Documentation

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
│   │   └── scraper.py         # DeepL scraper
│   └── utils/
│       ├── __init__.py
│       └── languages.py        # Language configuration
├── main.py                     # Entry point
├── requirements.txt             # Dependencies
└── README.md                   # This file
```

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
```

### Testing the Scraper

You can test the scraper independently:

```python
from app.services.scraper import DeepLScraper

scraper = DeepLScraper(headless=False)  # Set to True for production
result = scraper.translate("Hello", "EN", "ES")
print(f"Translation: {result}")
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

### Common Issues

1. **Translation Fails**: Check your internet connection and DeepL.com availability
2. **Browser Errors**: Ensure Chromium/Chrome is properly installed
3. **Timeout Issues**: Try increasing the timeout in the scraper configuration
4. **Rate Limiting**: Wait longer between requests or check delay settings

### Logging

Enable debug logging for more detailed information:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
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