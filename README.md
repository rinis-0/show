# Show

3D narrative game on Godot 4.7.1 (working title: "Efir, kotorogo net"). Low-poly style of PS2, first person, linear drama.

## Quick start
1. Install Godot 4.7.1 stable, the standard version: https://godotengine.org/download/archive/4.7.1-stable/. Other versions can stay on the computer next to it, but do not open this project in them.
2. Open the folder `game/` as a project.
3. Read `docs/design.md` and `docs/story.md`.

## A game file for players
In Godot: Editor, Manage Export Templates, download the templates of 4.7.1 (once). Then Project, Export, choose Windows or macOS and press Export Project. The files go to the folder `build/`, it is not a part of the repository.
A Mac asks about an unknown developer at the first start: right click on the game, Open.

## Team workflow
- One task per branch, merge through pull requests.
- Rules for AI assistants are in `AGENTS.md`.
