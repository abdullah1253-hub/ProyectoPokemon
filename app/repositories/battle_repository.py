from flask import session

from app.models.battle import Battle


SESSION_KEY = "battle"


def get_battle() -> Battle | None:
    data = session.get(SESSION_KEY)
    if not data:
        return None

    try:
        return Battle.from_dict(data)
    except (KeyError, TypeError, ValueError):
        # Discard a corrupted or outdated battle stored in the session.
        session.pop(SESSION_KEY, None)
        return None


def save_battle(battle: Battle) -> None:
    session[SESSION_KEY] = battle.to_dict()


def clear_battle() -> None:
    session.pop(SESSION_KEY, None)
