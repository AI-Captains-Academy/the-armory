---
name: set-up-a-rig
description: Copy one rig from rigs.json to a folder the visitor chooses and walk them through its quick start. Use when they say "set up <rig>", "install <rig>", or yes to a pick.
---

# Set Up A Rig

Ask before every step that installs software or writes outside this folder. Keep replies short.

## 1. Find The Rig

Look up the rig in `rigs.json` by `id` or `name`. If there is no match, say so and list the closest names. Never set up anything that is not in `rigs.json`.

## 2. Say What It Needs

Read its `needs` to the visitor in plain words. If it needs something they don't have yet, point them to where to get it, and stop until they say they have it. For Claude Code itself: https://code.claude.com/docs/en/setup

## 3. Choose The Folder

Suggest `~/rigs/<id>`. Use the folder they give instead, if they give one. If the folder exists and is not empty, stop and ask for another.

## 4. Copy It

Check that `git` works (`git --version`). Then, with their yes, run:

```bash
git clone <repo> <folder>
```

## 5. The Quick Start

Show the rig's `quick_start` steps, in order. There are three kinds:

- **A command in backticks**, like `` `npm install` ``: run it here, from inside the new folder, only with their yes.
- **A step that starts with `/`**, like `/setup`: it runs inside the rig's own Claude Code session. Don't run it here; list it in step 6.
- **Any other step**: the visitor does it. Show it, and wait until they say it's done.

Skip `git clone` and `cd` steps: step 4 did those.

- If a step installs software, say what it installs first.
- If the rig needs an API key or a password, show which file it goes in, from the rig's own setup notes, and let them put it there. Never ask them to paste it into the chat.
- If a step fails, show the error in one or two lines and stop. Don't guess a fix; point them to the rig's own README.

## 6. Hand Over

The rig's own instructions load only when Claude Code starts in its folder. Tell them:

```bash
cd <folder>
claude
```

Then: "Start a new Claude Code session there. The rig takes it from there."

If the quick start had steps that start with `/`, list them here in order: "In that session, type these first: …".

## Never

- Never change files outside the new folder.
- Never mention a price, a paid offer, or a sales link.
