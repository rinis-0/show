# Project: Efir, kotorogo net (working title)

3D narrative game in the style of Mouthwashing. Engine: Godot 4.7.1, language: GDScript.
Look: PS2 (low-poly models with smooth light, painted textures of 256 or 512 pixels, soft light and haze; nothing of PS1: no large pixels, no trembling vertices, no dithering; see docs/design.md), first person view. Linear story, small locations.

Docs (all in Russian, in docs/):
- story.md: main plot
- design.md: gameplay, style, MVP
- scenes.md: scene list and owners
- materials.md: what in the game is not made by us, and its licenses
- characters.md, producers-scheme.md, scripts-and-broadcasts.md, contract.md, endings.md, open-questions.md
Read only the file you need for the current task. Do not load all docs without a reason.

## Rules
- Never use long dashes (em dashes) anywhere: not in code, comments, text, or files.
- Code and comments in English. In-game text in Russian.
- Work only on your task. Do not touch files outside it. Do not rename scenes or move folders without a request.
- One task per branch (feat/..., fix/...). Small commits. Merge through pull requests.
- Before a big change, write a short plan first.
- Check every change against Atmosphere and Interface below.
- Two people and two AI assistants work here (Claude and GPT). Keep the code simple and readable so either one can continue it.

## Atmosphere

> The office works perfectly. Everyone is polite. Nobody can tell you what you are accused of.

Every change is checked against this section, like code is checked for errors.

**The joke: an ordinary working day.** From nine to six people carefully do things that mostly have no sense, for an average salary, and tomorrow they begin again. Show it through what the player does with their own hands, never through a speech about it. Laugh at the order of things, not at the people. See "Сатира на рабочий день" in docs/design.md.

**The feeling: Kafka, "The Trial".** There is no villain and no monster. There is a procedure, and it is always correct.
- Horror comes from order, not from chaos: a polite refusal, a form that needs another form, a door that leads to one more waiting room.
- People are calm and a little tired. They answer a different question than the one that was asked. Nobody is evil, nobody is responsible.
- The strange is never explained and never pointed at. If a character is surprised by it, it is too loud.
- The hero looks for guilt in himself. The player should start to do the same.
- Funny and frightening are the same line, read on a different day.
- No jump scares, no gore, no ominous hints in the first scenes.

**The depth: Hollow Knight, above all Crystal Peak.** This is the level of immersion we aim for. We learn from how it works and never copy its art or music.
- Darkness has a shape. Most of the frame is quiet and dim, one source of light leads the eye.
- Every place has one sound and one color of its own. A player with closed eyes should know where they are.
- Music, room sound and light are made together, as one thing. Music leaves space: silence is a part of it.
- The place tells its story without words. The miners there still work, though nobody needs it. So does our studio.
- Depth: something close and dark, the room, something far away and lit.

### It gets worse slowly

The game begins cozy and turns into this step by step. The turning point is the cafe at 19:00, when fishing is on instead of the show. After it every episode is a little worse than the one before.

| Stage | When | Light and color | Sound | People and things |
|-------|------|-----------------|-------|-------------------|
| 0. Cozy | the first show, the date before 19:00 | warm, soft, sun in the window | friendly music, a room full of small sounds | kind, funny, everything works |
| 1. A crack | from 19:00 to the talk with the crew | the same rooms, a little colder and emptier | one familiar sound is missing | answers come half a second late |
| 2. The procedure | archives, the special guest, the office at night | deeper shadows, longer corridors, lamps with a green tint | music thins out, the building creaks | everybody refers to somebody else |
| 3. The trap | after the beam, the contract, pressure of the crew | small islands of light, low ceilings, props and leaks | a low hum that does not stop | they are still polite, and they stand closer |
| 4. Collapse | the last broadcasts | the set is lit, everything around it is black | cheerful music of the show in a dead room | the text is nonsense, the work goes on |

