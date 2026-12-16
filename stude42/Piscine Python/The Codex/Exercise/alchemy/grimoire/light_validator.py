def validate_ingredients(ingredients: str) -> str:
    from .light_spellbook import light_spell_allowed_ingredients
    lsai = light_spell_allowed_ingredients()
    tmp = ingredients.lower()
    for word in lsai:
        if word in tmp:
            return f"{ingredients} - VALID"
    return f"{ingredients} - INVALID"
