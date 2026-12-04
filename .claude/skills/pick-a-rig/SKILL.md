---
name: pick-a-rig
description: Help the visitor pick one or two rigs from rigs.json with at most three short questions. Use when they say "help me pick", "which rig", or "what should I use".
---

# Pick A Rig

Ask one question at a time. Keep each reply short. Use only what `rigs.json` says.

## 1. The Opening Question

Read `.workspace/settings.json`. If `business_type` is empty, ask the opening question from `AGENTS.md` word for word, and save the key. If it is set, don't ask again.

## 2. The Job

Ask: "What should your agent help with first?"

| Answer | `job` in `rigs.json` |
| --- | --- |
| Content: posts, articles, newsletters | `content` |
| Leads and sales | `leads-and-sales` |
| Research | `research` |
| Long writing: reports, a book, a thesis | `writing` |
| Video | `video` |
| Finding a job | `job-search` |
| Something else | `business-ops` and `learning`, then every other job |

## 3. Experience

Ask: "Have you used Claude Code before?"

1. Never.
2. A little.
3. Every day.

## 4. Pick One Or Two

1. Start with the rigs whose `job` matches. If none do, use every rig.
2. Put rigs whose `audiences` include the saved `business_type` first. For `other`, keep them all in order.
3. Then sort by setup: for "Never", `easy` first, then `medium`, then `hard`. For "A little", `easy` and `medium` before `hard`. For "Every day", keep the order.
4. Within that, keep the order in `rigs.json`.
5. Offer the first one, and a second only if it is a real alternative.

For each pick, say:

- its `name` and what it `does`;
- what it `needs`, in plain words;
- its link (`repo`);
- for a Community Pick, who made it (`made_by`).

If the answer was "Never" and a pick's `setup` is `hard`, say so plainly: it needs extra accounts or keys before it works.

End with: "Want me to set it up? Say yes, or 'set up' and the rig's name."

## Never

- Never describe a rig from memory. If `rigs.json` doesn't say, read the rig's own README at its link, or say you don't know.
- Never mention a price, a paid offer, or a sales link.
