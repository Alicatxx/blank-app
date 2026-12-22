ing # 🎈 Blank app template

A simple Streamlit app template for you to modify!

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://blank-app-template.streamlit.app/)

### How to run it on your own machine

Prerequisite: install `uv` if you don't already have it.

```
$ curl -LsSf https://astral.sh/uv/install.sh | sh
```

1. Sync the dependencies

   ```
   $ uv sync
   ```

2. Run the app

   ```
   $ uv run streamlit run streamlit_app.py
   ```

### Deploying to Streamlit Community Cloud

1. Push this repository to GitHub.
2. On Streamlit Community Cloud (https://share.streamlit.io) create a new app and connect your GitHub repo.
3. Set the main file to `streamlit_app.py` and the branch to `main` (or your chosen branch).
4. Streamlit will install packages from `requirements.txt` and launch the app. Your live URL will be provided by Streamlit (for example: https://<your-app>.streamlit.app).

### Accounts

Local accounts are configured in `.streamlit/secrets.toml`, which is ignored by Git. For Streamlit Community Cloud, add the same account entries under **App settings → Secrets**. Each account needs a `password` and `role`; pilot accounts also need `pilot`, `roster_name`, and `team`.

```toml
[accounts.admin]
password = "set-an-admin-password"
role = "admin"

[accounts."pilot@example.invalid"]
password = "set-a-pilot-password"
role = "pilot"
pilot = "Pilot display name"
roster_name = "Exact name in teams.json"
team = "Team name"
```

To enable **Stay signed in on this device**, add `auth_cookie_secret = "..."` to Streamlit secrets and replace the placeholder with a long, random secret. The remembered sign-in expires after 30 days and is cleared when the user signs out or their password changes.

For progress to survive Streamlit Community Cloud restarts, create a Supabase PostgreSQL database and add its full connection string as `SUPABASE_DB_URL` in the app's Streamlit secrets. The app creates its storage table automatically and imports existing JSON data on first load. Without this setting, the app uses local JSON files, which are not guaranteed to survive a hosted restart.

Set `MATCH_RESULTS_WEBHOOK` and `SECURITY_WORK_WEBHOOK` as top-level values in Streamlit secrets. Match results use the first webhook; security-work reports use the second, post as SPC with the SPC logo, and can include an optional Tupperbox command prefix. Include the SPC logo image in the deployed repository's `main` branch so Discord can fetch it for the avatar. Results appear in public leaderboard standings after their individual result post succeeds; grouped promotion standings appear after the grouped result post succeeds.

Pilot logins have a **Team** tab with their team profile, aggregated player social-media counts, trending status, team sponsorships, and match requests. Each eligible login gets one ballot; requests involving Suvara Six show progress toward six player votes, and eligible Suvara Six players can vote on admin-created requests too. Admins can end the vote using its majority (ties reject), explicitly accept/reject, or delete an accidental pending request in **Team Management**. They also manage scheduling, the coin toss, and arena selection. Suvara Six challenge results are recorded from the reserved match in **Season Management**; other challenge results remain resolvable in **Team Management**. Configure `MATCH_REQUESTS_WEBHOOK` in Streamlit secrets to notify Discord of new requests as Sister, with the Sister avatar and `<si:` prefix.

Admins can send sponsorship offers to player accounts and assign per-pilot arena access in the **Management** tab. In **Teams**, select a team in **Manage Teams** to edit its home arena and add sponsorships for pilots on NPC teams (all teams except Suvara Six). The **Arenas** tab manages arenas; brand details and uploaded logos are managed in the **Brand Management** tab and stored in `brands.json`. Sponsorships are stored in `sponsorships.json`, and per-pilot arena access is stored in `arena_assignments.json`.

Sponsorship offers can include an optional message, a term, and optional arena access. The message is shown while the offer is pending and hidden after it is accepted or rejected. Accepted offers notify Discord through `MATCH_REQUESTS_WEBHOOK` as Sister with the sponsor and term. Sponsorship status and removal are managed manually; offers do not expire automatically. Arena benefits appear in the pilot's Arenas list and are available to the sponsored team while active. Team-wide sponsorships can be created in Team Management and are shown on the team's profile.

The admin-only **Social Media** tab records player content and follower growth for Sutra, Holo Muse, and Starpulse in `social_media.json`. Admins can manually add or subtract followers per player and service. Individual and full Suvara Six team posts roll 1d100 per service and pilot, adding the result multiplied by 1,000 and a selected 1x, 2x, 5x, or 10x boost. Team posts roll independently for each included rostered pilot; members can be excluded from a post. Admins can edit a post's description or boost without rerolling, or delete it to reverse its gains. Match wins automatically roll 1d4 per service for each configured pilot on the winning team's roster: 1 adds no followers, while 2, 3, or 4 triggers a d20, d60, or d100 roll multiplied by 1,000. Total followers persist across seasons; season growth resets when a new season starts.

Admins can upload PNG, JPEG, or WebP images up to 15 MB (40 megapixels) for pilots, teams, brands, and arenas. Uploads are resized and optimized as WebP, then saved in the app's existing JSON data files; existing image URLs remain supported.

Season schedules and remaining match, sprint, and leg capacity are managed from the admin-only **Season Management** tab and stored in `season_state.json`. Admins can exclude teams and their players from an individual leg's pairings, or exclude Suvara Six and pair all other eligible teams. Pairings can be set up for every rank outside Suvara Six's rank, with arena/winner editing and one-match-set-at-a-time finalization for each rank. Before finalizing a saved match set, admins can select any subset of pairings for a **New Season Update** announcement with crowd-hype messages; this does not publish winners or points. Finalized league matches retain separate result and post-match hype/salt posts, which can be sent together or individually. Admins can undo a finalized match set to remove its results and reverse team stats, season capacity, and social-media awards; already-sent Discord posts cannot be retracted. Security-work entries can remove Suvara Six season capacity and award 10 league points per match-equivalent, removing capacity from the earliest eligible leg, sprint, and match slots first.

If you want the app available at a custom subdomain like `dhammaranking.streamlit.app`, configure the app name/slug in Streamlit settings when you create the app.
