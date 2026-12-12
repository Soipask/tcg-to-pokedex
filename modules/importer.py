from .io import safe_open, seek_last_line
from modules.models import SetInfo, CardInfo

def import_sets(path = "data/exports/sets.txt"):
    dict = {}
    with safe_open(path, "r") as set_names_file:
        for line in set_names_file:
            data = line.split(";")
            dict[data[2]] = SetInfo(data[0], data[1], data[2], data[3])

    return dict

def import_cards_from_set(set_number : int, path = "data/exports/cards.txt"):
    dict = {}
    with safe_open(path, "r") as card_files:
        for line in card_files:
            data = line.strip("\n").split(";")
            if (data[-1] == set_number):
                dict[data[1]] = (CardInfo(data[0], data[1], data[-1]))
    
    return dict

def get_last_card_id(path = "data/exports/cards.txt"):
    line = seek_last_line(path)
    return line.split(";")[0]