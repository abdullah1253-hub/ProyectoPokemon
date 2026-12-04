# Proyecto Pokémon - Fase 5

Aplicación web desarrollada con Flask y estructurada en una arquitectura por capas. Incluye autenticación mediante sesiones, catálogo y detalle de Pokémon, formularios Flask-WTF y una batalla por turnos contra un rival controlado por el servidor.

## Estructura del repositorio

```text
ProyectoPokemon/
├── app/
│   ├── __init__.py
│   ├── models/
│   │   ├── pokemon.py
│   │   └── battle.py
│   ├── repositories/
│   │   ├── pokemon_repository.py
│   │   └── battle_repository.py
│   ├── services/
│   │   ├── pokemon_service.py
│   │   └── battle_service.py
│   ├── forms/
│   │   └── trainer_form.py
│   ├── utils/
│   │   └── decorators.py
│   ├── routes/
│   │   ├── auth_routes.py
│   │   └── pokemon_routes.py
│   ├── static/
│   │   ├── css/style.css
│   │   └── img/arena-pokemon.jpg
│   └── templates/
│       ├── base.html
│       ├── index.html
│       ├── listado.html
│       ├── detalle.html
│       └── battle.html
├── data/
│   └── pokemons-competitive.json
├── requirements.txt
├── run.py
└── README.md
```

## Requisitos e instalación

1. Crear y activar el entorno virtual:

   ```bash
   python -m venv venv
   source venv/bin/activate  # En Windows: venv\Scripts\activate
   ```

2. Instalar dependencias:

   ```bash
   pip install -r requirements.txt
   ```

3. Ejecutar la aplicación desde la raíz del proyecto:

   ```bash
   python -m run
   ```
   - ahora se ejecuta con -m run porque no forma parte de la aplicación y solo se usa para ejecutar

La aplicación se despliega en `http://localhost:8080/`.

## Arquitectura por capas

- **Modelos (`app/models/`)**: representan el dominio con programación orientada a objetos. Las clases, atributos, métodos y claves del modelo están en inglés.
  - `Pokemon`: datos del Pokémon, estadísticas, movimientos y cálculo de `max_hp`.
  - `Battle`: participantes, turnos, ganador y lógica de combate.
- **Repositorios (`app/repositories/`)**: acceso a datos.
  - `PokemonRepository`: carga `data/pokemons-competitive.json` una sola vez.
  - `BattleRepository`: guarda y recupera el estado de la batalla en la sesión.
- **Servicios (`app/services/`)**: lógica de negocio.
  - `pokemon_service`: búsquedas, filtros, tipos y selección del rival aleatorio.
  - `battle_service`: crea una batalla y selecciona 4 movimientos para el Pokémon del usuario.
- **Rutas (`app/routes/`)**: controladores Flask organizados con Blueprints.
  - `auth_bp`: inicio de sesión y logout.
  - `pokemon_bp`: catálogo, detalle y batalla.
- **Formularios (`app/forms/`)**: `TrainerForm` con validación y CSRF mediante Flask-WTF.
- **Utilidades (`app/utils/`)**: decorador `trainer_required`.

## Rutas principales

| Ruta | Métodos | Descripción |
| :--- | :--- | :--- |
| `/` | GET, POST | Formulario del nombre del entrenador. |
| `/logout` | GET | Borra la sesión y vuelve al inicio. |
| `/pokemons/` | GET, POST | Listado, filtros y selección del Pokémon inicial. |
| `/pokemons/<int:id>/` | GET | Ficha de detalle del Pokémon. |
| `/battle` | GET, POST | Arena de batalla y ejecución de ataques. |
| `/battle/new` | POST | Nueva batalla contra otro rival aleatorio. |

## Batalla por turnos

La batalla se guarda en `session["battle"]` con la estructura solicitada:

```json
{
  "participants": [
    {
      "trainer": "Ash",
      "pokemon": {
        "id": 149,
        "name": "dragonite",
        "types": ["dragon", "flying"],
        "stats": [
          {"name": "hp", "value": 91},
          {"name": "attack", "value": 134}
        ],
        "moves": [
          {"name": "earthquake", "type": "ground", "power": 100, "accuracy": 100}
        ],
        "max_hp": 273,
        "current_hp": 273
      }
    },
    {
      "trainer": "CPU",
      "pokemon": {}
    }
  ],
  "turns": [],
  "winner": null
}
```

- `participants[0]` es el usuario y `participants[1]` es la CPU.
- `current_hp` se guarda como clave adicional dentro de cada Pokémon.
- Cada ataque añade un turno con `number`, `attacker`, `move`, `hit`, `damage` y `remaining_hp`.
- `winner` es `null` mientras la batalla sigue y pasa a ser `0` o `1` cuando alguien llega a 0 HP.
- Al recargar la página, la batalla continúa en el mismo punto porque se persiste en sesión.

### Lógica de combate

`Battle.attack(move_name)` ejecuta un turno completo:

1. Comprueba que la batalla no haya terminado.
2. Comprueba que el movimiento pertenezca al Pokémon del usuario.
3. Ataca primero el usuario.
4. Si el rival sigue vivo, responde con un movimiento aleatorio.
5. Calcula `hit` según `accuracy` (`null` significa que siempre acierta).
6. Si acierta, el daño es un valor aleatorio entre el 15 % y el 30 % del `max_hp` del defensor.
7. `remaining_hp` nunca baja de 0.
8. Cuando un participante llega a 0 HP, se establece `winner` y no se registran más turnos.

`Battle.log()` devuelve el historial completo en lenguaje natural. La vista `/battle` muestra el HP actual, los ataques disponibles, el log y el ganador cuando la batalla termina.

## Datos de Pokémon

El catálogo se carga desde `data/pokemons-competitive.json`, que contiene 8 Pokémon. El formulario de selección valida el nombre contra ese fichero; algunos nombres válidos son `dragonite`, `garchomp`, `amoonguss`, `bronzong`, `incineroar`, `weavile`, `clefable` y `porygon-z`.

## Estado en sesión

- `trainer`: nombre del entrenador.
- `battle`: estado completo de la batalla (participantes, HP actual, turnos y ganador).

El decorador `trainer_required` impide acceder al catálogo y a la batalla sin un entrenador en sesión.

---

**Autor:** Abdullah Riaz
