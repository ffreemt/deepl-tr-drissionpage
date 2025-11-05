from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime


class TranslationRequest(BaseModel):
    text: str = Field(..., description="Text to be translated", min_length=1, max_length=5000)
    from_lang: str = Field(..., description="Source language code (DeepL format)")
    to_lang: str = Field(..., description="Target language code (DeepL format)")

    @validator('from_lang', 'to_lang')
    def validate_language_code(cls, v):
        if not v or len(v) != 2:
            raise ValueError('Language code must be 2 characters long')
        return v.upper()


class TranslationResponse(BaseModel):
    success: bool = Field(True, description="Translation success status")
    translated_text: str = Field(..., description="Translated text")
    source_lang: str = Field(..., description="Source language code")
    target_lang: str = Field(..., description="Target language code")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Translation timestamp")
    error_message: Optional[str] = Field(None, description="Error message if translation failed")


class ErrorResponse(BaseModel):
    success: bool = Field(False, description="Request success status")
    error_message: str = Field(..., description="Error description")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")


class LanguageResponse(BaseModel):
    success: bool = Field(True, description="Request success status")
    languages: dict = Field(..., description="Supported languages")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")


class HealthResponse(BaseModel):
    success: bool = Field(True, description="Health check success")
    status: str = Field("healthy", description="Service status")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Health check timestamp")