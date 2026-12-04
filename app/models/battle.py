import copy
import math
import random
from dataclasses import dataclass, field


class BattleError(Exception):
    """Base exception for battle-related errors."""


class InvalidMoveError(BattleError):
    """Raised when a move does not belong to the user's Pokemon."""


class BattleOverError(BattleError):
    """Raised when an attack is attempted after the battle has ended."""


@dataclass
class Battle:
    participants: list[dict]
    turns: list[dict] = field(default_factory=list)
    winner: int | None = None

    def __post_init__(self):
        if len(self.participants) != 2:
            raise ValueError("A battle must have exactly two participants.")

        for participant in self.participants:
            if "trainer" not in participant or "pokemon" not in participant:
                raise ValueError("Each participant must have a trainer and a pokemon.")

            pokemon = participant["pokemon"]
            if "name" not in pokemon or "max_hp" not in pokemon:
                raise ValueError("Each participant Pokemon must have a name and max_hp.")

            pokemon.setdefault("current_hp", pokemon["max_hp"])

    def current_hp(self, participant: int) -> int:
        if participant not in (0, 1):
            raise ValueError("Participant must be 0 or 1.")
        return self.participants[participant]["pokemon"]["current_hp"]

    def is_over(self) -> bool:
        return self.winner is not None

    def attack(self, move_name: str) -> None:
        if self.is_over():
            raise BattleOverError("The battle is already over.")

        user_pokemon = self.participants[0]["pokemon"]
        move = self._find_move(user_pokemon, move_name)
        if move is None:
            raise InvalidMoveError(
                f"{move_name!r} is not a move of {user_pokemon['name']}."
            )

        self._execute_turn(0, move)

        if not self.is_over():
            rival_pokemon = self.participants[1]["pokemon"]
            rival_moves = rival_pokemon.get("moves", [])
            if rival_moves:
                self._execute_turn(1, random.choice(rival_moves))

    def log(self) -> list[str]:
        messages = []

        for turn in self.turns:
            attacker = self.participants[turn["attacker"]]["pokemon"]
            defender = self.participants[1 - turn["attacker"]]["pokemon"]

            if turn["hit"]:
                messages.append(
                    f"{attacker['name']} used {turn['move']} and dealt "
                    f"{turn['damage']} damage. {defender['name']} has "
                    f"{turn['remaining_hp']} HP left."
                )
            else:
                messages.append(
                    f"{attacker['name']} used {turn['move']} but it missed. "
                    f"{defender['name']} has {turn['remaining_hp']} HP left."
                )

        if self.is_over():
            winner = self.participants[self.winner]["pokemon"]
            messages.append(f"{winner['name']} wins the battle!")

        return messages

    def to_dict(self) -> dict:
        return {
            "participants": self.participants,
            "turns": self.turns,
            "winner": self.winner,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Battle":
        return cls(
            participants=copy.deepcopy(data["participants"]),
            turns=copy.deepcopy(data.get("turns", [])),
            winner=data.get("winner"),
        )

    @staticmethod
    def _find_move(pokemon: dict, move_name: str) -> dict | None:
        if not move_name:
            return None

        target = move_name.strip().lower()
        for move in pokemon.get("moves", []):
            if move.get("name", "").lower() == target:
                return move
        return None

    def _execute_turn(self, attacker_index: int, move: dict) -> None:
        defender_index = 1 - attacker_index
        defender = self.participants[defender_index]["pokemon"]

        accuracy = move.get("accuracy")
        hit = accuracy is None or random.randint(1, 100) <= accuracy
        damage = 0

        if hit:
            max_hp = defender["max_hp"]
            minimum_damage = max(1, math.ceil(max_hp * 0.15))
            maximum_damage = max(minimum_damage, math.floor(max_hp * 0.30))
            damage = random.randint(minimum_damage, maximum_damage)
            defender["current_hp"] = max(0, defender["current_hp"] - damage)

        self.turns.append(
            {
                "number": len(self.turns) + 1,
                "attacker": attacker_index,
                "move": move["name"],
                "hit": hit,
                "damage": damage,
                "remaining_hp": defender["current_hp"],
            }
        )

        if defender["current_hp"] <= 0:
            self.winner = attacker_index
