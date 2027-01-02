# Teach

A skill that makes your AI agent a tutor. It gives you problems, checks your answers and brings them back days later, until you can do the thing without help. It works best for coding and technical topics, where your answers can be run, and it also handles concepts.

It won't write your answer for you unless you say `just tell me`. For a quick explanation, ask your agent normally.

## Install

**Claude Code, Codex, Cursor and other coding agents** (needs [Node.js](https://nodejs.org)):

```sh
npx skills add 3ixas/ekit --skill teach
```

Choose your agent, then **Global** to use it in every folder. Start a new session afterwards.

**Claude app, without a terminal:**

1. [Download EKit](https://github.com/3ixas/ekit/archive/refs/heads/main.zip) and unzip it.
2. Open `skills/agent-system/` and compress the whole `teach` folder into a ZIP.
3. In Claude, turn on code execution under **Settings > Capabilities**.
4. Go to **Plugins > Add > Upload plugin** and choose the ZIP. If your sidebar says **Customize** instead, go to **Customize > Skills > + > Create skill > Upload a skill**.

## Start

Make an empty folder for the topic, open your agent there and say what you want to learn and why:

```text
Use teach to help me learn SQL joins. I want to write my own reports at work.
```

It asks about three questions, confirms the goal and the folder with you, and gives you something to try in the first session.

| You want | Say |
|---|---|
| Practice now, with no files | `Use teach to give me a quick drill on Python list comprehensions` |
| One topic, learned properly over several sessions | `Use teach to help me learn Git rebasing` |
| A bigger goal made of several topics | `Use teach to plan a learning journey: I want to build and deploy my own web app` |
| To carry on | Open the same folder and say `Use teach to resume` |

In an ordinary chat in the Claude app, files don't carry over to the next chat, so use quick drills there. Say `save state` at the end, and paste the result after `resume from:` next time.

## During a session

It asks one question at a time and waits. Before it marks an answer, it asks how confident you are. You can say these at any time:

| Say | What happens |
|---|---|
| `show progress` | Shows your level in each part of the topic |
| `harder` / `easier` | Changes the difficulty |
| `just tell me` | Gives you the answer, then tries you on a similar question |
| `save state` | Prints a summary you can paste into another chat |

## How progress works

Each part of the topic gets a level from 0 to 5. Level 3 means you can do it with help. Level 4 means you did it without help in three sessions on different days, with a gap of a week or more between one session and the next at least once. So one good session earns "4 provisional", and finishing a topic takes more than a week.

There are no reminders. When you come back, it starts with up to three review questions that are due.

## Your files

Your progress is kept as plain text files in your folder. The main files are `MISSION.md` (your goal), `SKILL-MAP.md` (your levels and results) and `exercises/`. A learning journey uses `STATE.md` and a `tracks/` folder with one folder per topic. Each exercise has a `KEY.md` with the answer, so don't open it before you've tried.

Python 3 is optional. It lets the agent run a small script that schedules reviews; without it, the agent works out the dates itself.

## Credits and licence

Part of [EKit](https://github.com/3ixas/ekit), by Elias Bennett. Original work is [MIT licensed](https://github.com/3ixas/ekit/blob/main/LICENSE). It adapts skills by Matt Pocock and Jane Street, and takes ideas from others; [NOTICE.txt](NOTICE.txt) lists the licences. Keep it and `references/licenses/` with any copy you share.
