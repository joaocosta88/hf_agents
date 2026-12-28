"""Run a Pokemon battle on a Showdown server, local by default. See README.md for setup.

    python run_battle.py                            # random bot vs random bot
    python run_battle.py --agent claude             # LLM agent vs random bot
    python run_battle.py --agent claude --vs-human ash   # agent challenges you
    python run_battle.py --public --vs-human NAME        # same, on the public server
"""
import argparse
import asyncio
import os

from dotenv import find_dotenv, load_dotenv
from poke_env import AccountConfiguration, ServerConfiguration, ShowdownServerConfiguration
from poke_env.player import RandomPlayer

from claude_agent import DEFAULT_MODEL, ClaudeAgent

AGENTS = {
    "random": RandomPlayer,
    "claude": ClaudeAgent,
}
BATTLE_FORMAT = "gen9randombattle"


def local_server(port: int) -> ServerConfiguration:
    # The second URL is a login server. It is unused here: a server started
    # with --no-security accepts any username without a password.
    return ServerConfiguration(
        f"ws://localhost:{port}/showdown/websocket",
        "https://play.pokemonshowdown.com/action.php?",
    )


def make_player(kind: str, server: ServerConfiguration, username: str, password: str | None = None, **options):
    return AGENTS[kind](
        account_configuration=AccountConfiguration(username, password),
        server_configuration=server,
        battle_format=BATTLE_FORMAT,
        **options,
    )


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--agent", choices=AGENTS, default="random")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Claude model for --agent claude (default: %(default)s)")
    parser.add_argument("--vs-human", metavar="USERNAME", help="challenge this logged-in user instead of a random bot")
    parser.add_argument("--battles", type=int, default=1)
    parser.add_argument("--port", type=int, default=8100, help="local server port (default: %(default)s)")
    parser.add_argument("--public", action="store_true", help="use the public Showdown server (requires --vs-human)")
    args = parser.parse_args()
    options = {"model": args.model} if args.agent == "claude" else {}

    if args.public:
        server, url = ShowdownServerConfiguration, "https://play.pokemonshowdown.com"
        username, password = os.environ.get("SHOWDOWN_USERNAME"), os.environ.get("SHOWDOWN_PASSWORD")
        if not (args.vs_human and username and password):
            parser.error("--public requires --vs-human, and SHOWDOWN_USERNAME and SHOWDOWN_PASSWORD in .env")
    else:
        server, url = local_server(args.port), f"http://localhost:{args.port}"
        username, password = f"{args.agent}-agent", None
    player = make_player(args.agent, server, username, password, **options)

    if args.vs_human:
        print(f"Challenging '{args.vs_human}'. Accept in the browser: {url}")
        await player.send_challenges(args.vs_human, n_challenges=args.battles)
    else:
        opponent = make_player("random", server, "random-opponent")
        await player.battle_against(opponent, n_battles=args.battles)

    print(f"{player.username} won {player.n_won_battles} of {player.n_finished_battles} battle(s)")


if __name__ == "__main__":
    load_dotenv(find_dotenv())
    asyncio.run(main())
