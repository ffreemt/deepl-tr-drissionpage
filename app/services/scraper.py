import logging
import random
import time
from DrissionPage import ChromiumPage, ChromiumOptions

# Configure logging
logger = logging.getLogger(__name__)

class DeepLScraper:
    def __init__(self, headless: bool = True):
        # Store headless setting for reinitialization
        self._headless = headless

        try:
            # Try the simplest initialization first
            logger.info(f"Attempting to initialize browser (headless={headless})")

            # Method 1: Simple ChromiumPage() initialization
            try:
                self.page = ChromiumPage()
                logger.info("Simple ChromiumPage initialization successful")
                self._temp_dir = None

                # Set headless mode after initialization if requested
                if headless:
                    try:
                        # Try different ways to set headless mode
                        if hasattr(self.page.browser, 'set'):
                            if hasattr(self.page.browser.set, 'headless'):
                                self.page.browser.set.headless(True)
                                logger.info("Set headless mode successfully")
                            else:
                                logger.warning("Headless mode not available via browser.set.headless")
                        else:
                            logger.warning("Browser setter not available")
                    except Exception as e:
                        logger.warning(f"Could not set headless mode: {e}")
                        # Continue with visible browser
                return

            except Exception as e:
                logger.warning(f"Simple initialization failed: {e}")

            # Method 2: Try with basic ChromiumOptions
            try:
                browser_opts = ChromiumOptions()
                if headless:
                    browser_opts.headless(True)

                # Only add essential arguments
                browser_opts.set_argument('--no-sandbox')
                browser_opts.set_argument('--disable-dev-shm-usage')
                browser_opts.ignore_certificate_errors(True)

                self.page = ChromiumPage(addr_or_opts=browser_opts)
                logger.info("Basic ChromiumOptions initialization successful")
                self._temp_dir = None
                return

            except Exception as e:
                logger.warning(f"Basic ChromiumOptions initialization failed: {e}")

            # Method 3: Try with explicit Chrome path as last resort
            try:
                import tempfile
                import os

                browser_opts = ChromiumOptions()

                # Try to find Chrome in common locations
                chrome_paths = [
                    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                    os.path.expanduser(r"~\AppData\Local\Google\Chrome\Application\chrome.exe")
                ]

                chrome_path = None
                for path in chrome_paths:
                    if os.path.exists(path):
                        chrome_path = path
                        break

                if chrome_path:
                    browser_opts.set_browser_path(chrome_path)
                    logger.info(f"Using Chrome path: {chrome_path}")
                else:
                    logger.warning("Chrome executable not found in common locations")

                if headless:
                    browser_opts.headless(True)

                browser_opts.set_argument('--no-sandbox')
                browser_opts.set_argument('--disable-dev-shm-usage')
                browser_opts.set_argument('--disable-gpu')
                browser_opts.ignore_certificate_errors(True)

                # Create temporary user data directory
                temp_dir = tempfile.mkdtemp(prefix='deepl_scraper_')
                browser_opts.set_user_data_path(temp_dir)

                self.page = ChromiumPage(addr_or_opts=browser_opts)
                self._temp_dir = temp_dir
                logger.info("Explicit Chrome path initialization successful")
                return

            except Exception as e:
                logger.error(f"Explicit Chrome path initialization failed: {e}")
                if '_temp_dir' in locals():
                    import shutil
                    shutil.rmtree(_temp_dir, ignore_errors=True)

            # If all methods failed, raise the last exception
            raise Exception("All browser initialization methods failed")

        except Exception as e:
            logger.error(f"Failed to initialize browser: {e}")
            raise
        self.base_url = "https://www.deepl.com"
        self.translator_url = f"{self.base_url}/translator"

    @staticmethod
    def _create_minimal_browser(headless: bool = True, port: int = None) -> ChromiumPage:
        """
        Alternative minimal browser initialization for debugging
        Uses the simplest possible configuration
        """
        try:
            if port:
                # Simple port-based initialization
                page = ChromiumPage(port)
            else:
                # Most basic initialization - let DrissionPage handle everything
                page = ChromiumPage()

            if headless:
                # Try to set headless mode after initialization if possible
                try:
                    # This might not work on all versions but worth trying
                    page.browser.set.headless(True)
                except Exception as e:
                    logger.warning(f"Could not set headless mode post-initialization: {e}")

            return page

        except Exception as e:
            logger.error(f"Minimal browser initialization failed: {e}")
            raise

    def _apply_random_delay(self):
        delay = random.uniform(2, 8)
        logger.info(f"Applying random delay of {delay:.2f} seconds")
        time.sleep(delay)

    def translate(self, text: str, from_lang: str, to_lang: str) -> str:
        """Translate text using DeepL web interface with URL-based approach"""
        max_retries = 2

        for attempt in range(max_retries):
            try:
                logger.info(f"Translation attempt {attempt + 1}/{max_retries}: '{text}' from {from_lang} to {to_lang}")

                # Check browser connection
                try:
                    _ = self.page.url
                except Exception as e:
                    logger.warning(f"Browser connection lost, reinitializing: {e}")
                    self._reinitialize_browser()

                # Use DeepL's URL format with hash parameters
                url = f"https://www.deepl.com/translator#{from_lang.lower()}/{to_lang.lower()}/{text}"
                logger.info(f"Navigating to: {url}")

                self.page.get(url)
                self._apply_random_delay()

                # Wait for page to load and translation to appear
                time.sleep(8)

                current_url = self.page.url
                page_title = self.page.title
                logger.info(f"After navigation - URL: {current_url}, Title: {page_title}")

                # Handle cookie consent if present
                try:
                    # Look for common cookie consent buttons
                    cookie_selectors = [
                        'button[aria-label*="Accept"]',
                        'button[data-testid="cookie-accept"]',
                        'button:contains("Accept")',
                        'button:contains(" Agree")',
                        '.cookie-consent button'
                    ]

                    for selector in cookie_selectors:
                        try:
                            cookie_btn = self.page.ele(selector, timeout=2)
                            if cookie_btn:
                                cookie_btn.click()
                                logger.info("Accepted cookies")
                                time.sleep(3)
                                break
                        except:
                            continue
                except Exception as e:
                    logger.debug(f"No cookie handling needed: {e}")

                # Modern DeepL approach - look for the translation output areas
                translation_selectors = [
                    # Modern DeepL selectors (2024+)
                    '[data-testid="translator-target-input"]',
                    '[data-testid="translator-target-input"] div[contenteditable="true"]',
                    '[data-testid="translator-target-input"] textarea',
                    '#target-dummydiv',
                    '[d-testid="translator-target-input"]',
                    # Fallback selectors
                    'textarea[placeholder*="translation"]',
                    'div[contenteditable="true"]:last-child',
                    '.lmt__textarea_container:last-child textarea',
                    '.lmt__textarea_container:last-child div[contenteditable="true"]'
                ]

                # Try each selector with timeout
                for selector in translation_selectors:
                    try:
                        logger.info(f"Trying selector: {selector}")
                        result_elem = self.page.ele(selector, timeout=3)
                        if result_elem:
                            result_text = result_elem.text.strip()
                            logger.info(f"Found text with '{selector}': '{result_text}'")

                            # Validate the result
                            if (result_text and
                                result_text != text and
                                len(result_text) > 1 and
                                result_text.lower() != from_lang.lower()):
                                logger.info(f"✓ Translation successful: '{result_text}'")
                                return result_text
                            else:
                                logger.info(f"Text found but not valid translation: '{result_text}'")
                    except Exception as e:
                        logger.debug(f"Selector '{selector}' failed: {e}")
                        continue

                # If direct selectors don't work, try to find by analyzing page structure
                logger.info("Direct selectors failed, trying page analysis...")

                # Look for any textarea or contenteditable div that might contain translation
                all_textareas = self.page.eles('tag:textarea')
                all_editable_divs = self.page.eles('@contenteditable=true')

                logger.info(f"Found {len(all_textareas)} textareas and {len(all_editable_divs)} editable divs")

                # Check textareas
                for i, textarea in enumerate(all_textareas):
                    try:
                        text_content = textarea.text.strip()
                        logger.info(f"Textarea {i}: '{text_content}'")
                        if (text_content and
                            text_content != text and
                            len(text_content) > 1 and
                            text_content.lower() != from_lang.lower()):
                            logger.info(f"✓ Found translation in textarea {i}: '{text_content}'")
                            return text_content
                    except:
                        continue

                # Check editable divs
                for i, div in enumerate(all_editable_divs):
                    try:
                        text_content = div.text.strip()
                        logger.info(f"Editable div {i}: '{text_content}'")
                        if (text_content and
                            text_content != text and
                            len(text_content) > 1 and
                            text_content.lower() != from_lang.lower()):
                            logger.info(f"✓ Found translation in editable div {i}: '{text_content}'")
                            return text_content
                    except:
                        continue

                # Last resort: look for any text that looks like a translation
                logger.warning("Could not find translation in standard elements, searching page content...")

                # Simple heuristic: look for Spanish-like text if translating to Spanish
                if to_lang.upper() == 'ES':
                    elements_with_text = self.page.eles('tag:*')
                    for elem in elements_with_text[:100]:  # Limit to first 100 elements
                        try:
                            elem_text = elem.text.strip()
                            if (elem_text and
                                len(elem_text) >= len(text) * 0.7 and
                                any(char in elem_text for char in 'ñáéíóú¿¡') and  # Spanish characters
                                elem_text.lower() != text.lower()):
                                logger.info(f"✓ Found potential Spanish translation: '{elem_text}'")
                                return elem_text
                        except:
                            continue

                logger.error(f"No translation found on attempt {attempt + 1}")

                if attempt < max_retries - 1:
                    logger.info("Waiting before retry...")
                    time.sleep(5)

            except Exception as e:
                logger.error(f"Translation attempt {attempt + 1} failed with error: {e}")
                import traceback
                logger.error(traceback.format_exc())

                if attempt < max_retries - 1:
                    logger.info("Waiting before retry...")
                    time.sleep(5)

        logger.error(f"All {max_retries} translation attempts failed for text: '{text}'")
        return ""

    def _reinitialize_browser(self):
        """Reinitialize the browser connection after disconnection"""
        logger.info("Reinitializing browser connection")
        try:
            # Close existing page if it exists
            if hasattr(self, 'page') and self.page:
                try:
                    self.page.quit()
                except Exception:
                    pass
        except:
            pass

        # Reinitialize using the same pattern as __init__
        try:
            browser_opts = ChromiumOptions()

            # Set Chrome path explicitly
            chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
            browser_opts.set_browser_path(chrome_path)

            # Set headless mode
            if hasattr(self, '_headless') and self._headless:
                browser_opts.headless(True)

            # Add essential arguments
            browser_opts.set_argument('--no-sandbox')
            browser_opts.set_argument('--disable-dev-shm-usage')
            browser_opts.set_argument('--disable-gpu')
            browser_opts.set_argument('--disable-background-timer-throttling')
            browser_opts.set_argument('--disable-backgrounding-occluded-windows')
            browser_opts.set_argument('--disable-renderer-backgrounding')
            browser_opts.ignore_certificate_errors(True)

            # Create new temporary user data directory
            import tempfile
            temp_dir = tempfile.mkdtemp(prefix='deepl_scraper_reinit_')
            browser_opts.set_user_data_path(temp_dir)

            self.page = ChromiumPage(addr_or_opts=browser_opts)
            self._temp_dir = temp_dir  # Update temp directory reference
            logger.info("Browser reinitialized successfully")

        except Exception as e:
            logger.error(f"Failed to reinitialize browser: {e}")
            # Clean up temp directory on failure
            if '_temp_dir' in locals():
                import shutil
                shutil.rmtree(_temp_dir, ignore_errors=True)
            raise

    def close(self):
        """Close browser and clean up temporary files"""
        try:
            if hasattr(self, 'page') and self.page:
                self.page.quit()
        except:
            pass

        # Clean up temporary directory
        if hasattr(self, '_temp_dir') and self._temp_dir is not None:
            try:
                import shutil
                shutil.rmtree(self._temp_dir, ignore_errors=True)
                logger.info(f"Cleaned up temporary directory: {self._temp_dir}")
            except Exception as e:
                logger.warning(f"Failed to clean up temporary directory: {e}")

if __name__ == '__main__':
    scraper = DeepLScraper(headless=False)
    translated_text = scraper.translate("Hello, world!", "EN", "ES")
    print(f"Translated text: {translated_text}")
    scraper.close()
