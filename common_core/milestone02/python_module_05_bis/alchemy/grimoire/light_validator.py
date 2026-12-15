def validate_ingredients(ingredients: str) -> str:
    from alchemy.grimoire.light_spellbook import (
        light_spell_allowed_ingredients,
    )

    allowed: list[str] = light_spell_allowed_ingredients()
    lowered: str = ingredients.lower()
    for ingredient in allowed:
        if ingredient in lowered:
            return f"{ingredients} - VALID"
    return f"{ingredients} - INVALID"
