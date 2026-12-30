"""Online catalogue queries used while a device prepares its offline copy."""
import re
import unicodedata

ALIASES = {
    "partilha": "coleta fraterna",
    "ato penintencial": "ato penitencial",
    "saudacao a trindade": "saudacao a santissima trindade",
}

def fold(value):
    return "".join(char for char in unicodedata.normalize("NFD", str(value or ""))
                   if unicodedata.category(char) != "Mn").lower()

def label_key(value):
    key = re.sub(r"\s+", " ", re.sub(r"[-–—]", " ", re.sub(r"[’'‘]", "", fold(value)))).strip()
    return ALIASES.get(key, key)

def song_number(song):
    for field in ("source_index", "id", "number"):
        value = str(song.get(field, "")).strip()
        if re.fullmatch(r"[0-9]+", value):
            return value.lstrip("0") or "0"
    return ""

def search_catalog(songs, query="", filters=None, song_id=None):
    if song_id is not None:
        return [song for song in songs if str(song["id"]) == str(song_id)]
    term = fold(query.strip())
    numeric = bool(re.fullmatch(r"[0-9]+", term))
    wanted = (term.lstrip("0") or "0") if numeric else ""
    labels = [label_key(value) for value in (filters or {}).values() if value]
    matches = []
    for song in songs:
        tags = {label_key(value) for value in
                [song.get("moment"), song.get("season"), *(song.get("tags") or [])] if value}
        if any(label not in tags for label in labels):
            continue
        title = fold(song.get("title", "")).lstrip()
        lyrics = re.sub(r"\[(?:refr[aã]o|estrofe|/?[biu])\]|\*\*", "", song.get("lyrics", ""), flags=re.I)
        lyrics = fold(re.sub(r"\s+", " ", lyrics).strip())
        if numeric:
            rank = 0 if song_number(song) == wanted else -1
        elif not term:
            rank = 0
        elif title.startswith(term):
            rank = 1
        elif term in title:
            rank = 2
        elif term in lyrics:
            rank = 3
        else:
            rank = -1
        if rank >= 0:
            matches.append((rank, title, str(song["id"]), song))
    matches.sort(key=lambda match: match[:3])
    return [match[3] for match in matches]
