import random

from app.models.battle import Battle
from app.models.pokemon import Pokemon


def create_battle(trainer: str, user_pokemon: dict, rival_pokemon: dict) -> Battle:
    user = Pokemon.from_dict(user_pokemon)
    rival = Pokemon.from_dict(rival_pokemon)

    moves = user.moves
    user.moves = random.sample(moves, 4) if len(moves) >= 4 else moves

    return Battle(
        participants=[
            {"trainer": trainer, "pokemon": user.to_dict()},
            {"trainer": "CPU", "pokemon": rival.to_dict()},
        ]
    )
