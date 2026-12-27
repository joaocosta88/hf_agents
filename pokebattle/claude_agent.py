"""A Pokemon battle agent that asks Claude for every decision."""
from anthropic import AnthropicError, AsyncAnthropic
from poke_env.player import Player

from battle_state import format_battle_state

DEFAULT_MODEL = "claude-opus-5-6"

SYSTEM_PROMPT = (
    "You are a skilled Pokemon battle AI. Your goal is to win the battle. "
    "Each message describes the current state. Pick the best action, considering type matchups, HP, "
    "status conditions, field effects, entry hazards and what the opponent may do. "
    "Always answer by calling exactly one tool, choose_move or choose_switch, "
    "with a name copied from the available moves or switches."
)


def _tool(name: str, description: str, argument: str) -> dict:
    return {
        "name": name,
        "description": description,
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {argument: {"type": "string"}},
            "required": [argument],
            "additionalProperties": False,
        },
    }


TOOLS = [
    _tool("choose_move", "Use one of the available moves.", "move_name"),
    _tool("choose_switch", "Switch to one of the available Pokemon.", "pokemon_name"),
]


def _normalize(name: str) -> str:
    """Turn a display name ("Will-O-Wisp") into a Showdown ID ("willowisp")."""
    return "".join(filter(str.isalnum, name)).lower()


class ClaudeAgent(Player):
    def __init__(self, *args, model: str = DEFAULT_MODEL, **kwargs):
        super().__init__(*args, start_timer_on_battle_start=True, **kwargs)
        self.model = model
        # Fail fast: the battle timer keeps running while we wait.
        self.client = AsyncAnthropic(timeout=45, max_retries=1)

    async def choose_move(self, battle):
        # Don't pay for a decision when there is nothing to decide.
        if len(battle.available_moves) + len(battle.available_switches) <= 1:
            return self.choose_random_move(battle)
        try:
            tool, name = await self._ask_claude(format_battle_state(battle))
            order = self.create_order(self._find(battle, tool, name))
            print(f"Turn {battle.turn}: {tool} {name}")
            return order
        except (AnthropicError, ValueError) as error:
            print(f"Turn {battle.turn}: playing a random action. {error}")
            return self.choose_random_move(battle)

    async def _ask_claude(self, state: str) -> tuple[str, str]:
        """Return the chosen tool and its argument, e.g. ("choose_move", "thunderbolt")."""
        response = await self.client.messages.create(
            model=self.model,
            max_tokens=16000,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            tool_choice={"type": "auto", "disable_parallel_tool_use": True},
            output_config={"effort": "low"},
            messages=[{"role": "user", "content": state}],
        )
        if response.stop_reason != "tool_use":
            raise ValueError(f"Claude did not choose an action (stop reason: {response.stop_reason})")
        call = next(block for block in response.content if block.type == "tool_use")
        return call.name, next(iter(call.input.values()))

    @staticmethod
    def _find(battle, tool: str, name: str):
        """Return the available move or Pokemon that Claude named."""
        if tool == "choose_move":
            options = {move.id: move for move in battle.available_moves}
        else:
            options = {_normalize(pokemon.species): pokemon for pokemon in battle.available_switches}
        if _normalize(name) not in options:
            raise ValueError(f"'{name}' is not available for {tool}")
        return options[_normalize(name)]
