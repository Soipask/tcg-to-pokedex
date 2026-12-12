import time

from modules.matcher import Matcher
from modules.scraper import CardScraper
from modules.utils import time_lapsed
from modules.parser import parse_name, initialize_special_chars
from modules.exporter import export_sets_write, export_cards_write, export_cards_write_debug

start_time = time.time()
print(f"{time.localtime().tm_hour:02d}:{time.localtime().tm_min:02d}:{time.localtime().tm_sec:02d}")

print("Started scraping...")

scraper = CardScraper()
sets = scraper.get_sets()

initialize_special_chars()

cards = scraper.get_cards(sets)

print("Finished scraping")
scraper.dispose()

print("Starting matching...")

matcher = Matcher()
for card in cards:
    parse_name(card)
    matcher.match(card)

print("Finished matching")
print("Started exporting...")

export_sets_write(sets)
export_cards_write(cards)

end_time = time.time()
print(f"Finished in: ")
time_lapsed(start_time, end_time)