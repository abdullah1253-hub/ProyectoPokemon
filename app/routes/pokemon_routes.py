from flask import Blueprint, render_template, request, redirect, url_for, session

from app.models.battle import BattleError
from app.repositories import battle_repository
from app.services import battle_service, pokemon_service
from app.utils.decorators import trainer_required

pokemon_bp = Blueprint('pokemon', __name__)


@pokemon_bp.route('/pokemons/', methods=['GET', 'POST'])
@trainer_required
def listado():
    trainer = session.get('trainer')

    starter_error = None

    if request.method == 'POST':
        starter_name = request.form.get('starter_name', '').strip().lower()
        found_pokemon = pokemon_service.get_pokemon_by_name(starter_name)

        if not found_pokemon:
            starter_error = "Este Pokémon no existe. Revisa el nombre."
        else:
            try:
                rival_pokemon = pokemon_service.get_random_rival(starter_name)
                battle = battle_service.create_battle(trainer, found_pokemon, rival_pokemon)
                battle_repository.save_battle(battle)
            except (KeyError, TypeError, ValueError):
                starter_error = "No se pudo crear la batalla. Revisa los datos del Pokémon."
            else:
                session.pop('rival_pokemon', None)
                session.pop('user_moves', None)
                return redirect(url_for('pokemon.battle'))

    search_name = request.args.get('name', '').strip().lower()
    search_type = request.args.get('type', '').strip().lower()

    filtered = pokemon_service.filter_pokemons(search_name, search_type)
    all_types = pokemon_service.get_all_types()

    return render_template(
        'listado.html',
        pokemons=filtered,
        all_types=all_types,
        proyecto="Batallas Pokemon",
        trainer=trainer,
        starter_error=starter_error
    )


@pokemon_bp.route('/pokemons/<int:id>/')
@trainer_required
def detalle(id):
    trainer = session.get('trainer')

    pokemon = pokemon_service.get_pokemon_by_id(id)
    if not pokemon:
        return "Pokemon not found", 404

    return render_template('detalle.html', pokemon=pokemon, proyecto="ProyectoPokemon", trainer=trainer)


@pokemon_bp.route('/battle', methods=['GET', 'POST'])
@trainer_required
def battle():
    trainer = session.get('trainer')
    battle_state = battle_repository.get_battle()
    if battle_state is None:
        return redirect(url_for('pokemon.listado'))

    error = None

    if request.method == 'POST':
        move_name = request.form.get('move', '').strip()

        try:
            battle_state.attack(move_name)
        except BattleError as exc:
            error = str(exc)
        else:
            battle_repository.save_battle(battle_state)
            return redirect(url_for('pokemon.battle'))

    user_pokemon = battle_state.participants[0]["pokemon"]
    rival_pokemon = battle_state.participants[1]["pokemon"]

    winner_name = None
    if battle_state.winner is not None:
        winner_name = battle_state.participants[battle_state.winner]["pokemon"]["name"]

    return render_template(
        'battle.html',
        trainer=trainer,
        user_pokemon=user_pokemon,
        rival_pokemon=rival_pokemon,
        rival_trainer=battle_state.participants[1]["trainer"],
        user_moves=user_pokemon.get("moves", []),
        user_hp=battle_state.current_hp(0),
        rival_hp=battle_state.current_hp(1),
        battle_log=battle_state.log(),
        battle_over=battle_state.is_over(),
        winner=battle_state.winner,
        winner_name=winner_name,
        error=error,
        proyecto="Batallas Pokemon"
    )


@pokemon_bp.route('/battle/new', methods=['POST'])
@trainer_required
def battle_new():
    current_battle = battle_repository.get_battle()
    if current_battle is None:
        return redirect(url_for('pokemon.listado'))

    starter_name = current_battle.participants[0].get("pokemon", {}).get("name")
    if not starter_name:
        return redirect(url_for('pokemon.listado'))

    user_pokemon = pokemon_service.get_pokemon_by_name(starter_name)
    if not user_pokemon:
        return redirect(url_for('pokemon.listado'))

    current_rival_name = current_battle.participants[1].get("pokemon", {}).get("name")

    try:
        rival_pokemon = pokemon_service.get_random_rival(
            starter_name,
            exclude_name=current_rival_name
        )
        new_battle = battle_service.create_battle(session.get('trainer'), user_pokemon, rival_pokemon)
        battle_repository.save_battle(new_battle)
    except (KeyError, TypeError, ValueError):
        return redirect(url_for('pokemon.listado'))

    return redirect(url_for('pokemon.battle'))
