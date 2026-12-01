# Scheduling the reels and posts in Meta Business Suite

Scheduling publishes the reels to the public later, so it's outward-facing. Agree the full schedule with the user
first, and get one explicit "yes" before entering anything.

## 1 · Build the schedule table (and show it)

| Day | Date | Time (user's timezone) | File | Caption (first line) |
|---|---|---|---|---|
| 1 | 2026-12-01 | 18:00 | renders/day_01.mp4 | … |

- **Cadence:** what the user chose (default 1 a day).
- **Time:** 17:00–20:00 local, or Wed/Thu daytime. Sources disagree, so offer a default and let the user pick.
  Keep the same time daily unless Insights say otherwise.
- **Captions** come from `CAPTIONS.md`, with the full text and hashtags.
- **Release day:** if the launch date is known, mark it. That slot gets the "OUT NOW" re-cut, and the following
  reels shift by a day.
- **The scheduling horizon:** Business Suite has a limit on how far ahead you can schedule. Check the limit the
  UI shows. If 30 days don't fit, schedule the first batch now and note when to schedule the rest.

- **Short loops are "manual" rows.** A trending sound can't be attached here, so those reels are posted by the
  user from the phone (`short-loops.md`). List them in the table with their day and time, and don't upload them.

Ask: "Shall I schedule these N reels as shown?" Proceed only on a clear yes.

## 2 · Enter them, in the user's browser

Load the `claude-in-chrome` skill. The user must be logged in to business.facebook.com with the game's Page and
Instagram connected (see `instagram-setup.md`). UI labels change, so read the page.

For each reel, in order:
1. Go to Content / Planner → "Create reel". Make sure **Instagram** is the selected destination; Facebook too only
   if the user wants it.
2. **Upload the mp4.** If the browser tool can't attach local files, ask the user to drag the file in, or to pick
   it in the dialog. Tell them the exact path.
3. **Caption:** paste the full caption from `CAPTIONS.md`.
4. **Cover:** upload `renders/<name>_cover.jpg` (make.py writes it), or choose that frame if the UI only allows a frame.
5. **Audio:** keep the original audio. The music is ours, so no licensed track is needed.
6. **Scheduling:** choose "Schedule", set the date and time from the table, and check the timezone.
7. Confirm, then wait until the reel shows as **Scheduled** before starting the next. If an upload fails, retry
   once. Otherwise note it and move on.

For each feed post: "Create post" → Instagram → add the slides from `posts/out/<name>/` **in order** (01, 02, …)
→ check the order and that the crop is 4:5 → caption → alt text if the UI offers it → Schedule. A single image is
the same with one file.

Go slowly and steadily. One reel at a time is fine; Meta may rate-limit fast repeated uploads. If a "confirm it's
you" or 2FA prompt appears, the user handles it.

## 3 · Verify and report

Open the Planner (the calendar view) and check that every planned slot has its reel at the right time. Report:
- a table of each day, its date and time, and its status (scheduled / failed / not yet, because of the horizon);
- anything that needs the user: failed uploads, files to drag in, or a second batch to schedule later, with the date
  to do it.

Don't claim a reel is scheduled unless the Planner shows it.

## After posting starts

- Check Insights after 5–10 reels: views, the share who skip in the first 3 s, average watch time, sends and
  likes per reach. Use the symptom table in `retention.md` to decide what to change, and move the strongest
  format's reels earlier.
- Once the account qualifies (roughly 1,000 followers), suggest Trial Reels to A/B test hooks.
