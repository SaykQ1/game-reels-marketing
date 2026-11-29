---
name: game-reels-marketing
description: End-to-end Instagram Reels marketing for an indie game, from zero to scheduled posts.
  1. Research the audience, competitors and the current Instagram algorithm, and find the game's differentiator.
  2. Write a 30-day reel plan with a profile photo.
  3. Record a fresh set of in-engine gameplay shots for every reel.
  4. Compose original music per reel, then voice, caption and render vertical 1080x1920 reels.
  5. Write post captions.
  6. Open the Instagram account with the user (asking for their email first).
  7. Schedule every reel in Meta Business Suite through the user's browser.
  Use this skill whenever the user wants reels, TikToks, shorts or social videos for a game, Instagram marketing for
  a game, a launch or demo campaign, a content calendar for a game account, a game's Instagram page, or to
  schedule/upload reels in Meta Business Suite — even if they only mention one part (e.g. "make reels for my game",
  "open an Instagram for my new game", "schedule these videos on Business Suite").
---

# Game Reels Marketing

This skill takes an indie game from "we have a game" to "30 reels are scheduled on its Instagram". It was built on a
real campaign (Tidy Botanical, a cozy asymmetric co-op garden game, Unity). If that project is on this machine, its worked example lives
in its `Marketing/` folder: `research/ANALYSIS.md`,
`reels30/REELS_30.md`, `reels30/days/*.json` and `reels30/CAPTIONS.md`. Look at it when in doubt about the shape of a
deliverable.

**The user's rules are the backbone.** They came from the user rejecting reels, and they apply to every game. Read
`references/style-rules.md` before planning or cutting anything.

Talk to the user in their language. The reels themselves are English unless the user says otherwise.

## The phases

Work through these in order. Each one ends with something the user can look at. Show it, and move on when they're
happy. The user may jump in at any phase, e.g. only "schedule these reels". Start where they are.

### 0 · Intake (ask, briefly)

- **The game:** name, engine, genre, the store link (Steam etc.), and whether a demo is out.
- **Release:** the expected full release date. It decides which reels may mention the demo; see the phases in step 2.
- **Cadence:** how often to post. The default is 1 a day for 30 days.
- **Account:** does the game already have an Instagram account? If not, phase 7 opens one, and that starts by
  **asking for the email address** to sign up with.
- **The differentiator:** what makes this game different from the genre. Ask the user; they usually know. Tidy
  Botanical's was asymmetric co-op, Builder vs Gardener. Then confirm it in the code.

### 1 · Research (parallel subagents)

Spawn these four in one message. The briefs are in `references/research.md`.

1. **Audience:** who plays games like this, personas, and the couples/co-op segment if relevant.
2. **Competitors:** how comparable games use short-form video, what works, what is overused, and the gaps.
3. **Algorithm:** the latest Instagram Reels ranking and policy news. Re-research it every time; it changes yearly.
4. **Code inventory:** read-only. It covers the mechanics, the role split, every plant/item/structure, the small
   delightful details worth filming, and the commands the in-engine recorder supports. Claims in reels must come
   from here, never from memory.

Write `Marketing/research/ANALYSIS.md`: audience, a competitor table, the differentiator with code refs, the film-able
details, and **"claims we must not make"** (the false or unprovable ones). Publish nothing; it's for the user.

### 2 · Plan (`Marketing/reels30/REELS_30.md`)

- **Two phases:**
  - Days 1–15 promote the demo and lead with the differentiator.
  - Days 16–30 are release-proof: no "demo", "wishlist" or dates, so they stay correct on and after launch day.
  - On launch day, swap in a re-cut with "OUT NOW".
- **Pillars:** the differentiator about 40%, the world reacting to the players about 25%, small details about 20%,
  variety and satisfaction about 15%.
- **Every reel gets:**
  - a 3-second hook (on-screen text, the first spoken line, the first frame);
  - a shot list that is new for that reel;
  - voice lines;
  - a CTA from the bank (soft only);
  - a "who sends this to whom";
  - a caption keyword;
  - a music mood;
  - a truth note with code refs.
- **The engagement test:** no reel may be scenery alone. Characters act, and the world reacts. See
  `style-rules.md`.

Also make the **profile photo** here: the game's main characters, rendered in-engine, square 1080, faces inside the
centre circle. Check it at 320/110/56 px with a circle mask.

### 3 · Record (in the engine)

