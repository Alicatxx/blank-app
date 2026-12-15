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

Admins can create and delete sponsorship offers, assign home arenas to every team, and assign existing maps as pilot arenas from the **Management** tab. Team home arenas can be selected individually or randomized for any team left on the random option. Brand details and uploaded logos are managed in the **Brand Management** tab and stored in `brands.json`; offer responses are stored in `sponsorships.json`, and per-pilot arena access is stored in `arena_assignments.json`.

The admin-only **Social Media** tab records player content and follower growth for Sutra, Holo Muse, and Starpulse in `social_media.json`. Admins can manually add or subtract followers per player and service. Individual and full Suvara Six team posts roll 1d100 per service and pilot, adding the result multiplied by 1,000 and a selected 1x, 2x, 5x, or 10x boost. Team posts roll independently for each included rostered pilot; members can be excluded from a post. Admins can edit a post's description or boost without rerolling, or delete it to reverse its gains. Match wins automatically roll 1d4 per service for each configured pilot on the winning team's roster: 1 adds no followers, while 2, 3, or 4 triggers a d20, d60, or d100 roll multiplied by 1,000. Total followers persist across seasons; season growth resets when a new season starts.

Admins can upload PNG, JPEG, or WebP images up to 15 MB (40 megapixels) for pilots, teams, brands, and maps. Uploads are resized and optimized as WebP, then saved in the app's existing JSON data files; existing image URLs remain supported.

Season schedules and remaining match, sprint, and leg capacity are managed from the admin-only **Season Management** tab and stored in `season_state.json`. Admins can exclude teams and their players from an individual leg's pairings, or exclude Suvara Six and pair all other eligible teams. Pairings can be set up for every rank outside Suvara Six's rank, with arena/winner editing and one-match-set-at-a-time finalization for each rank. Finalized league matches show their exact Discord result and hype/salt posts with a separate send button per match, so posts can be staggered in the results chat. Security-work entries can remove Suvara Six season capacity and award 10 league points per match-equivalent.

If you want the app available at a custom subdomain like `dhammaranking.streamlit.app`, configure the app name/slug in Streamlit settings when you create the app.
