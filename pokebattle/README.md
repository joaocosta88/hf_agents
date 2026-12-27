# Pokebattle

A Claude agent that plays Pokemon battles, from [bonus unit 3](https://huggingface.co/learn/agents-course/bonus-unit3/launching_agent_battle) of the Hugging Face Agents Course.

The course's shared battle server (`jofthomas.com`) is offline: as of 27 December 2026 the domain no longer exists. This project runs battles on a local [Pokemon Showdown](https://github.com/smogon/pokemon-showdown) server instead.

| File | Purpose |
|------|---------|
| `claude_agent.py` | The agent: asks Claude for a move or switch each turn |
| `battle_state.py` | Describes the battle as text for the agent |
| `run_battle.py` | Connects an agent to the local server and starts battles |
| `requirements.txt` | Python dependencies |
| `pokemon-showdown/` | The local server (cloned during setup, not committed) |

## Requirements

- Node.js 22.18 or newer
- Python 3.12 and [uv](https://docs.astral.sh/uv/)
- An Anthropic API key, only for the Claude agent. The random bot needs none.

## Setup (once)

Run these from this folder.

```bash
# 1. Battle server
git clone --depth 1 https://github.com/smogon/pokemon-showdown.git
cd pokemon-showdown
npm install
cp config/config-example.js config/config.js
# Accept connections from this machine only (macOS sed; on Linux use `sed -i`)
sed -i '' "s/^exports.bindaddress = '0.0.0.0';/exports.bindaddress = '127.0.0.1';/" config/config.js
cd ..

# 2. Python environment
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
```

For the Claude agent, set `ANTHROPIC_API_KEY` in a `.env` file in this folder or a parent folder. Only the nearest `.env` is loaded.

## Run

**Terminal 1: start the server** and leave it running. Stop it with Ctrl+C.

```bash
cd pokemon-showdown
node pokemon-showdown start 8100 --no-security
```

- Keep the `8100` in the command. Without it, the server ignores `bindaddress` and listens on every network interface.
- `--no-security` lets bots log in without a password. Never use it on a server other people can reach.

**Terminal 2: start a battle.**

```bash
.venv/bin/python run_battle.py                             # random vs random
.venv/bin/python run_battle.py --agent claude              # Claude vs random
.venv/bin/python run_battle.py --agent claude --battles 5
```

The Claude agent makes one paid API call per decision, often dozens per battle. It uses `claude-opus-5-6` by default; pass `--model claude-haiku-5-5` for a much cheaper one.

### Play against your agent

1. Open <http://localhost:8100>. It redirects to the Showdown client, connected to your server.
2. If Chrome asks to allow access to your local network, click **Allow**.
3. Click **Choose name** and pick a username, for example `ash`.
4. Run `.venv/bin/python run_battle.py --agent claude --vs-human ash`.
5. Accept the challenge in the browser.

### Play on the public server

The agent can also challenge someone on <https://play.pokemonshowdown.com>. The local server isn't needed for this.

1. Register a separate Showdown account for the bot.
2. Add its login to `.env`, which git ignores:

   ```
   SHOWDOWN_USERNAME=...
   SHOWDOWN_PASSWORD=...
   ```

3. Log in to the site under a different name and stay online.
4. Run `.venv/bin/python run_battle.py --public --agent claude --vs-human YOUR_NAME`, then accept the challenge.

Only challenge people who agreed to play your bot. Showdown's [rules](https://pokemonshowdown.com/rules) don't mention bots, but moderators have discretion, so ask the staff before anything beyond friendly matches. Ranked (ladder) games are not supported here.

## Change the agent

- **Strategy:** edit `SYSTEM_PROMPT` in `claude_agent.py`.
- **What Claude sees:** edit `format_battle_state` in `battle_state.py`. Each turn is sent on its own, so Claude has no memory of earlier turns.
- **A new agent:** subclass poke-env's `Player`, implement `choose_move`, and add the class to `AGENTS` in `run_battle.py`.

If Claude's answer is invalid or the API call fails, the agent prints why and plays a random action.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Browser stuck on "Connecting..." | Allow local network access for the page in Chrome's site settings, then reload |
| Bot cannot connect | Check that the server is running on port 8100 |
| `--public` hangs or fails at login | Check the bot's name and password in `.env`, and that the person you challenge is online |
| Port 8100 is in use | Start the server on another port and pass the same one with `--port` |
| Every Claude turn is random | Read the printed error: usually the API key or the account's credit |
