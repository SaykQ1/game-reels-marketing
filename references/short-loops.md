# Short loops with a trending sound

The user's rule (2026-12-01): the reels were all long. **Some reels must be under 10 s, loop, and carry a sound
that is trending in the US at that moment, added inside Instagram.** They must be memorable: one image or joke
people remember and send, not a small version of a long reel.

**Which reels:** the user chooses per reel between AI voice-over and silent (sound added in Instagram); SKILL.md
asks. Silent reels are mostly short loops like these.

## What a short loop is

- **5–9 s, one moment.** A jump, a reveal, a satisfying action, a reaction. If it needs explaining, it is not this
  format.
- **One line of text, on screen the whole time** (8 words at most), in the voice of a meme, not of an advert:
  "US AFTER WATERING ONE (1) PLANT", "POV: YOUR CO-OP PARTNER 'HELPS'", "ME GUARDING MY HAMMER". The text is the
  joke; the footage is the proof. It makes no claim about the game that the code doesn't back.
- **It loops.** The last frame matches the first, so people watch it two or three times before they notice, and
  every replay counts as watch time. Pick footage that starts and ends in the same pose, or an action that repeats.
- **No logo, no CTA, no end card.** They break the loop. The game's name goes in the caption and the profile.
- **Memorable beats pretty.** Characters doing something silly or deeply satisfying; never scenery.
- Write 5 lines for each loop and keep the one that would make a stranger send it to a friend.

## The sound: trending in the US, added in the app

The file is rendered **without music** (`"music": false`); the trending sound is laid over it inside Instagram when
posting. A sound baked into the file from elsewhere gives no trend benefit (the reel isn't listed under the sound)
and can be muted for copyright.

**Finding it (do this the day the reel is posted; a trend lasts days, not weeks):**
1. In the Instagram app: Professional dashboard → Tips and resources → **Trending audio** (the list is the US
   chart; some accounts outside the US don't see it), or the audio picker's Trending tab when making a reel.
2. Otherwise WebSearch "trending Instagram audio this week" (Buffer and Metricool publish lists), and confirm
   each candidate in the app: open the sound's page and check the count is rising and the top reels are recent and
   American.
3. Prefer a sound whose mood fits the clip and whose trend already has a format (a joke shape people recognise),
   then fit the reel to that format.

**What can stop it, to check before promising anything:**
- **Account type.** Business accounts get only the royalty-free library; most chart songs are missing. A
  **Creator** account has the full music library. If the game's account is Business, ask the user whether to
  switch it.
- **Region.** The sounds on offer follow the account's country. A song trending in the US may be unavailable
  elsewhere. If it isn't in the picker, choose another from the list; don't route around it.
- **Scheduling.** Meta Business Suite and other schedulers cannot attach Instagram's trending sounds. These reels
  are posted **by hand from the phone**. Put them in the calendar as "manual" and give the user the file, the
  caption, the sound's name and the second of the sound to start from.

## Cutting to the beat (optional, and worth it)

If the user sends the sound (a file, or a link to a reel that uses it, fetched with the `watch` skill's yt-dlp):
`uv run beats.py sound.mp3 <start_seconds>` prints a `"beats"` line for the reel's config. Then anchors `"B0"`,
`"B4"` put cuts on the beats, and the action's peak goes on a strong beat. Tell the user the start
second so they pick the same part of the sound in the app. Without the sound, cut on the action and keep the loop
clean; it still works.

## Config

```json
{"loop": true, "music": false, "length": 5.0,
 "hook": "US AFTER WATERING\nONE (1) PLANT", "hook_y": 1330,
 "shots": [[0, "d13_pots_duo", 1.0, 1.0, 1.0], [2.25, "d13_pots_duo", 3.25, 1.06, 1.06]],
 "transition": {"type": "cut"}, "sfx": []}
```

- `loop` holds the hook for the whole reel, drops the end card and eases the last 0.3 s back into the first frame.
- `lines` are left out; `length` sets the duration. Keep the hook clear of the action (`hook_y`).
- A little of the game's own sfx may stay in the file; in the app set the original audio low under the sound.
- Run `qa.py` and compare the first and last frames of the strip: they must match.

## Posting (the user, in the Instagram app)

1. New reel → pick `renders/<name>.mp4`.
2. Audio → search the sound's name → drag to the start second from the plan.
3. Volume: the sound at full, the original audio low or off.
4. Cover: pick a frame in the app. Caption from `CAPTIONS.md`.
5. Share at the planned time. Trending sounds can't be drafted far ahead: if the trend has passed, swap the sound.
