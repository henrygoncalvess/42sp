from .dark_spellbook import dark_spell_allowed_ingredients

DARK_ALLOWED: list[str] = dark_spell_allowed_ingredients()


def dark_validate_ingredients(ingredients: str) -> str:
    lowered: str = ingredients.lower()
    for ingredient in DARK_ALLOWED:
        if ingredient in lowered:
            return f"{ingredients} - VALID"
    return f"{ingredients} - INVALID"
