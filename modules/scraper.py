from selenium.webdriver.chrome.options import Options
from selenium import webdriver
from selenium.webdriver.common.by import By
import time

from modules.models import CardInfo, SetInfo

class CardScraper:
    TOPPS_NAME = "topps"

    def __init__(self):
        self.options = Options()
        self.options.add_experimental_option('excludeSwitches', ['enable-logging'])
        self.options.add_argument('--headless')
        self.options.add_argument("--log-level=3")

        self.driver = webdriver.Chrome(options=self.options)
        
    def get_sets(self) -> list[SetInfo]:
        self.driver.get("https://www.pokellector.com/sets")

        sets_element = self.driver.find_element(By.ID, "columnLeft")
        series_names = sets_element.find_elements(By.CLASS_NAME, "set")
        series_listing = sets_element.find_elements(By.CLASS_NAME, "buttonlisting")

        sets = []
        index = 0
        for i in range(len(series_names) - 1, -1, -1):
            series_name = series_names[i].accessible_name

            if self.TOPPS_NAME in series_name.lower():
                continue
                
            listing = series_listing[i]
            set_names = listing.find_elements(By.CLASS_NAME, "button")
            for j in range(len(set_names) -1, -1, -1):
                set_name = set_names[j]
                title = set_name.get_attribute("title")[:-4]
                url = set_name.get_attribute("href")
                
                set = SetInfo(index, series_name, title, url)
                sets.append(set)

                index += 1
        
        return sets
    
    def is_set_unreleased(self, card_listings) -> bool:
        ''' Checks if set is unreleased '''
        # Set is unreleased or new if:
        #  it has div with class setinfo two siblings ago (because there's one more div between them)
        div_2_before = card_listings.find_element(
            By.XPATH,
            "preceding-sibling::div[2]"
        )

        if "setinfo" not in div_2_before.get_attribute("class"):
            return False
        
        #  and the set before has a certain text
        preceding_div = card_listings.find_element(
            By.XPATH,
            "preceding-sibling::div[1]"
        )

        if "new or unreleased set" not in preceding_div.text.lower():
            return False
        
        return True
    
    def get_cards(self, sets: list[SetInfo]) -> list[CardInfo]:
        id = 0
        cards = []
        skipped_sets = []
        for set in sets:
            last_exception = None

            skip_set = False
            for attempt in range(5):

                try:
                    self.driver.get(set.url)

                    card_listings = self.driver.find_element(By.CLASS_NAME, "cardlisting")
                    card_names = card_listings.find_elements(By.CSS_SELECTOR, "div.card")

                    if (self.is_set_unreleased(card_listings)):
                        skipped_sets.append(set)
                        skip_set = True

                    break

                except Exception as e:
                    last_exception = e

                    print(f"[{attempt + 1}/5] Failed loading {set.url}")
                    print(e)

                    time.sleep(2)

            else:
                raise RuntimeError(
                    f"Failed loading set after 5 attempts: {set.url}"
                ) from last_exception

            if skip_set:
                continue
            
            for card in card_names:
                card_title = card.find_element(By.TAG_NAME, "a").get_attribute("title")
                card = CardInfo(id=id, card_title=card_title, set_id=set.id)
                cards.append(card)
                id += 1
        
        for set in skipped_sets:
            sets.remove(set)

        return cards
    
    def dispose(self):
        self.driver.quit()