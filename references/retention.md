# Retention: why reels don't get watched, and what to do about it

Instagram shows a new reel to a small group of non-followers first and widens it only if they keep watching. Adam
Mosseri has named the three signals that matter most: **watch time, likes and sends** (sends count most for reaching
non-followers). So a reel has two jobs, in this order: survive the first second, then be watched to the end.

The first 15 Tidy Botanical reels were well shot and got few views. Looking at the renders frame by frame showed
why, and every item below is now a rule. `make.py` prints a `lint` line for the ones it can measure.

## What was wrong (the audit)

| Found in the renders | Why it loses viewers | The rule now |
|---|---|---|
| 25–33% of each reel was a static logo card (5 s of a 17 s reel) | Nothing happens, so people leave; the average watch time and the replays fall | The logo and CTA sit over live footage for 2–3 s (`end_style: overlay`). No static card |
| The best moment came last (the canary, the dancing neighbours) | Most viewers never reached it | **Open on the payoff.** Frame 1 is the most striking second of the reel |
| Frame 1 was a character standing, with a title over it | A scroller decides in under a second, with the sound off | Frame 1 has motion or a result in it, and the hook says what is odd about it |
| Line 1 was "In Tidy Botanical, …" and every reel ended "Free demo on Steam" | It reads as an advert, and adverts get skipped | Never name the game in the first line. It appears once, at the end |
| All 15 reels had the same shape: narrator, 4–5 shots, logo | The account looks like a campaign, not something to follow | Mix the formats below; no format more than twice in a row |
| Captions re-centred and bounced on every word; labels at y=1560 | Jittery text is tiring; the labels sat under the username and caption | Fixed caption layout; all text inside y 250–1500 (`qa.py` shades the covered areas) |

## The first 3 seconds

- **Frame 1 is the thumbnail of the reel's promise.** Start the first shot at the frame where something is already
  happening (`src_s`), never at the start of an animation.
- **The hook is 8 words at most** and names a tension, a surprise or a question. It is not the reel's title.
  - weak: "ONE BUILDS. ONE GROWS." (a slogan) · "YOU CAN PAINT THE POTS" (a feature)
  - strong: "SOMEONE MOVED INTO OUR BIRDHOUSE" · "MY CO-OP PARTNER CAN'T TOUCH MY HAMMER" · "THE NEIGHBOURS
    PHOTOGRAPHED OUR MESS"
- **Something changes on screen by 3 s**: a cut, or the moment itself happening.
- **It works muted.** The hook and the footage carry it. Check `qa.py`'s opening sheet with no sound.
- Write 3 hooks for each reel and keep the best. If the `hook-writer-sms` or `reels-script` skill is installed, use it.

## The middle

- Something new every 2–3 s: a new shot, a label, a sound. Shots still run at their real speed. A push-in only on
  the payoff, at most twice a reel: constant zooming makes people feel sick.
- One idea a reel. 7–15 s is enough for a single moment; 15–25 s for a small story. Go longer only when every
  second earns it.
- Open a question early ("…and someone moved in") and answer it late. The payoff shot shown at the start may
  return at the end, longer.

## The ending

- 2–3 s, over moving footage, with the logo and one soft CTA. Vary the CTA: most reels need only "Follow for more"
  or none at all. A store CTA on every reel is an advert.
- End where the reel could start again. A reel that loops cleanly gets replays, and replays are watch time.

## Formats (rotate them)

| Format | What it is | Config |
|---|---|---|
| Short loop | 5–9 s, one moment, one meme-style line, a trending sound added in the app (`short-loops.md`) | `"loop": true, "music": false` |
| Moment | One surprising or charming thing, payoff first, 7–12 s | 2–3 shots, 2 lines |
| Text-led | No narrator: on-screen lines over gameplay and music. Feels native, not like an ad | `"vo": false` |
| Before / after | The mess, then the result (`wipe:` or `split:`) | start on the "after" for 1 s |
| Role POV | "POV: you're the Builder and she needs water" | first-person takes |
| Question | "Builder or Gardener?": a choice people send to a friend | ends on the choice, not the logo |
| Dev diary | "I added a canary nobody asked for": a person made this | first person, text-led or the dev's own voice |
| Explainer | What the game is, 20–30 s | the one long format; at most once a week |

A synthetic narrator on every reel makes the account sound like a brand. Prefer text-led, and use the voice where a
line needs timing or warmth. If the user will record their own voice, that beats any TTS: ask.

## After posting: read the numbers, then change one thing

Open Insights with the user after 5–10 reels. Never guess; the numbers say which half of the reel failed.

| Symptom | Meaning | Change |
|---|---|---|
| Few views, and most viewers skip in the first 3 s | The opening fails | New first frame and hook; re-cut with the payoff first |
| People pass 3 s but the average watch time is under half the length | The middle drags or the reel is too long | Cut a shot, shorten to one idea, add punch-ins |
| Watched to the end, few sends or likes | Pleasant but not worth passing on | Sharper "who sends this to whom"; the Question and POV formats |
| Good reach, no profile visits or follows | No reason to follow | A series ("Small details #3"), and a bio that says what the account posts |
| Views come almost only from followers | Not being recommended | Check Account Status for originality or watermark flags; post trial reels once eligible |

Re-cut the 2 weakest reels with a new opening and post them again a few weeks later; a new hook on the same
footage is the cheapest test there is. A new account with few followers also starts slowly whatever it posts, so
judge by the rates above (per view), not by raw view counts, for the first weeks.
