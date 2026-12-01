# Feed posts: carousels and single images

Reels reach people who don't follow the account. Posts are for the people who then open the profile: they show what
the game is at a glance, they get saved, and a carousel that was scrolled past is often shown again from a later
slide. An account with only reels has an empty-looking grid, so the plan carries both.

**Mix:** about 2 posts for every 5 reels (a 30-day plan: ~22 reels, ~8 posts). Never a post and a reel on the same
day unless the user asks.

## What to post

| Type | Slides | Use it for |
|---|---|---|
| Story carousel | 4–7 | A moment told in steps, ending on the payoff (the birdhouse → the canary) |
| "Meet the roles / plants / neighbours" | 4–8 | Variety: one thing a slide, named |
| Before / after | 2–4 | `images` pairs: the junk-filled garden, then the result |
| Did you know | 3–5 | Small details from the code inventory, one a slide |
| Dev note | 1–3 | A person made this: why a feature exists, what changed this week |
| Single image | 1 | The best still of the week, one line on it or none |
| Launch / demo card | 1–2 | Dates and store news (phase 1 only, or launch day) |

Every claim follows the same truth rule as the reels: it is in the code inventory, and the slide shows it.

## Slides

- **1080x1350 (4:5).** The profile grid shows the centre 3:4, so the script keeps text 90 px inside the edges and
  the sheet outlines that crop on slide 1.
- **Slide 1 is the hook**: the strongest frame and one short line (8 words at most), with `"swipe": true`. It must
  work alone, because it is also what the grid shows.
- **One idea a slide, about 25 words at most.** Use `kicker` for the count ("2 / 5") so people know it ends.
- **The frame does the work.** Use `focus` and `zoom` so the subject fills the slide. Pick frames from the shots
  already recorded (`[clip, seconds]`); if a slide needs a still that doesn't exist, record it.
- **The last slide** is the logo and one soft CTA. No "comment / tag / share".
- Keep one look across a carousel: the same text position on the middle slides, the game's font and palette (the
  script takes them from `project.json`).

## Making them (`scripts/make_posts.py`)

1. Write `posts/<name>.json` (the format is in the script's docstring). Name them by slot: `post_03.json`.
2. Run `python make_posts.py` from the reels folder.
3. **Look at `posts/out/<name>_sheet.jpg`** before showing the user: is slide 1 worth stopping for, is every line
   readable at phone size, is any face or text cut by the crop? Fix the lint lines.
4. Show the user the sheet. Re-pick frames rather than ship a weak slide.

## Captions

Same rules as reel captions (`CAPTIONS.md`, a "Posts" section): the keyword and hook in the first line, 1–3 true
sentences, a soft CTA, 3–5 hashtags. A carousel's caption may be longer, since its readers chose to stop. Write
alt text for each slide (one plain sentence); it helps accessibility and search.
