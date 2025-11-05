import logging
import random
import time
from drissionpage import ChromiumPage

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class DeepLScraper:
    def __init__(self, headless: bool = True):
        self.page = ChromiumPage(headless=headless)
        self.base_url = "https://www.deepl.com/translator"

    def _apply_random_delay(self):
        delay = random.uniform(2, 8)
        logging.info(f"Applying random delay of {delay:.2f} seconds")
        time.sleep(delay)

    def translate(self, text: str, from_lang: str, to_lang: str) -> str:
        url = f"{self.base_url}#{from_lang}/{to_lang}/{text}"
        try:
            self.page.get(url)
            self._apply_random_delay()

            # Wait for the translation to appear
            self.page.wait.ele_loaded('d-textarea')

            translated_element = self.page.ele('d-textarea', timeout=15)

            if translated_element:
                return translated_element.text
            else:
                logging.error("Could not find translated text element")
                return ""

        except Exception as e:
            logging.error(f"An error occurred during translation: {e}")
            return ""

    def close(self):
        self.page.quit()

if __name__ == '__main__':
    scraper = DeepLScraper(headless=False)
    translated_text = scraper.translate("Hello, world!", "EN", "ES")
    print(f"Translated text: {translated_text}")
    scraper.close()
