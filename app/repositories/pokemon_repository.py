import json
from pathlib import Path


class PokemonRepository:
    def __init__(self):
        self.file_path = Path(__file__).resolve().parent.parent.parent / "data" / "pokemons-competitive.json"
        self._cache = None

    def get_all(self) -> list[dict]:
        if self._cache is None:
            if not self.file_path.exists():
                self._cache = []
            else:
                try:
                    with self.file_path.open("r", encoding="utf-8") as f:
                        self._cache = json.load(f)
                except (OSError, ValueError):
                    self._cache = []
        return self._cache
