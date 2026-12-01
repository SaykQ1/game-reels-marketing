# game-reels-marketing

A [Claude Code](https://claude.com/claude-code) skill for running Instagram marketing (reels and feed posts) for an indie game, from
nothing to scheduled posts. It was built during a real 30-day campaign for *Tidy Botanical*, a cozy asymmetric co-op
garden game made in Unity.

## What it does

1. **Research.** Parallel subagents study the audience, competitors' short-form video, the current Instagram
   algorithm and the game's own code. Together they find the differentiator and the claims the reels must not make.
2. **Plan.** It writes a 30-day plan of reels and feed posts in two phases: demo promotion first, then reels that stay correct after
   release. It also makes a profile photo.
3. **Record.** It asks first whether to make a post or a reel (and for a reel, AI voice-over or silent), then captures fresh
   in-engine shots for every reel. `references/recorder.md` covers the recorder
   design and its pitfalls.
4. **Music.** It composes an original synthesised track for every reel (`scripts/compose_reels.py`).
5. **Render.** It renders 1080x1920 reels with:
   - a voice-over from edge-tts;
   - word-by-word captions where a reel needs them (off by default for voiced reels);
   - text-led reels with no narrator, when that fits better;
   - short looping reels (under 10 s) rendered without music, for a trending sound added inside Instagram;
   - a hook, gentle punch-ins on the payoff only, and the logo and CTA over live footage instead of a static end card;
   - lint warnings for the things that lose viewers;
   - music that dips under the voice;
   - transitions that match the genre: dissolve, cut, dip, push or zoom (`scripts/make.py`).
6. **Posts.** It makes carousels and single-image posts (1080x1350) from the same footage (`scripts/make_posts.py`).
7. **Captions.** It writes the captions for reels and posts.
8. **Instagram account.** It opens the account with you in your own browser. You type the password, codes and
   CAPTCHA yourself.
9. **Scheduling.** It schedules the reels and posts in Meta Business Suite once you approve the schedule.
10. **Fixing.** It reads Insights with you and re-cuts reels that aren't being watched (`references/retention.md`).

## Install

Copy the folder into your Claude Code skills directory:

```
git clone https://github.com/SaykQ1/game-reels-marketing ~/.claude/skills/game-reels-marketing
```

Then ask Claude something like "make Instagram reels for my game", or type `/game-reels-marketing`.

## Requirements

- Python 3.10+ with `edge-tts`, `numpy`, `scipy` and `Pillow`
- `ffmpeg` on PATH
- `uv` (optional, for the music script)
- A way to record in-engine frames. The reference describes a Unity recorder.
- [Claude in Chrome](https://claude.com/chrome) for the account and scheduling steps

## Layout

```
SKILL.md                    the workflow, phase by phase
references/style-rules.md   editing rules learned from real feedback
references/retention.md     why reels don't get watched: hooks, formats, reading Insights
references/short-loops.md   short looping reels and the trending-sound workflow
references/posts.md         post types and slide rules
references/research.md      research subagent briefs and the analysis template
references/recorder.md      in-engine recorder contract and pitfalls
references/instagram-setup.md
references/business-suite.md
scripts/make.py             reel renderer
scripts/make_posts.py       carousel and single-image posts
scripts/qa.py               opening sheet and strip of a rendered reel
scripts/beats.py            beat grid of a sound, to cut a reel to it
scripts/compose_reels.py    per-reel music synthesiser
```

## License

MIT. See [LICENSE](LICENSE).
