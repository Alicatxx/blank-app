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

Admins can create sponsorship offers and assign existing maps as arenas from the **Management** tab. Brand details and uploaded logos are managed in the **Brand Management** tab and stored in `brands.json`; offer responses are stored in `sponsorships.json`, and per-pilot arena access is stored in `arena_assignments.json`.

Admins can upload PNG, JPEG, or WebP images up to 15 MB (40 megapixels) for pilots, teams, brands, and maps. Uploads are resized and optimized as WebP, then saved in the app's existing JSON data files; existing image URLs remain supported.

Season schedules and remaining match, sprint, and leg capacity are managed from the admin-only **Season Management** tab and stored in `season_state.json`. Security-work entries can remove Suvara Six season capacity and award 10 league points per match-equivalent.

If you want the app available at a custom subdomain like `dhammaranking.streamlit.app`, configure the app name/slug in Streamlit settings when you create the app.
