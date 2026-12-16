from ..potions import strength_potion
import alchemy
import elements


def lead_to_gold() -> str:
    return (f"Recipe transmuting Lead to Gold: brew {alchemy.create_air()} i"
            f"and {strength_potion()} mixed with {elements.create_fire()}")
