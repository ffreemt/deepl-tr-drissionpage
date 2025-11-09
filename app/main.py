import logging
import os
import sys
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional

from app.models.translation import (
    TranslationRequest, TranslationResponse, ErrorResponse,
    LanguageResponse, HealthResponse
)
from app.services.scraper import DeepLScraper
from app.utils.languages import (
    SUPPORTED_LANGUAGES, is_language_supported,
    get_language_name, validate_language_pair
)

# Enhanced logging setup with filename and line number information
def setup_logging():
    """Setup enhanced logging with environment variable support and filename/line number tracking"""
    log_level = os.getenv('LOG_LEVEL', 'INFO').upper()

    # Validate log level
    valid_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
    if log_level not in valid_levels:
        print(f"Invalid LOG_LEVEL: {log_level}. Using INFO level.")
        log_level = 'INFO'

    # Create custom formatter with filename and line number
    class CustomFormatter(logging.Formatter):
        def format(self, record):
            # Get filename and line number
            filename = os.path.basename(record.pathname)
            lineno = record.lineno

            # Create log format with filename and line number
            if log_level == 'DEBUG':
                # Debug mode includes full module path and function name
                format_str = f'%(asctime)s - {filename}:{lineno} - %(funcName)s() - %(levelname)s - %(message)s'
            else:
                # Production mode includes just filename and line number
                format_str = f'%(asctime)s - {filename}:{lineno} - %(levelname)s - %(message)s'

            formatter = logging.Formatter(format_str, datefmt='%Y-%m-%d %H:%M:%S')
            return formatter.format(record)

    # Configure root logger
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(CustomFormatter())

    # Get numeric log level
    numeric_level = getattr(logging, log_level)

    # Set up logging
    logging.basicConfig(
        level=numeric_level,
        handlers=[handler],
        force=True  # Override any existing configuration
    )

    # Log the configuration
    logger = logging.getLogger(__name__)
    logger.info(f"Logging initialized with level: {log_level}")

    return logger

# Initialize enhanced logging
logger = setup_logging()

app = FastAPI(
    title="DeepL Translation API",
    description="A FastAPI wrapper for DeepL translation using DrissionPage",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global scraper instance
scraper = None

def get_scraper():
    global scraper
    if scraper is None:
        logger.info("Initializing DeepL scraper")
        scraper = DeepLScraper(headless=True)
    return scraper

@app.on_event("startup")
async def startup_event():
    logger.info("Starting up DeepL Translation API")
    get_scraper()

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down DeepL Translation API")
    global scraper
    if scraper:
        scraper.close()

@app.post("/translate", response_model=TranslationResponse)
async def translate_text(request: TranslationRequest, scraper: DeepLScraper = Depends(get_scraper)):
    """
    Translate text using DeepL web interface via DrissionPage
    """
    try:
        logger.info(f"Translation request: {request.from_lang} -> {request.to_lang}")

        # Validate language codes
        if not is_language_supported(request.from_lang):
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported source language: {request.from_lang}"
            )

        if not is_language_supported(request.to_lang):
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported target language: {request.to_lang}"
            )

        if request.from_lang.upper() == request.to_lang.upper():
            raise HTTPException(
                status_code=400,
                detail="Source and target languages must be different"
            )

        # Perform translation
        logger.info(f"Translating: '{request.text[:50]}...' from {request.from_lang} to {request.to_lang}")
        translated_text = scraper.translate(
            text=request.text,
            from_lang=request.from_lang.upper(),
            to_lang=request.to_lang.upper()
        )

        if not translated_text:
            logger.error("Translation failed - no result returned")
            return TranslationResponse(
                success=False,
                translated_text="",
                source_lang=request.from_lang.upper(),
                target_lang=request.to_lang.upper(),
                error_message="Translation failed - no result returned"
            )

        logger.info("Translation completed successfully")
        return TranslationResponse(
            success=True,
            translated_text=translated_text,
            source_lang=request.from_lang.upper(),
            target_lang=request.to_lang.upper()
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Translation error: {str(e)}", exc_info=True)
        return TranslationResponse(
            success=False,
            translated_text="",
            source_lang=request.from_lang.upper(),
            target_lang=request.to_lang.upper(),
            error_message=f"Translation failed: {str(e)}"
        )

@app.get("/languages", response_model=LanguageResponse)
async def get_languages():
    """
    Get list of supported languages
    """
    try:
        logger.info("Retrieving supported languages")
        return LanguageResponse(
            success=True,
            languages=SUPPORTED_LANGUAGES
        )
    except Exception as e:
        logger.error(f"Error retrieving languages: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving languages: {str(e)}"
        )

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint
    """
    try:
        logger.info("Health check requested")
        return HealthResponse(
            success=True,
            status="healthy"
        )
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}", exc_info=True)
        return HealthResponse(
            success=False,
            status="unhealthy"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)