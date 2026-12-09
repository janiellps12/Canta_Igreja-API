import json
from pathlib import Path

def removed_song_ids(path=Path(".catalog-removals.json")):
    if not path.exists():
        return set()
    records = json.loads(path.read_text(encoding="utf-8"))
    return {int(key) for key, record in records.items() if key.isdigit() and record.get("song")}

def filtered_indices(indices, removed):
    return [row for row in indices if not row or row[0] not in removed]

def filtered_suggestions(entries, removed):
    result = []
    for entry in entries:
        value = dict(entry)
        value["itens"] = [item for item in entry.get("itens", []) if item.get("id_musica") not in removed]
        if value["itens"]:
            result.append(value)
    return result
