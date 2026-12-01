---
name: game-reels-marketing
description: End-to-end Instagram marketing (reels and feed posts) for an indie game, from zero to scheduled posts.
  1. Research the audience, competitors and the current Instagram algorithm, and find the game's differentiator.
  2. Write a 30-day plan of reels and feed posts, with a profile photo.
  3. Record a fresh set of in-engine gameplay shots for every reel.
  4. Render vertical 1080x1920 reels built for retention, either AI-voiced with original music or silent for a
  sound added inside Instagram (it asks which).
  5. Make feed posts (carousels and single images, 1080x1350) from the same footage, and write the captions.
  6. Open the Instagram account with the user (asking for their email first).
  7. Schedule every reel and post in Meta Business Suite through the user's browser.
  8. Read Insights and fix reels that aren't being watched.
  It always starts by asking whether to make a post or a reel.
  Use this skill whenever the user wants reels, TikToks, shorts, carousels, feed posts or social videos for a game,
  says their reels get no views, or wants Instagram marketing for
  a game, a launch or demo campaign, a content calendar for a game account, a game's Instagram page, or to
  schedule/upload reels in Meta Business Suite — even if they only mention one part (e.g. "make reels for my game",
  "open an Instagram for my new game", "schedule these videos on Business Suite").
---

# Game Reels Marketing

This skill takes an indie game from "we have a game" to "a month of reels and posts is scheduled on its Instagram". It was built on a
real campaign (Tidy Botanical, a cozy asymmetric co-op garden game, Unity). If that project is on this machine, its worked example lives
in its `Marketing/` folder: `research/ANALYSIS.md`,
`reels30/REELS_30.md`, `reels30/days/*.json` and `reels30/CAPTIONS.md`. Look at it when in doubt about the shape of a
deliverable.

**The user's rules are the backbone.** They came from the user rejecting reels, and they apply to every game. Read
`references/style-rules.md` before planning or cutting anything.

