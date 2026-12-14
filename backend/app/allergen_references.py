"""Referensi nomenklatur lokal. Tidak digunakan untuk keputusan klinis."""
import json
from pathlib import Path

REGISTRY = json.loads(
    Path(__file__).with_name("data").joinpath("allergen_references.json").read_text(encoding="utf-8")
)
SPECIES_EXAMPLES = {
    "Ikan Tuna": "tuna sirip kuning",
    "Jeruk": "jeruk manis",
    "Pisang": "pisang Musa acuminata",
}


def protein_reference(name, ingredients=None):
    key = " ".join(name.split()).casefold()
    name = next((n for n in REGISTRY["foods"] if n.casefold() == key), None)
    if not name:
        return {"scope": "unknown", "proteins": [], "species": None}
    entry = REGISTRY["foods"][name]
    composition = " ".join((ingredients or "").split()).casefold()
    if composition and composition != key:
        # Informasi pustaka terpisah dari kandungan aktual produk.
        return {"scope": "unverified", "proteins": [], "species": None,
                "catalog_reference": protein_reference(name)}
    example = SPECIES_EXAMPLES.get(name)
    return {
        "scope": "species_example" if example else "ingredient_reference",
        "example": example,
        "species": entry["species"],
        "checked": REGISTRY["checked"],
        "version": REGISTRY["version"],
        "clinical_review": "pending",
        "proteins": [
            {"code": p["code"], "name": p["name"],
             "url": f'https://allergen.org/viewallergen.php?aid={p["aid"]}'}
            for p in entry["proteins"]
        ],
    }
