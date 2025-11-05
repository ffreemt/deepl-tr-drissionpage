# DeepL supported languages configuration
SUPPORTED_LANGUAGES = {
    'auto': 'Auto-detect',
    'BG': 'Bulgarian',
    'CS': 'Czech',
    'DA': 'Danish',
    'DE': 'German',
    'EL': 'Greek',
    'EN': 'English',
    'ES': 'Spanish',
    'ET': 'Estonian',
    'FI': 'Finnish',
    'FR': 'French',
    'HU': 'Hungarian',
    'ID': 'Indonesian',
    'IT': 'Italian',
    'JA': 'Japanese',
    'KO': 'Korean',
    'LT': 'Lithuanian',
    'LV': 'Latvian',
    'NB': 'Norwegian (Bokmål)',
    'NL': 'Dutch',
    'PL': 'Polish',
    'PT': 'Portuguese',
    'RO': 'Romanian',
    'RU': 'Russian',
    'SK': 'Slovak',
    'SL': 'Slovenian',
    'SV': 'Swedish',
    'TR': 'Turkish',
    'UK': 'Ukrainian',
    'ZH': 'Chinese'
}

# Language pairs that are commonly used
COMMON_LANGUAGE_PAIRS = [
    ('EN', 'ZH'),
    ('EN', 'ES'),
    ('EN', 'FR'),
    ('EN', 'DE'),
    ('EN', 'JA'),
    ('EN', 'KO'),
    ('ZH', 'EN'),
    ('ES', 'EN'),
    ('FR', 'EN'),
    ('DE', 'EN'),
    ('JA', 'EN'),
    ('KO', 'EN')
]

def is_language_supported(lang_code: str) -> bool:
    """Check if a language code is supported."""
    return lang_code.upper() in SUPPORTED_LANGUAGES

def get_language_name(lang_code: str) -> str:
    """Get the full name of a language from its code."""
    return SUPPORTED_LANGUAGES.get(lang_code.upper(), 'Unknown')

def validate_language_pair(from_lang: str, to_lang: str) -> bool:
    """Validate that both language codes are supported."""
    return (is_language_supported(from_lang) and
            is_language_supported(to_lang) and
            from_lang.upper() != to_lang.upper())