import logging
import random
import time
from DrissionPage import ChromiumPage, ChromiumOptions

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class DeepLScraper:
    def __init__(self, headless: bool = True):
        # Configure headless browser using ChromiumOptions
        browser_opts = ChromiumOptions()
        if headless:
            browser_opts.set_argument('--headless')
        self.page = ChromiumPage(addr_or_opts=browser_opts)
        self.base_url = "https://www.deepl.com"
        self.translator_url = f"{self.base_url}/translator"

    def _apply_random_delay(self):
        delay = random.uniform(2, 8)
        logging.info(f"Applying random delay of {delay:.2f} seconds")
        time.sleep(delay)

    def translate(self, text: str, from_lang: str, to_lang: str) -> str:
        # Use simpler URL approach - go to translator page and let it handle the hash
        url = f"{self.translator_url}"
        try:
            self.page.get(url)
            self._apply_random_delay()

            # Debug: print current URL and page title to track redirects
            current_url = self.page.url
            page_title = self.page.title
            logging.info(f"Current URL: {current_url}")
            logging.info(f"Page title: {page_title}")

            # Wait for page to fully load
            time.sleep(5)

            # Check if we got redirected and handle common DeepL behavior
            if "translator" not in page_title.lower() or current_url != url:
                logging.warning(f"Redirected from {url} to {current_url}")
                # Try to continue or navigate back to translator
                if "translator" not in page_title.lower():
                    # Navigate directly to translator page without hash
                    translator_url = self.translator_url
                    self.page.get(translator_url)
                    time.sleep(3)
                    page_title = self.page.title
                    current_url = self.page.url
                    logging.info(f"After redirect - URL: {current_url}, Title: {page_title}")

                    if "translator" not in page_title.lower():
                        logging.error("Could not reach translator page after redirect")
                        return ""

            # Wait for any popups or cookie dialogs and handle them
            try:
                # Look for and accept cookies if there's a cookie dialog
                cookie_accept = self.page.ele('text:/Accept|/Agree|/consent', timeout=3)
                if cookie_accept:
                    cookie_accept.click()
                    time.sleep(2)
                    logging.info("Accepted cookie dialog")
            except:
                pass

            # Wait for page to fully load after any interactions
            time.sleep(3)

            # Now try to set up translation by entering text and selecting languages
            try:
                # Look for language selection elements
                source_lang_selectors = [
                    'select[name="source_lang"]',
                    '[data-testid="source-language-select"]',
                    '[class*="source"] select',
                    'select:first-of-type'
                ]

                target_lang_selectors = [
                    'select[name="target_lang"]',
                    '[data-testid="target-language-select"]',
                    '[class*="target"] select',
                    'select:last-of-type'
                ]

                # Set source language
                source_lang_set = False
                for selector in source_lang_selectors:
                    try:
                        source_select = self.page.ele(selector, timeout=2)
                        if source_select:
                            source_select.select(from_lang)
                            logging.info(f"Set source language to {from_lang}")
                            source_lang_set = True
                            break
                    except:
                        continue

                # Set target language
                target_lang_set = False
                for selector in target_lang_selectors:
                    try:
                        target_select = self.page.ele(selector, timeout=2)
                        if target_select:
                            target_select.select(to_lang)
                            logging.info(f"Set target language to {to_lang}")
                            target_lang_set = True
                            break
                    except:
                        continue

                # Look for text input area
                text_input_selectors = [
                    'textarea[name="text"]',
                    '[data-testid="text-input"]',
                    '[class*="input"] textarea',
                    'textarea:first-of-type',
                    '[contenteditable="true"]'
                ]

                text_entered = False
                for selector in text_input_selectors:
                    try:
                        input_area = self.page.ele(selector, timeout=2)
                        if input_area:
                            input_area.input(text)
                            logging.info(f"Entered text: {text}")
                            text_entered = True
                            break
                    except:
                        continue

                # If we successfully set up everything, look for translate button
                if source_lang_set and target_lang_set and text_entered:
                    # Look for translate button
                    translate_selectors = [
                        'button:text:/Translate|/Translate/',
                        '[data-testid="translate-button"]',
                        '[class*="translate"] button',
                        'button[type="submit"]',
                        'button:contains("translate")'
                    ]

                    for selector in translate_selectors:
                        try:
                            translate_btn = self.page.ele(selector, timeout=2)
                            if translate_btn:
                                translate_btn.click()
                                logging.info("Clicked translate button")
                                time.sleep(5)  # Wait for translation
                                break
                        except:
                            continue

                    # Now try to find translation result
                    translation_selectors = [
                        '[data-testid="translation-result"]',
                        '[class*="result"]',
                        '[class*="target"]',
                        '[class*="output"]',
                        'textarea:last-of-type',
                        '[contenteditable="true"]:last-of-type'
                    ]

                    for selector in translation_selectors:
                        try:
                            result_elem = self.page.ele(selector, timeout=5)
                            if result_elem:
                                result_text = result_elem.text.strip()
                                if result_text and result_text != text:
                                    logging.info(f"Found translation: {result_text}")
                                    return result_text
                        except:
                            continue

            except Exception as e:
                logging.warning(f"Interactive translation failed: {e}")

            # Fallback: try to find translation by examining all text elements
            all_elements = self.page.eles('tag:*')
            logging.info(f"Found {len(all_elements)} total elements")

            # Collect all text elements that might be translations
            candidate_texts = []
            for elem in all_elements:
                try:
                    elem_text = elem.text.strip()
                    # Skip empty text, very short text, or exact matches to input
                    if (elem_text and
                        len(elem_text) > 2 and
                        elem_text.lower() != text.lower() and
                        not elem_text.isdigit() and  # Skip numbers
                        'http' not in elem_text.lower() and  # Skip URLs
                        'privacy' not in elem_text.lower() and  # Skip privacy text
                        'policy' not in elem_text.lower() and  # Skip policy text
                        'cookie' not in elem_text.lower() and  # Skip cookie text
                        'write' not in elem_text.lower() and  # Skip DeepL Write text
                        'sign' not in elem_text.lower() and  # Skip sign in text
                        'login' not in elem_text.lower() and  # Skip login text
                        'translator' not in elem_text.lower() and  # Skip page title text
                        elem_text != page_title):  # Skip exact page title match
                        candidate_texts.append(elem_text)
                except:
                    continue

            # Log candidates for debugging
            logging.info(f"Found {len(candidate_texts)} candidate texts: {candidate_texts[:5]}")

            # Return first reasonable candidate
            for candidate in candidate_texts:
                # Heuristic: translation should be different from input but reasonable length
                if (len(candidate) >= len(text) * 0.5 and
                    len(candidate) <= len(text) * 3):
                    logging.info(f"Selected translation: {candidate}")
                    return candidate

            logging.error("Could not find translated text using any method")
            return ""

        except Exception as e:
            logging.error(f"An error occurred during translation: {e}")
            import traceback
            logging.error(traceback.format_exc())
            return ""

    def close(self):
        self.page.quit()

if __name__ == '__main__':
    scraper = DeepLScraper(headless=False)
    translated_text = scraper.translate("Hello, world!", "EN", "ES")
    print(f"Translated text: {translated_text}")
    scraper.close()
