import time

from modules.matcher import Matcher
from modules.scraper import CardScraper
from modules.utils import time_lapsed
from modules.parser import parse_name, initialize_special_chars
from modules.exporter import export_sets_write, export_cards_write
from modules.importer import import_sets, import_cards_from_set, get_last_card_id
from modules.models import SetInfo, CardInfo

def filter_sets(scraped_sets : list[SetInfo], saved_sets : dict[str, SetInfo]):
    # Check scraped vs saved sets to get what needs to be downloaded (promo should have separate logic)
    list = []
    for set in scraped_sets:
        if set.title not in saved_sets:
            list.append(set)

    return list

def get_last_promo_set(saved_sets : dict[str, SetInfo]):
    last_promo = (None, -1)
    for set_title, set in saved_sets.items():
        if "promo" in set_title.lower() and set.series.lower().strip(" series") in set_title.lower() and int(set.id) > last_promo[1]:
            last_promo = (set, int(set.id))
    
    # No promo set was already in the saved data
    return last_promo[0]

def filter_promos(scraped_promos : list[CardInfo], saved_promos : dict[str, CardInfo]):
    # Check scraped vs saved sets to get what needs to be downloaded
    list = []
    for promo in scraped_promos:
        if promo.card_title not in saved_promos:
            list.append(promo)

    return list

def renumber_new_sets(sets : list[SetInfo], new_first_id : int):
    for i in range(len(sets)):
        sets[i].id = new_first_id + i

def renumber_new_cards(cards : list[CardInfo], new_first_id : int):
    for i in range(len(cards)):
        cards[i].id = new_first_id + i

start_time = time.time()
print(f"{time.localtime().tm_hour:02d}:{time.localtime().tm_min:02d}:{time.localtime().tm_sec:02d}")

print("Started scraping...")

saved_sets = import_sets()

scraper = CardScraper()
scraped_sets = scraper.get_sets()

# Filter only needed sets
sets = filter_sets(scraped_sets, saved_sets)
renumber_new_sets(sets, len(saved_sets))

initialize_special_chars()

# Scrape cards
cards = scraper.get_cards(sets)

# Handle newly added cards from promo sets
last_promo_set = get_last_promo_set(saved_sets)
last_promo_cards = import_cards_from_set(last_promo_set.id)

if last_promo_set is not None:
    all_promo_cards = scraper.get_cards([last_promo_set])

new_promos = filter_promos(all_promo_cards, last_promo_cards)

for promo_card in new_promos:
    cards.append(promo_card)

print("Finished scraping")
scraper.dispose()

id = get_last_card_id()
renumber_new_cards(cards, int(id) + 1)

# Match cards to pokémon names
print("Starting matching...")

matcher = Matcher()
for card in cards:
    parse_name(card)
    matcher.match(card)

print("Finished matching")

# Export
print("Started exporting...")

export_sets_write(sets, "data/exports/new_sets.txt")
export_cards_write(cards, "data/exports/new_cards.txt")

end_time = time.time()
print(f"Finished in: ")
time_lapsed(start_time, end_time)