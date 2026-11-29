# Research: subagent briefs and the analysis template

Spawn all four in one message (`general-purpose` for the web ones, `Explore` for the code). Replace the `<…>` parts.
Every web claim needs a URL and date, and weak sources are marked UNCERTAIN. Never invent numbers.

## 1 · Audience

> Target-audience analysis for an indie game we will market on Instagram Reels. Today is <date>. Use WebSearch (load
> it via ToolSearch "select:WebSearch", with "extended" mode for recent data) and fetch pages to verify. Cite URL and
> date for every claim, and mark weak ones UNCERTAIN.
>
> Game: <name, genre, core loop, the differentiator, solo/co-op, platform, demo status>.
>
> Answer:
> 1. Who plays games like this: age and gender, motivations (Quantic Foundry), and session habits. Include the
>    couples/co-op segment if relevant.
> 2. Who is on Instagram for it: the community hashtags and creators, age bands, and Instagram vs TikTok for
>    discovery.
> 3. 3–4 personas: who they are, what stops them scrolling, what makes them DM a reel, and which part of the game
>    hooks them.
> 4. The pain points and desires to hit.
> 5. Reels implications: tone, what to show, what to avoid, and keywords.
>
> Keep the report under ~1,000 words.

## 2 · Competitors

> How comparable games market themselves with short vertical video (Instagram Reels primarily, TikTok and Shorts as
> evidence). Instagram is mostly login-walled, so also use articles, case studies, howtomarketagame.com,
> gamedeveloper.com, GameDiscover, r/gamedev and press coverage. Cite URLs and never invent follower or view counts.
>
> Our game: <…>. Competitors: <3–4 groups of similar games>.
>
> For each competitor: content formats, hook patterns, viral moments (numbers only when sourced), how they frame
> co-op if any, and their CTAs.
>
> Then synthesise:
> 1. Patterns that work.
> 2. Overused patterns to avoid.
> 3. Gaps our game can own.
> 4. 10 reel concepts, each with a one-line hook and the competitor it's inspired by.
>
> Keep the report under ~1,200 words.

## 3 · Algorithm (re-run every campaign: it changes)

> The latest Instagram Reels ranking and policy updates as of <date>. Cover:
> - Mosseri / @creators statements;
> - the ranking signals (watch time, sends per reach, likes per reach);
> - Trial Reels eligibility;
> - originality and watermark rules;
> - the length limits;
> - the hashtag cap;
> - keywords/SEO and Google indexing;
> - "Your Algorithm" topics;
> - frequency and timing;
> - collabs;
> - engagement-bait rules for CTAs.
>
> Cite sources and flag rumours. End with 10–15 actionable rules for our reels.

What it found in Nov 2026, so you can check whether anything changed:
- Watch time, likes per reach and sends per reach are the top signals, and sends matter most for reaching
  non-followers.
- New Reels are tested on non-followers first.
- Trial Reels need roughly 1,000 followers.
- Watermarked or reposted content isn't recommended.
- Reels up to 3 min can be recommended.
- 5 hashtags at most.
- Keywords in the caption and on screen help search.
- Public pro-account posts can be indexed by Google.
- Explicit "comment / share / tag" asks are non-recommendable.

## 4 · Code inventory (Explore agent, read-only, file:line refs)

> Factual inventory of <game> for marketing, from the code (<path>). Every item needs a file:line ref. If something
> isn't in the code, say so.
>
> 1. The core loop and every mechanic. The differentiator in detail: <e.g. what only role A / only role B can do,
>    and the moments they depend on each other>.
> 2. Variety: every item, plant, crop and structure, and where each goes.
> 3. Small delightful details worth filming. For each, say what it looks like on screen and what triggers it.
> 4. The areas and layout.
> 5. The in-engine recorder (if any): its commands and syntax, and what it can't film.

## The analysis document (`Marketing/research/ANALYSIS.md`)

Sections:
1. Summary (5 bullets).
2. Audience and personas (a table).
3. Competitors (a table: game | what they do | what works | our note).
4. What sets us apart, verified in code: the differentiator with refs, world reactions, variety, other strengths.
5. Claims we must not make: a table of claim → why → what to say instead.
6. Positioning line, pillar mix, things to avoid.
7. Shot bank: each detail → how to film it → whether the recorder can do it.
8. Open questions.