- Move one step at a time. If the player can name the moment it got darker, it was too fast.
- Come back to the same places. A known mug on a wrong table is stronger than a new scary room.
- Before the turning point only one small oddity per scene, with an innocent explanation.
- After it a warm moment is allowed and needed, but the damage stays.
- Stage and stress are two different things. The story sets the stage, the same for everybody. The stress of the hero adds to it, depending on the player. Its rules will be written later: do not invent them, and never show stress as a number, a bar or an icon.

## Interface

**The feeling: things of the studio.** A key of an old TV set, a paper card in the hand, a cassette that goes in with a click. A button is so pleasant to press that the hand wants to do it again. Nothing looks like an app or a web page.

- The menu is a TV set: a card of the channel on blue, pale yellow letters with a hard dark shadow, a picture of 4:3. The main menu is the TV in the flat of the host, the pause is a break in the broadcast. Its words are in `game/dialogue/menu.json`.
- The answers are paper cards of the host.
- Instant: the control reacts in the same frame the finger or the mouse goes down. Animation follows the hand, the hand never waits for animation.
- Physical: pressed, it gets a little smaller (about 0.97) and comes back like a soft spring, in 0.15 to 0.3 s. No linear motion, no sudden jumps.
- It has a voice: a short, soft, low click on press and a lighter one on release, quieter than speech, slightly different every time. On a gamepad, a light tap of vibration.
- Forgiving: a menu button works on release, and sliding off it cancels. Answers against the clock work on press. The area to hit is larger than the picture, at least 44 px at the base height of 648.
- Every control has all its states: normal, under the cursor, pressed, focused, disabled. Mouse, keyboard and gamepad feel equally good.
- Calm: one main thing on the screen, a lot of air, the same margins, one family of type (PT Sans on machines, PT Serif on paper), few words. Everything that can be removed is removed.
- One family: the same action feels the same everywhere. Use the shared style and timings, do not tune every button by hand.
- Always readable, also at stage 4. Text is never sacrificed to the mood.

**Where the two meet.** The world falls apart, the button works perfectly. It is our most Kafkaesque detail: the nicest click in the game signs the contract.
- Stress pulls the cursor when the player chooses an answer, as described in docs/design.md, but it never eats a press and never adds a delay.
- Stress changes the look of the menu, like the look of every place: the color leaves, the picture sags and doubles, the note under the title gets stranger. The menu never tells about the stress.
- The names of the buttons, the settings and the subtitles are always honest. Everything in the menu works and can be read at any stress.

## Check before you finish

Look at the result in the running game, not only at the code. Then answer:
1. Which stage is this scene at, and does everything in it belong there?
2. What does the player feel here, in one word? What in the frame and in the sound makes them feel it?
3. Is there one thing that is slightly wrong, and does everybody treat it as normal? (stages 1 to 4)
4. What can be removed: a light, a line, a sound, a button?
5. Is every new button pleasant to press ten times in a row, and pleasant to hear?
6. Can everything be read and found, without fast flicker?

Write the result in the pull request in one line: `Atmosphere: stage 1, unease, the radio is silent`. If nothing can be seen or heard: `Atmosphere: not affected`.
An assistant cannot hear. When sound was changed, say so and ask a person to listen.
If a task conflicts with this section, say it before doing the work. Do not repair old scenes on the way: suggest it as a separate task.

## Ownership (to avoid merge conflicts)
- Shared code (autoloads, event bus, save system): change only after agreeing, through a PR.
- Each scene (.tscn) is edited by one person at a time. Say in chat which scene you are taking.

## Structure
- docs/ : story and design documents
- game/ : the Godot project
  - scenes/, scripts/, assets/, dialogue/

## Godot notes
- Everybody works in Godot 4.7.1 (stable, the standard version, not .NET). Do not open and save the project in another version: it rewrites `project.godot` and the import files. Changing the version is a separate task that both people agree on.
- Commit the `.uid` file next to every new script and shader. Godot makes it by itself and scenes find the script by it.
- Use signals and an autoload event bus instead of hard links between nodes.
- Dialogue lives in data files (JSON) in game/dialogue/, not in code.
- Do not commit the .godot/ folder.
