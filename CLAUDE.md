# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

`final_project/` and `pokebattle/` are independent projects that share no code, each with its own `.venv`. Before working on one, read its README: it covers setup, how to run it and how it works. No linter or build step is configured.

## Git workflow

- Never commit directly to `main`. Branch from an up-to-date `main`, named by type: `feat/...`, `fix/...`, `docs/...`, `chore/...`. No pull request is needed unless asked for.
- Keep history linear, with no merge commits: rebase the branch on `origin/main`, then from `main` run `git merge --ff-only <branch>` and push. Merge and push only when asked.
- After rebasing a pushed branch, use `git push --force-with-lease`. Never force-push `main`.
- Commit messages follow [Conventional Commits](https://www.conventionalcommits.org): `feat: ...`, `fix: ...`, `docs: ...`, `chore: ...`.

## final_project

```bash
cd final_project
.venv/bin/python -m pytest tests                                     # all tests; API calls are faked
.venv/bin/python -m pytest tests/test_agent.py::test_clean_answer    # single test
```

- Never use the app's "Run Evaluation & Submit All Answers" button to test changes: it is paid and submits to the public course scoreboard.
- `agent.py` parses the `FINAL ANSWER:` and `VERDICT:`/`FEEDBACK:` formats defined in `prompts.py`. Change both together.
- When adding a tool, also describe it in `SYSTEM_PROMPT`. Functions go in `local_tools`; tools run by Anthropic are plain dicts and go in `server_tools`.
- Server tools never appear in `resp.tool_calls`, only as `server_tool_use` content blocks. They can end a response with finish reason `pause_turn`, which must be sent back to `assistant`. `agent.py` and `chat.py` each handle this in their own `after_assistant`.
- `chat.py` imports its model and tools from `agent.py`, so changes there affect both entry points.

## pokebattle

- `pokemon-showdown/` is a third-party clone of the battle server. Don't edit or commit it.
- There are no tests. With the local server running, `.venv/bin/python run_battle.py` (random vs random) is a free check of the connection, but it doesn't exercise `ClaudeAgent`.
- `ClaudeAgent` plays a random action on errors, so a finished battle doesn't prove it works. Check the printed `Turn N:` lines.
