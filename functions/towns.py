import unicodedata

CYRILLIC_TO_LATIN = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "ђ": "dj", "е": "e", "ж": "z",
    "з": "z", "и": "i", "ј": "j", "к": "k", "л": "l", "љ": "lj", "м": "m", "н": "n",
    "њ": "nj", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "ћ": "c", "у": "u",
    "ф": "f", "х": "h", "ц": "c", "ч": "c", "џ": "dz", "ш": "s", "đ": "dj",
}

# Words OCM adds around a town name: "Novi Sad Municipality", "Градска општина Гроцка".
NOISE_WORDS = ("urban municipality", "municipality", "gradska opstina")

TOWN_ALIASES = {"belgrade": "beograd", "belgrad": "beograd"}

# Serbian postal codes 11000-11999 belong to the City of Belgrade.
BELGRADE_POSTCODE_PREFIX = "11"


def normalize_town(text):
    """'  Београд ', 'Belgrade', 'BEOGRAD' -> 'beograd'. Used both when writing and when searching."""
    # 1. no spaces at the ends, lower case
    text = (text or "").strip().lower()
    # 2. Cyrillic (and đ) to Latin
    text = "".join(CYRILLIC_TO_LATIN.get(ch, ch) for ch in text)
    # 3. no diacritics: "č" -> "c" + mark, and the mark is dropped
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    # 4. without noise words, single spaces
    for noise in NOISE_WORDS:
        text = text.replace(noise, " ")
    text = " ".join(text.split())
    # 5. other names of the same town
    return TOWN_ALIASES.get(text, text)


def town_from_address(address):
    """The town we store for a charger: OCM's town text, normalized."""
    town = normalize_town(address.get("Town"))
    # No town in the data: a Belgrade postal code still tells us where it is.
    if not town and (address.get("Postcode") or "").strip().startswith(BELGRADE_POSTCODE_PREFIX):
        return "beograd"
    return town
