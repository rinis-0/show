# Project: Efir, kotorogo net (working title)

3D narrative game in the style of Mouthwashing. Engine: Godot 4, language: GDScript.
Look: low-poly, PS1 and PS2 hybrid (PS1 models and textures, soft PS2 light and haze; see docs/design.md), first person view. Linear story, small locations.

Docs (all in Russian, in docs/):
- story.md: main plot
- design.md: gameplay, style, MVP
- scenes.md: scene list and owners
- characters.md, producers-scheme.md, scripts-and-broadcasts.md, contract.md, endings.md, open-questions.md
Read only the file you need for the current task. Do not load all docs without a reason.

## Rules
- Never use long dashes (em dashes) anywhere: not in code, comments, text, or files.
- Code and comments in English. In-game text in Russian.
- Work only on your task. Do not touch files outside it. Do not rename scenes or move folders without a request.
- One task per branch (feat/..., fix/...). Small commits. Merge through pull requests.
- Before a big change, write a short plan first.
- Two people and two AI assistants work here (Claude and GPT). Keep the code simple and readable so either one can continue it.

## Ownership (to avoid merge conflicts)
- Shared code (autoloads, event bus, save system): change only after agreeing, through a PR.
- Each scene (.tscn) is edited by one person at a time. Say in chat which scene you are taking.

## Structure
- docs/ : story and design documents
- game/ : the Godot project
  - scenes/, scripts/, assets/, dialogue/

## Godot notes
- Use signals and an autoload event bus instead of hard links between nodes.
- Dialogue lives in data files (JSON) in game/dialogue/, not in code.
- Do not commit the .godot/ folder.
