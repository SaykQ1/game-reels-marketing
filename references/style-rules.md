# The user's rules for reels (and why)

Every rule here came from the user rejecting or correcting a reel in the Tidy Botanical campaign. Treat them as the
house style for every game.

## Retention (read `retention.md`)

The user's first 15 reels were not being watched ("reelslarım izlenmiyor"). The audit of those renders set these:
- **Open on the payoff.** Frame 1 is the reel's best moment, already in motion.
- **No static end card.** The logo and CTA go over live footage, 2–3 s.
- **Don't sound like an advert.** The game's name is never in line 1, and most reels don't point at the store.
- **Rotate formats.** A narrator, 4 shots and a logo on every reel was the whole account; now no format runs more
  than twice in a row.
- **All text inside y 250–1500.**
- **Ask first: a post or a reel; for a reel, AI voice-over or silent.** The user (2026-12-02): silent reels get
  their sound inside Instagram, AI voice-over reels continue ("iptal olmadı, sadece bana sorsun"), and the
  skill makes posts too ("başta sorsun post mu reels mi").
- **No cover image and no constant captions.** "Kapak görseli yapmasına gerek yok, sabit altyazı olmasına da
  gerek yok sürekli." Covers are off; captions only where a reel needs them.
- **Not every reel is long.** The user: "reelslar hep uzun, bazen de 10 saniyeden kısa… o dönemde viral olan bir
  ses… Amerika bölgesi… Instagram'ın içinden eklenecek… loop'ta olacak… akılda kalıcı içerikler". So about 1 reel
  in 3 is a short loop: under 10 s, looping, memorable, with a US-trending sound added inside Instagram
  (`short-loops.md`).

## Content

- **Something engaging on screen, every reel.** The characters do things and the reel builds to a payoff: a
  transformation, a reaction or a celebration. A reel of scenery alone (a tree leafing out, a drone over grass) was
  rejected outright: "sadece ağaç olmaz… bidaha hiçbir reelsta böyle ilgi çekici olmayan birşey kullanma" ("just a
  tree won't do… never use anything this unengaging in any reel again"). World reactions are shown as the *result*
  of the players' work, with the players in frame.
- **Lead with the differentiator.** Tidy Botanical's was asymmetric co-op (Builder vs Gardener). The competitor gap
  was "the co-op game where you don't fight", and showing how the roles depend on each other is what sells it.
- **Fresh shots for every reel.** Reusing the same handful of clips across reels was rejected.
- **Show the variety.** Many plants, items and structures exist. Showing only one kind (only onions) was rejected.
- **Small details are gold.** Examples: the canary moving into the finished birdhouse, the neighbour photographing
  the mess, pots hopping as they change colour. Find them in the code inventory.
- **Two things named means two shots.** For example, "solo, or together" shows one character, then both.
- **Only true claims.** Check every line against the code before rendering. These got caught:
  - "3 gardens" when there is one garden with 3 areas;
  - "no timers" when there is an optional play clock (say "no deadlines");
  - fruit on vines that are actually switched off;
  - "the neighbours celebrate" when the shot didn't show it. If the footage doesn't prove a line, cut the line.

## Pacing and look

- **The middle ground.** The first cut was hectic: fast cuts, a shake on every word, a flash on every cut. The second
  was "acayip yavaş" (way too slow): 6.5 s holds with 3–4 s of silence. What the user approved:
  - a new shot arrives with its voice line and cuts 0.5–1 s after the line;
  - shots run 2–4 s;
  - zoom only where it fits the moment, never constant: "yakınlaştırma yerine göre olmalı, mide bulandırıcı
    olamamalı" (zoom must suit the moment, never nauseating). At most 2 push-ins a reel, 3 s apart;
  - reels run 7–25 s;
  - this is still not the hectic first cut: no shake on every word, no flash on every cut;
  - a longer explainer reel is fine when the user asks for one.
- **Transitions match the game, not a fixed house style.** For Tidy Botanical (cozy) the user liked soft dissolves,
  and then said the render style must follow each game's content and tone ("oyunun içeriği ve tarzına göre
  olmalı").
  - Pick from `dissolve`, `cut`, `dip`, `push` and `zoom` by genre and mood (see make.py), state why in the plan,
    and confirm it on the first reel.
  - Flash and shake stay rare accents in any style.
- **Never speed footage up** to fit a length.
- **Every reel gets its own music.** One shared track across all reels was rejected. The exception is a short
  loop, which is rendered without music and gets its trending sound in the app.
- **English** voice, captions and CTA, unless the user says otherwise.

## Safety and privacy

- **No names in public video.** The game HUD showed the user's name ("<name> · Builder") in the player list. Keep only
  the needed part of any HUD layer (`ui_keep`), and keep lobby name badges hidden.
- **CTAs are soft.** "Free demo on Steam", "Wishlist on Steam", "Follow for more", "Link in bio". Never ask people to
  tag, comment or share; Instagram demotes that as engagement bait.
- **Release-proof phase.** The last two weeks never mention the demo, a wishlist or a date, so nothing goes stale on
  launch day.

## Working with the user

- Show each reel (open the mp4) and a 1-frame-per-second strip, and ask before moving on, unless they say to keep
  going ("14. güne kadar durma", i.e. "don't stop until day 14"). Even then, check every shot yourself.
- When something is weak, say so and re-shoot. Don't ship it and hope.