Each reel needs its own shots, recorded fresh. A shot is a camera path (or a first-person take) plus setup and
timed acts, written as `raw/<shot>/f_#####.jpg` at 1080x1920 30 fps.
- If the game has no recorder yet, build one. `references/recorder.md` gives the contract, the Unity design that
  worked, and every trap we hit: portrait framing, follow-framing, animated partner bodies, UI layers, names in the
  HUD, stale layout data, and file-sharing races.
- After every recording, **make a contact sheet and look at it** before using a shot. Clip names lie, cameras miss
  and states don't apply. Re-shoot rather than ship a weak shot.

### 4 · Music (`scripts/compose_reels.py`)

One original track per reel, synthesised, so there are no licensing problems. Copy the script into
`<reels>/music/` and rewrite `TRACKS` from the plan's moods. Each track needs its own key, tempo, progression, lead
and percussion, plus a matching palette for the game. Add `length=` for longer reels. Run `uv run compose_reels.py`
from the reels folder.

Build a sampler for the user (7 s of each, concatenated) and let them approve by ear. Nobody else can judge it.

### 5 · Render (`scripts/make.py`)

- **Setup:**
  - Run from the reels folder (`days/`, `raw/`, `music/`, `project.json`).
  - `project.json` holds the font, logo, sfx_dir, voice and the palette (match the logo).
  - Each reel is `days/day_NN.json` → `renders/day_NN.mp4`. Named reels work too: `days/generic_reels.json` →
    `renders/generic_reels.mp4`.
  - The config format is in the script's docstring.
- **Pacing (the user's tested middle ground):**
  - A shot arrives together with its line (anchor `"L2-0.3"`) and cuts about 1 s after the line ends (`gaps`).
  - Shots run 3–4.5 s each and reels are 15–30 s.
  - Never speed footage up to fit, and never leave 3 s of dead air.
- **Look:**
  - The cut style follows the game's genre and mood, chosen once per game in `project.json` → `"transition"`, and
    overridable per reel:
    - `dissolve`: cozy, wholesome, story games;
    - `cut`: action, shooters, sports, comedy timing;
    - `dip` to black for horror or thrillers, to white for dreamy or magical games;
    - `push`: playful, puzzle, platformer, casual;
    - `zoom`: energetic, rhythm, roguelite.
  - Propose the style with a one-line reason in the plan, and let the user confirm it on the first reel.
  - A flash or shake only where it earns it.
  - The hook shows for the first ~3 s. Captions are burned in word by word. Labels sit low (y≈1560).
  - The end card shows the logo and CTA for ~3.5 s.
- **Audio:** the game's own SFX are mixed at the right moments, because engines don't record audio.
- **QA:** after rendering, make a 1-frame-per-second strip and check it for overlapping text, text running off
  the edges, empty shots and characters out of frame.

### 6 · Captions (`CAPTIONS.md`)

- **First line:** the keyword plus the hook, in under 125 characters.
- **Body:** 1–3 sentences of true detail.
- **CTA:** soft, e.g. "Free demo on Steam · link in bio".
- **Hashtags:** 3–5, never more than 5.
- Never "tag/comment/share", because Instagram marks that as engagement bait.

### 7 · Open the Instagram account (with the user, in their browser)

Read `references/instagram-setup.md`. In short:
- Ask for the email first.
- Then fill the sign-up form in the user's own Chrome with them watching (load the `claude-in-chrome` skill).
- The user types the password, birthday, emailed code and any CAPTCHA themselves.
- Then switch the account to Professional (Creator or Business, category Video game), and add the profile photo,
  bio and store link.
- The email goes only into Instagram's own form. Never put it anywhere else.

### 8 · Schedule in Meta Business Suite

Read `references/business-suite.md`.
- Build the schedule table first: date, time, timezone, file, caption.
- Get the user's explicit OK on it, because scheduling publishes to the public.
- Then, in their browser, for each reel: Create reel → upload → caption → schedule.
- Finally, verify the whole list in the Planner and report what was scheduled, including anything that failed.

## Files this skill bundles

- `scripts/make.py`: the reel renderer. It handles voice (edge-tts), captions, shots, genre-matched transitions, music ducking and
  the HUD layer.
- `scripts/compose_reels.py`: the per-reel music synthesiser (numpy/scipy, run with `uv run`).
- `references/style-rules.md`: the user's rules and why.
- `references/research.md`: subagent briefs and the analysis template.
- `references/recorder.md`: the in-engine recorder contract and its pitfalls.
- `references/instagram-setup.md`: opening the account safely, with the user.
- `references/business-suite.md`: scheduling the reels.