**A reel nobody watches is worth nothing.** The first campaign's reels were well shot and got few views. Read
`references/retention.md` before writing a hook or a shot list: it holds the audit of what went wrong and the rules
that came out of it (open on the payoff, no static end card, don't sound like an advert, rotate formats).

## First, always ask: a post or a reel?

Before anything else, ask the user with the AskUserQuestion tool, in their language:
1. **Post or reel?** (or both, for a plan). A post goes to phase 6 (`references/posts.md`); a reel to the rest.
2. **For a reel: AI voice-over or silent?**
   - **AI voice-over:** an edge-tts narrator over the reel's own composed music (`make.py` defaults).
   - **Silent:** no voice and no music in the file (`"vo": false, "music": false`); the user adds a trending
     sound inside Instagram and posts it from the phone. Read `references/short-loops.md`. Most are short loops.
   Both kinds stay in use; never decide for the user. In a 30-day plan, propose a mix and let them change it.
3. **The idea.** Offer 3–4 ideas from the code inventory and let the user pick, then record fresh shots for it.
   Never build a reel around leftover clips.

Talk to the user in their language. The reels themselves are English unless the user says otherwise.

## The phases

Work through these in order. Each one ends with something the user can look at. Show it, and move on when they're
happy. The user may jump in at any phase, e.g. only "schedule these reels". Start where they are.

### 0 · Intake (ask, briefly)

- **The game:** name, engine, genre, the store link (Steam etc.), and whether a demo is out.
- **Release:** the expected full release date. It decides which reels may mention the demo; see the phases in step 2.
- **Cadence:** how often to post. The default is 1 a day for 30 days: about 22 reels and 8 feed posts.
- **Account type:** Creator or Business? Only a Creator account has the full music library that trending sounds
  need (`references/short-loops.md`).
- **Voice:** AI voice-over or silent is asked per reel (above). If the user would record their own voice, that
  beats TTS.
- **If reels are already out and not being watched:** start at phase 9, then come back to re-cut.
- **Account:** does the game already have an Instagram account? If not, phase 8 opens one, and that starts by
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

- **Reels and posts in one calendar:** about 2 posts for every 5 reels, never both on one day. The post types are
  in `references/posts.md`.
- **Formats rotate** (`references/retention.md`): short loop, moment, text-led, before/after, role POV, question,
  dev diary, explainer. Each reel is marked AI-voiced or silent, as the user chose; silent ones are "manual" in
  the calendar, since a trending sound can only be added by hand in the app on the day. No format more than twice in a row, and the explainer at most once a week.

- **Two phases:**
  - Days 1–15 promote the demo and lead with the differentiator.
  - Days 16–30 are release-proof: no "demo", "wishlist" or dates, so they stay correct on and after launch day.
  - On launch day, swap in a re-cut with "OUT NOW".
- **Pillars:** the differentiator about 40%, the world reacting to the players about 25%, small details about 20%,
  variety and satisfaction about 15%.
- **Every reel gets:**
  - a format from the list above;
  - a hook: 8 words at most, a tension or surprise and never a slogan, chosen from 3 written candidates, plus
    the first frame, which is the reel's most striking moment (the payoff comes first);
  - a shot list that is new for that reel;
  - voice lines;
  - a CTA from the bank (soft only). At most 1 reel in 3 points at the store; the rest say "Follow for more" or
    nothing. The game's name is never in the first line;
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

- **Retention first** (`references/retention.md`). Every render prints `lint` lines: a long end card, nothing
  changing in the first 3 s, slow shots, a wordy hook, the game named in line 1, text under Instagram's UI. Fix
  them, or be able to say why not.

- **Setup:**
  - Run from the reels folder (`days/`, `raw/`, `music/`, `project.json`).
  - `project.json` holds the font, logo, sfx_dir, voice and the palette (match the logo).
  - Each reel is `days/day_NN.json` → `renders/day_NN.mp4`. Named reels work too: `days/generic_reels.json` →
    `renders/generic_reels.mp4`.
  - The config format is in the script's docstring.
- **Pacing (the user's tested middle ground):**
  - A shot arrives together with its line (anchor `"L2-0.3"`) and cuts 0.5–1 s after the line ends (`gaps`).
  - Something changes every 2–3 s, mostly by cutting to a new shot.
  - Zoom only where the moment calls for it: a slow drift inside a shot is fine, a `punch` (gentle push-in) goes
    on a real payoff only, 2 per reel at most and 3 s apart. Never on every word: constant zooming makes people
    feel sick. The lint flags more.
  - A short loop is 5–9 s (`"loop": true, "music": false`); a single moment 7–15 s; a small story 15–25 s; only
    the explainer reaches 30 s.
  - Never speed footage up to fit, and never leave dead air: a silent gap needs a reason on screen.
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
  - The hook shows for the first ~3 s.
  - Burned-in captions are not on every reel. A voiced reel has none unless the plan or the user asks
    (`"captions": true`); a text-led reel's lines are its captions.
  - All text stays inside y 250–1500, clear of Instagram's own UI. Labels go at y≈1450 at the lowest.
  - The ending is 2–3 s of live footage with the logo and CTA over it (`end_style: overlay`, the default). The
    blurred logo card (`card`) is only for a launch announcement.
  - `"vo": false` makes a text-led reel: no narrator, the lines land as text over the music.
  - `project.json` → `"grade"` lifts flat footage a little (e.g. contrast 1.05, saturation 1.1). Text is never graded.
- **Audio:** the game's own SFX are mixed at the right moments, because engines don't record audio.
- **Audio level:** the mix is normalised to about -14 LUFS, Instagram's playback level.
- **QA:** run `python qa.py renders/day_NN.mp4`. It writes the first 3 s (a frame every 0.5 s) and a
  1-frame-per-second strip, with the areas Instagram's UI covers shaded.
  - The opening sheet: would frame 1 stop a scroller with the sound off? If not, re-cut before anything else.
  - The strip: overlapping text, text in the shade, empty shots, characters out of frame, a still ending.

### 6 · Posts (`scripts/make_posts.py`)

Read `references/posts.md`. Each post is `posts/<name>.json` → `posts/out/<name>/01.jpg …` at 1080x1350, cut from
the shots already recorded.
- Slide 1 is the hook and the grid thumbnail: the strongest frame and one short line.
- One idea a slide; the last slide is the logo and a soft CTA.
- Look at `posts/out/<name>_sheet.jpg` yourself, then show it to the user.

### 7 · Captions (`CAPTIONS.md`)

Reels and posts both get one.

- **First line:** the keyword plus the hook, in under 125 characters.
- **Body:** 1–3 sentences of true detail.
- **CTA:** soft, e.g. "Free demo on Steam · link in bio".
- **Hashtags:** 3–5, never more than 5.
- Never "tag/comment/share", because Instagram marks that as engagement bait.

### 8 · Open the Instagram account (with the user, in their browser)

Read `references/instagram-setup.md`. In short:
- Ask for the email first.
- Then fill the sign-up form in the user's own Chrome with them watching (load the `claude-in-chrome` skill).
- The user types the password, birthday, emailed code and any CAPTCHA themselves.
- Then switch the account to Professional (Creator or Business, category Video game), and add the profile photo,
  bio and store link.
- The email goes only into Instagram's own form. Never put it anywhere else.

### 9 · Schedule in Meta Business Suite

Read `references/business-suite.md`.
- Build the schedule table first: date, time, timezone, file, caption.
- Get the user's explicit OK on it, because scheduling publishes to the public.
- Then, in their browser, for each reel: Create reel → upload → caption → schedule. For each post:
  Create post → upload the slides in order → caption → schedule.
- Silent reels (a trending sound) are not scheduled: hand the user the file, caption, the sound's name
  and its start second, with the day and time to post from the phone (`references/short-loops.md`).
- Finally, verify the whole list in the Planner and report what was scheduled, including anything that failed.

### 10 · Read the numbers and fix (after 5–10 reels, or when the user says nobody watches)

Open Insights with the user and use the symptom table in `references/retention.md`: skips in the first 3 s mean
the opening failed, a low average watch time means the middle drags, and so on. Run `qa.py` on the weakest reels,
say plainly what is wrong, re-cut them with a new opening, and change the plan for the reels not yet made. Don't
promise views: a new account starts slowly, and the rates per view are what to judge by.

## Files this skill bundles

- `scripts/make.py`: the reel renderer. It handles AI-voiced (edge-tts), text-led and silent reels, optional
  captions, shots, gentle punch-ins, genre-matched transitions, the live end overlay, loops, music ducking, the HUD
  layer, an optional cover and the retention lint.
- `scripts/make_posts.py`: carousels and single-image posts from the recorded frames.
- `scripts/qa.py`: the opening sheet and the strip of a rendered reel, with Instagram's UI areas shaded.
- `scripts/beats.py`: the beat grid of a trending sound, so a short loop can be cut to it (`uv run`).
- `scripts/compose_reels.py`: the per-reel music synthesiser (numpy/scipy, run with `uv run`).
- `references/style-rules.md`: the user's rules and why.
- `references/retention.md`: why reels don't get watched, hooks, formats, and reading Insights.
- `references/short-loops.md`: under-10-second looping reels and the trending-sound workflow.
- `references/posts.md`: post types, slide rules and captions.
- `references/research.md`: subagent briefs and the analysis template.
- `references/recorder.md`: the in-engine recorder contract and its pitfalls.
- `references/instagram-setup.md`: opening the account safely, with the user.
- `references/business-suite.md`: scheduling the reels.
