from .io import safe_open
from modules.models import SetInfo, CardInfo

def export_sets_write(sets : list[SetInfo], path = "data/exports/sets.txt"):
    with safe_open(path) as set_names_file:
        for set in sets:
            set_names_file.write(f'{set.id};{set.series};{set.title};{set.url}\n')

def export_cards_write(cards : list[CardInfo], path = "data/exports/cards.txt"):
    with safe_open(path) as master_file:
        master_file.write("ID;Card title;Full card name;Prefix;Suffix;Card #;Pokémon;Set\n")
        
        for card in cards:
            master_file.write(f'{card.id};{card.card_title};{card.full_name};{card.prefix};{card.suffix};{card.card_number};{card.pokemon};{card.set_id}\n')

def export_cards_write_debug(cards : list[CardInfo], path : str, mode : str):
    with safe_open(path, mode) as master_file:
        master_file.write("ID;Card title;Full card name;Prefix;Suffix;Card #;Pokémon;Set\n")
        
        for card in cards:
            master_file.write(f'{card.id};{card.card_title};{card.full_name};{card.prefix};{card.suffix};{card.card_number};{card.pokemon};{card.set_id}\n')