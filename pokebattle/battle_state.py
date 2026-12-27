"""Describe a battle as text, so an LLM can reason about it."""


def _names(items) -> str:
    return ", ".join(item.name for item in items) or "None"


def _describe(pokemon) -> str:
    if pokemon is None:
        return "Unknown"
    boosts = {stat: change for stat, change in pokemon.boosts.items() if change}
    return (
        f"{pokemon.species} (Type: {'/'.join(t.name for t in pokemon.types)}, "
        f"HP: {pokemon.current_hp_fraction:.0%}, "
        f"Status: {pokemon.status.name if pokemon.status else 'None'}, "
        f"Boosts: {boosts or 'None'})"
    )


def format_battle_state(battle) -> str:
    moves = [
        f"- {m.id} (Type: {m.type.name}, Category: {m.category.name}, Power: {m.base_power}, "
        f"Accuracy: {m.accuracy:.0%}, PP: {m.current_pp}/{m.max_pp})"
        for m in battle.available_moves
    ]
    switches = [f"- {_describe(p)}" for p in battle.available_switches]
    return "\n".join([
        f"Your active Pokemon: {_describe(battle.active_pokemon)}",
        f"Opponent's active Pokemon: {_describe(battle.opponent_active_pokemon)}",
        "",
        "Available moves:",
        *(moves or ["- None (you must switch)"]),
        "",
        "Available switches:",
        *(switches or ["- None"]),
        "",
        f"Weather: {_names(battle.weather)}",
        f"Fields: {_names(battle.fields)}",
        f"Your side conditions: {_names(battle.side_conditions)}",
        f"Opponent's side conditions: {_names(battle.opponent_side_conditions)}",
    ])
