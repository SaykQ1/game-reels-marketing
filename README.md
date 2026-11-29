# game-reels-marketing

A [Claude Code](https://claude.com/claude-code) skill for running Instagram Reels marketing for an indie game, from
nothing to scheduled posts. It was built during a real 30-day campaign for *Tidy Botanical*, a cozy asymmetric co-op
garden game made in Unity.

## What it does

1. **Research.** Parallel subagents study the audience, competitors' short-form video, the current Instagram
   algorithm and the game's own code. Together they find the differentiator and the claims the reels must not make.
2. **Plan.** It writes a 30-day reel plan in two phases: demo promotion first, then reels that stay correct after
   release. It also makes a profile photo.
3. **Record.** It captures fresh in-engine shots for every reel. `references/recorder.md` covers the recorder
   design and its pitfalls.
4. **Music.** It composes an original synthesised track for every reel (`scripts/compose_reels.py`).
5. **Render.** It renders 1080x1920 reels with:
   - a voice-over from edge-tts;
   - word-by-word captions;
   - a hook and an end card;
   - music that dips under the voice;
   - transitions that match the genre: dissolve, cut, dip, push or zoom (`scripts/make.py`).
6. **Captions.** It writes the post captions.
7. **Instagram account.** It opens the account with you in your own browser. You type the password, codes and
   CAPTCHA yourself.
8. **Scheduling.** It schedules the reels in Meta Business Suite once you approve the schedule.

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
references/research.md      research subagent briefs and the analysis template
references/recorder.md      in-engine recorder contract and pitfalls
references/instagram-setup.md
references/business-suite.md
scripts/make.py             reel renderer
scripts/compose_reels.py    per-reel music synthesiser
```

## License

MIT. See [LICENSE](LICENSE).
