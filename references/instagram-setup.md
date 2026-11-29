# Opening the game's Instagram account (with the user)

The goal is one Instagram account for the user's own game, opened by the user in their own browser, with Claude
filling the routine fields. Instagram's terms forbid creating accounts by automated means. So this is an **assisted
manual** sign-up: the user is present and does every verification step. Never run it unattended, and never open more
than the one account the user asked for.

## 1 · Ask first

Ask the user, in their language:
- **The email** to sign up with. Ask for it explicitly and wait for the answer. It's best if it's an address they
  control and read, because Instagram emails a code to it. Suggest a dedicated one (e.g. game@studio) if they don't
  want their personal address on it.
- **The handle** they want (offer 3 options from the game name: `gamename`, `gamename.game`, `playgamename`). Also
  the display name (the game's name).

The email is private. Type it only into Instagram's own sign-up field and Meta's own forms. Never put it in a URL,
a search, a log, a file in the repo, or any other site.

## 2 · Sign up, in the user's Chrome

Load the `claude-in-chrome` skill (or `anthropic-skills:chrome-browser`) and follow its rules: work in a new tab,
and get site permission. Then:

1. Open `https://www.instagram.com/accounts/emailsignup/`. Labels change, so read the page rather than trusting
   these steps verbatim.
2. Fill the email, the full name (the game's name) and the username.
3. **Stop at the password.** Ask the user to type it themselves. Never generate, see, store or repeat a password.
4. **The birthday, the emailed confirmation code and any CAPTCHA or "confirm it's you" challenge are typed by the
   user.** Tell them what's on screen and wait.
5. If Instagram blocks or rate-limits the sign-up, stop. Tell the user to finish it on their phone in the
   Instagram app, and carry on from step 3 below once the account exists.

## 3 · Make it a professional account

On instagram.com: Settings → "Account type and tools" → "Switch to professional account".
- Choose **Creator** (best for a solo or indie dev) or **Business**.
- Choose the category **Video game** (or "Games/Toys").
- Keep the account **public**. Reels from private accounts aren't recommended.
- Professional accounts get Insights and Business Suite access, and their Reels can be indexed by search engines.

## 4 · Set up the profile

- **Profile photo:** the 1080x1080 render made in phase 2. Let the user pick the file in the upload dialog if the
  browser tool can't attach local files.
- **Bio**, 150 characters or fewer: what the game is plus the differentiator plus the CTA. For example: "Cozy co-op
  garden game 🌱 One builds, one grows. Free demo on Steam ⬇️".
- **Link:** the store page (Steam etc.).
- **Name field:** the game's name plus a keyword, e.g. "Tidy Botanical · cozy co-op". The name field is searchable.

## 5 · Connect it to Meta Business Suite

Business Suite schedules Instagram posts for professional accounts. It usually needs a Facebook Page linked to the
account.
1. Open `https://business.facebook.com/`. The user logs into Facebook themselves.
2. If there's no Page for the game, create one ("Create Page"): the name is the game's name, the category is
   Video Game.
3. Settings → "Instagram accounts" / "Accounts" → connect the Instagram account. This needs an Instagram login in
   a popup, which the user handles.
4. Confirm that Business Suite shows the Instagram account under the Page, then go on to `business-suite.md`.

Report back: the handle, the profile link, the account type, and whether Business Suite is connected. Don't
report the email or any password.
