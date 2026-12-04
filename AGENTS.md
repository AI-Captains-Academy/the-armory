# AGENTS.md: The Armory

This repo is a catalog of free agent rigs. A rig is a ready-made workspace for a coding agent: instructions, skills, and tools for one kind of job. This repo helps a visitor pick a rig and set it up. It holds no rig itself.

Stay inside this folder, except where the setup skill copies a rig to a folder the user chooses.

## Start Here

| The User Says | Do This |
| --- | --- |
| "Help me pick", "which rig", "what should I use" | Load the `pick-a-rig` skill (`.claude/skills/pick-a-rig/`). |
| "Set up <rig>", "install <rig>", or yes to a pick | Load the `set-up-a-rig` skill (`.claude/skills/set-up-a-rig/`). |
| "What's in here", "list the rigs" | Read `rigs.json` and answer from it. |

## The Rig List

`rigs.json` is the only source of facts about the rigs. The README's tables are built from it by `tools/catalog.py`. Never describe a rig from memory or guess what it does. If `rigs.json` doesn't say, read the rig's own README at its `repo` link, or say you don't know.

## The Settings File

The user's answer to the opening question lives in `.workspace/settings.json`, in this folder. If the file is missing, create it with this content:

```json
{
  "business_type": ""
}
```

Never send the file or the answer anywhere. Never put them in a request, a commit, a log, or a file the run produces for the user. `.gitignore` lists `.workspace/`.

## The Opening Question

On the first run, when `business_type` is empty, ask once, before any other work:

"What type of business are you building?"

1. A business of my own.
2. An agency or a service for clients.
3. I am a builder: I make tools like this myself.
4. Something else, or skip.

Save the key for the answer in `business_type`: `owner`, `agency`, `builder`, or `other`. A skip, or an answer that fits none of the first three, is `other`. Ask again only when the user asks to change the answer.

In this repo the key shapes the picks: `pick-a-rig` puts rigs whose `audiences` include the key first. `other` gets every rig.

## Rules

- Ask before you run any command that installs software, changes files outside this folder, or uses the network beyond `git clone`.
- Never ask the user to paste an API key, a password, or a token into the chat. A rig that needs one says where it goes; the user puts it there.
- Never mention a price, a paid offer, or a sales link. This repo has none.
- Keep replies short and in plain words. Most visitors are not engineers.

## Changing The Rig List

1. Edit `rigs.json`.
2. Run `python3 tools/catalog.py --write` to rebuild the README's tables.
3. Run `python3 tools/catalog.py --check` and `python3 tools/test_catalog.py`. Both must pass.
