from .light_validator import validate_ingredients


def light_spell_allowed_ingredients() -> list[str]:
    return ["earth", "air", "fire", "water"]


def light_spell_record(spell_name: str, ingredients: str) -> str:
    text = validate_ingredients(ingredients)
    if text.endswith("- VALID"):
        return f"Spell recorded: {spell_name} ({text})"
    return f"Spell rejected: {spell_name} ({text})"
