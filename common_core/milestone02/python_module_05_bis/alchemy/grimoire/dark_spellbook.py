from .dark_validator import dark_validate_ingredients


def dark_spell_allowed_ingredients() -> list[str]:
    return ["bats", "frogs", "arsenic", "eyeball"]


def dark_spell_record(spell_name: str, ingredients: str) -> str:
    verdict: str = dark_validate_ingredients(ingredients)
    if "INVALID" in verdict:
        return f"Dark spell rejected: {spell_name} ({verdict})"
    return f"Dark spell recorded: {spell_name} ({verdict})"
