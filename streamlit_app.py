import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from urllib.parse import quote, parse_qs, unquote, urlparse
import urllib.request
import urllib.error
import base64
import random
import json
import re
import os
import html
import hmac
import hashlib
import copy
from pathlib import Path
from io import BytesIO
from PIL import Image, ImageOps, UnidentifiedImageError
from persistence import (
    PersistentStorageError,
    ensure_supabase_table,
    load_json_payload,
    save_json_payload,
)
try:
    import extra_streamlit_components as stx
except ModuleNotFoundError as error:
    if error.name != "extra_streamlit_components":
        raise
    stx = None

# Page configuration
LOTUS_ICON_PATH = Path(__file__).resolve().parent / "ui_assets" / "sutra-lotus-icon.png"
LOTUS_ICON_DATA_URI = "data:image/png;base64," + base64.b64encode(LOTUS_ICON_PATH.read_bytes()).decode("ascii")
SECURITY_WORK_LOGO_PATH = Path(__file__).resolve().parent / "Black_Clean_Technology_Logo_20260626_075345_0000.png"
SECURITY_WORK_AVATAR_URL = (
    "https://raw.githubusercontent.com/Alicatxx/blank-app/main/"
    "Black_Clean_Technology_Logo_20260626_075345_0000.png"
)
SISTER_AVATAR_URL = (
    "https://raw.githubusercontent.com/Alicatxx/blank-app/main/"
    "20260318_193658.png"
)
st.set_page_config(page_title="Mara Rank", page_icon=LOTUS_ICON_DATA_URI, layout="wide")


def show_save_confirmation(message):
    st.session_state["save_confirmation"] = message


# Styling
st.markdown("""
    <style>
    :root {
        color-scheme: dark;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }

    body, .stApp, .main {
        background: radial-gradient(circle at top left, rgba(176, 37, 91, 0.16), transparent 22%),
                    radial-gradient(circle at bottom right, rgba(111, 21, 76, 0.14), transparent 20%),
                    linear-gradient(180deg, #190a13 0%, #0c050a 44%, #080409 100%) !important;
        color: #f5eaf0;
    }

    .stApp {
        min-height: 100vh;
        background-attachment: fixed !important;
    }

    .stButton>button, [data-testid="stFormSubmitButton"]>button,
    [data-testid="stPopover"]>button {
        background: linear-gradient(135deg, rgba(181, 41, 91, 0.94), rgba(91, 15, 49, 0.96));
        color: #fff0f5 !important;
        border: 1px solid rgba(250, 112, 157, 0.38) !important;
        border-radius: 14px !important;
        box-shadow: 0 0 24px rgba(199, 48, 101, 0.16) !important;
        transition: transform .16s ease, box-shadow .16s ease;
    }

    .stButton>button:hover, [data-testid="stFormSubmitButton"]>button:hover,
    [data-testid="stPopover"]>button:hover {
        transform: translateY(-1px);
        box-shadow: 0 0 30px rgba(222, 65, 119, 0.25) !important;
    }

    input, textarea, select {
        background: rgba(27, 8, 19, 0.92) !important;
        color: #f5eaf0 !important;
        border: 1px solid rgba(226, 91, 139, 0.26) !important;
        box-shadow: inset 0 0 20px rgba(164, 34, 79, 0.08);
        border-radius: 12px !important;
    }

    .stTextInput>div>label, .stNumberInput>div>label, .stSelectbox>div>label, .stTextArea>div>label {
        color: #e9bfd0 !important;
    }

    .css-1d391kg, .css-1v0mbdj, .css-1gk10fy, .css-10trblm, .css-ffhzg2, .css-1v0mbdj, .css-1lcbmhc {
        background: rgba(17, 7, 14, 0.78) !important;
        border: 1px solid rgba(213, 91, 137, 0.14) !important;
        box-shadow: 0 0 45px rgba(121, 26, 66, 0.08) !important;
        backdrop-filter: blur(22px);
        border-radius: 20px !important;
    }

    .stMarkdown, .stDataFrame, .stDataFrameWrapper, .streamlit-expanderContent, .streamlit-expanderHeader {
        color: #f0e2e9 !important;
    }

    .css-1t0vk4w, .css-1gk10fy, .css-1outpf7, .css-1hm5j4d {
        border-radius: 20px !important;
        border: 1px solid rgba(213, 91, 137, 0.12) !important;
        background: rgba(23, 8, 17, 0.78) !important;
    }

    .stTabs [role="tab"] {
        color: #e8c1d1 !important;
    }

    .stTabs [role="tab"][aria-selected="true"] {
        background: rgba(154, 34, 77, 0.28) !important;
        border: 1px solid rgba(235, 105, 149, 0.32) !important;
        border-radius: 16px !important;
    }

    div[data-testid="stTabs"] [role="tablist"] {
        position: sticky;
        top: 0;
        z-index: 999;
        background: rgba(14, 5, 11, 0.96);
        backdrop-filter: blur(14px);
        overflow-x: auto;
        flex-wrap: nowrap;
    }

    .sutra-tab-divider {
        display: flex;
        justify-content: center;
        width: 100%;
        margin: -0.65rem 0 1rem;
        pointer-events: none;
    }

    .sutra-tab-divider img {
        display: block;
        width: min(100%, 480px) !important;
        max-height: 56px;
        object-fit: contain;
    }

    .league-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin: 18px 0 8px;
        padding: 10px 14px;
        border-radius: 12px;
        background: linear-gradient(90deg, rgba(143, 28, 70, 0.2), rgba(72, 17, 50, 0.2));
        border: 1px solid rgba(217, 91, 138, 0.18);
    }

    .league-name {
        font-size: 1.05rem;
        font-weight: 700;
        letter-spacing: 0.02em;
        color: #f7eaf0;
    }

    .league-count {
        color: #c4a9b5;
        font-size: 0.82rem;
    }

    .team-ranking-row {
        display: grid;
        grid-template-columns: 52px 62px minmax(140px, 1fr) 110px 90px;
        align-items: center;
        gap: 10px;
        min-height: 82px;
        margin: 6px 0;
        padding: 10px 14px;
        border-radius: 12px;
        background: rgba(43, 14, 31, 0.84);
        border: 1px solid rgba(202, 111, 149, 0.14);
    }

    .team-ranking-row.top-three {
        background: linear-gradient(90deg, rgba(90, 54, 44, 0.88), rgba(43, 14, 31, 0.84));
        border-color: rgba(255, 190, 92, 0.18);
    }

    .team-details {
        margin: 6px 0;
    }

    .team-details > summary {
        list-style: none;
        cursor: pointer;
    }

    .team-details > summary::-webkit-details-marker {
        display: none;
    }

    .team-details > summary:after {
        content: " +";
        color: #d5a5bb;
        font-size: 0.9rem;
        position: absolute;
        right: 14px;
        margin-top: -54px;
    }

    .team-details[open] > summary:after {
        content: " −";
    }

    .team-details-content {
        margin: 0 8px 10px;
        padding: 16px;
        border-radius: 0 0 12px 12px;
        background: rgba(24, 8, 18, 0.94);
        border: 1px solid rgba(202, 111, 149, 0.14);
    }

    .team-medal-gold { border-color: rgba(255, 196, 75, 0.38) !important; }
    .team-medal-silver { border-color: rgba(210, 224, 236, 0.34) !important; }
    .team-medal-bronze { border-color: rgba(205, 127, 50, 0.36) !important; }
    .team-ranking-row.team-medal-gold {
        background: linear-gradient(100deg, rgba(132, 91, 24, 0.88), rgba(67, 39, 43, 0.86), rgba(43, 14, 31, 0.84));
    }
    .team-ranking-row.team-medal-silver {
        background: linear-gradient(100deg, rgba(100, 116, 132, 0.84), rgba(48, 37, 52, 0.86), rgba(43, 14, 31, 0.84));
    }
    .team-medal-gold .team-rank { color: #ffd86b; }
    .team-medal-silver .team-rank { color: #d8e3ea; }
    .team-medal-bronze .team-rank { color: #d89a5b; }

    .team-rank {
        font-size: 1.45rem;
        font-weight: 800;
        color: #f4fbff;
    }

    .team-logo {
        width: 58px;
        height: 58px;
        border-radius: 50%;
        object-fit: cover;
        border: 2px solid rgba(234, 178, 199, 0.2);
        background: #1b0912;
    }

    .team-name {
        font-size: 1rem;
        font-weight: 700;
        color: #f4fbff;
    }

    .team-points {
        text-align: right;
        font-size: 1.05rem;
        font-weight: 800;
        color: #f4fbff;
    }

    .team-change {
        text-align: right;
        font-size: 0.78rem;
        font-weight: 800;
    }

    .team-change.up { color: #57d98a; }
    .team-change.down { color: #ff7373; }
    .team-change.flat { color: #93a4b5; }

    .pilot-mech-title {
        margin-top: -0.3rem;
        margin-bottom: 0.55rem;
        color: #f2dce6;
        font-size: clamp(1.7rem, 3vw, 2.5rem);
        font-weight: 750;
        line-height: 1.12;
    }

    .pilot-profile-meta {
        color: #d5b9c6;
        font-size: 0.92rem;
        line-height: 1.8;
    }

    .pilot-hero {
        display: flex;
        align-items: center;
        gap: clamp(22px, 4vw, 48px);
        margin: 0 0 22px;
        padding: clamp(22px, 4vw, 44px);
        border: 1px solid rgba(248, 177, 201, 0.3);
        border-radius: 22px;
        background: linear-gradient(118deg, #58112f 0%, #861c4a 58%, #a82d5d 100%);
        box-shadow: 0 18px 48px rgba(21, 4, 13, 0.42);
        color: #f7f8ff;
    }

    .pilot-hero-identity {
        flex: 1;
        min-width: 0;
    }

    .pilot-portrait-stack {
        position: relative;
        flex: 0 0 158px;
        width: 158px;
        height: 158px;
    }

    .pilot-portrait-frame {
        position: absolute;
        top: 0;
        left: 0;
        width: 142px;
        height: 142px;
        padding: 6px;
        border: 2px solid rgba(245, 248, 255, 0.85);
        border-radius: 50%;
        background: rgba(255, 223, 234, 0.16);
        box-shadow: 0 0 0 5px rgba(255, 223, 234, 0.16);
        overflow: hidden;
    }

    .pilot-team-logo-badge {
        position: absolute;
        right: -3px;
        bottom: -3px;
        z-index: 1;
        width: 66px;
        height: 66px;
        padding: 4px;
        overflow: hidden;
        border: 2px solid rgba(245, 248, 255, 0.95);
        border-radius: 50%;
        background: #451127;
        box-shadow: 0 5px 16px rgba(21, 4, 13, 0.5);
    }

    .pilot-portrait-frame img {
        display: block;
        width: 100% !important;
        height: 100% !important;
        border-radius: 50%;
        object-fit: cover;
    }

    .pilot-team-logo-badge img {
        display: block;
        width: 100% !important;
        height: 100% !important;
        border-radius: 50%;
        object-fit: cover;
    }

    .pilot-hero-intro {
        margin: 0;
        color: rgba(255, 237, 244, 0.82);
        font-size: clamp(1.3rem, 2.7vw, 2rem);
        font-weight: 400;
    }

    .pilot-hero-mech {
        margin: 0 0 16px;
        color: #fff;
        font-size: clamp(1.7rem, 3.2vw, 2.7rem);
        font-weight: 750;
        line-height: 1.12;
    }

    .pilot-hero-meta {
        display: flex;
        flex-wrap: nowrap;
        align-items: center;
        gap: clamp(14px, 2.4vw, 32px);
        color: rgba(250, 251, 255, 0.94);
        font-size: 0.86rem;
    }

    .pilot-hero-meta span {
        white-space: nowrap;
    }

    .pilot-hero-meta strong {
        margin-right: 5px;
        color: rgba(255, 218, 231, 0.74);
        font-size: 0.68rem;
        letter-spacing: 0.09em;
        text-transform: uppercase;
    }

    .brand-card-heading {
        display: flex;
        align-items: center;
        gap: 12px;
        min-height: 58px;
    }

    .brand-card-disclosure > summary {
        cursor: pointer;
        list-style: none;
    }

    .brand-card-disclosure > summary::-webkit-details-marker {
        display: none;
    }

    .brand-card-disclosure[open] > summary {
        margin-bottom: 12px;
    }

    .brand-card-details {
        padding: 12px 0 0 64px;
        border-top: 1px solid rgba(232, 153, 183, 0.2);
        color: #ebd7e0;
    }

    .brand-card-logo {
        display: grid;
        flex: 0 0 52px;
        width: 52px;
        height: 52px;
        place-items: center;
        overflow: hidden;
        border: 1px solid rgba(232, 153, 183, 0.25);
        border-radius: 50%;
        background: linear-gradient(135deg, rgba(168, 42, 91, 0.75), rgba(48, 12, 31, 0.94));
        color: #fff0f5;
        font-size: 0.82rem;
        font-weight: 800;
        letter-spacing: 0.05em;
    }

    .brand-card-logo img {
        width: 100% !important;
        height: 100% !important;
        object-fit: cover;
    }

    .brand-card-name {
        color: #faeaf1;
        font-size: 1rem;
        font-weight: 750;
    }

    .brand-card-status {
        color: #c9aebb;
        font-size: 0.78rem;
    }

    .pilot-dials {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 8px;
        margin-top: 20px;
    }

    .pilot-dial {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 7px;
        text-align: center;
        color: #d5b9c6;
        font-size: 0.75rem;
    }

    .pilot-dial-ring {
        display: grid;
        width: 76px;
        height: 76px;
        place-items: center;
        border-radius: 50%;
        background: conic-gradient(#e45188 var(--dial-progress), rgba(197, 138, 163, 0.18) 0);
    }

    .pilot-dial-value {
        display: grid;
        width: 62px;
        height: 62px;
        place-items: center;
        border-radius: 50%;
        background: #190913;
        color: #f5fbff;
        font-size: 0.88rem;
        font-weight: 750;
    }

    .rank-card {
        background: linear-gradient(135deg, rgba(157, 36, 80, 0.2), rgba(42, 12, 31, 0.84));
        padding: 20px;
        border-radius: 18px;
        color: #f5eaf0;
        margin: 12px 0;
        border: 1px solid rgba(213, 91, 137, 0.2);
        box-shadow: 0 0 30px rgba(158, 33, 76, 0.12);
    }

    .rank-title { font-size: 24px; font-weight: bold; }
    .rank-progress { font-size: 14px; margin-top: 10px; }
    .match-win { background-color: #184921; }
    .match-loss { background-color: #5d1313; }

    .css-1v0mbdj, .css-1gk10fy, .css-1outpf7, .css-1t0vk4w {
        background-image: radial-gradient(circle at top left, rgba(178, 44, 94, 0.12), transparent 25%);
    }

    img {
        max-width: 100% !important;
        height: auto !important;
    }

    .stApp .block-container {
        padding-left: 16px !important;
        padding-right: 16px !important;
    }

    @media (max-width: 980px) {
        .stApp .block-container {
            padding-left: 10px !important;
            padding-right: 10px !important;
        }

        .stButton>button, [data-testid="stFormSubmitButton"]>button,
        [data-testid="stPopover"]>button {
            width: 100% !important;
            min-width: 0 !important;
        }

        .stDataFrame, .stDataFrameWrapper, .streamlit-expanderContent, .streamlit-expanderHeader,
        .css-1d391kg, .css-1v0mbdj, .css-1gk10fy, .css-10trblm, .css-ffhzg2, .css-1lcbmhc,
        .css-1t0vk4w, .css-1outpf7, .css-1hm5j4d {
            width: 100% !important;
            min-width: 0 !important;
        }

        .stTabs [role="tab"] {
            font-size: 0.95rem !important;
            padding: 0.72rem 0.8rem !important;
        }

        .rank-card {
            padding: 14px !important;
        }

        .stTextInput>div>label, .stNumberInput>div>label, .stSelectbox>div>label,
        .stMarkdown, .stDataFrameWrapper {
            font-size: 0.95rem !important;
        }
    }

    @media (max-width: 640px) {
        .pilot-hero {
            align-items: flex-start;
            flex-direction: column;
        }

        .pilot-hero-meta {
            flex-wrap: wrap;
            gap: 9px 16px;
        }

        .stTabs [role="tab"] {
            font-size: 0.88rem !important;
            padding: 0.65rem 0.65rem !important;
        }

        .sutra-tab-divider img {
            max-height: 44px;
        }

        .stMetric, .stMetricBlock {
            padding: 0.8rem 0.8rem !important;
        }

        .stMarkdown, .stTextInput>div>label, .stNumberInput>div>label, .stSelectbox>div>label {
            font-size: 0.9rem !important;
        }

        .stButton>button, button {
            font-size: 0.95rem !important;
        }
    }
    </style>
""", unsafe_allow_html=True)


def render_sutra_tab_divider(name):
    image_path = Path(__file__).parent / "ui_assets" / f"sutra-divider-{name}.png"
    image_data = base64.b64encode(image_path.read_bytes()).decode("ascii")
    st.markdown(
        '<div class="sutra-tab-divider" aria-hidden="true">'
        f'<img src="data:image/png;base64,{image_data}" alt="">'
        '</div>',
        unsafe_allow_html=True
    )


# Sample data
RANKS = {
    "Samyak-Dristi": {"min_rating": 0, "color": "#1403FC", "icon": "🜈"},
    "Samyak-Samkalpa": {"min_rating": 1000, "color": "#00FF4C", "icon": "🜇"},
    "Samyag-Vāc": {"min_rating": 1500, "color": "#FF1E00", "icon": "🜆"},
    "Samyak-Karmānta": {"min_rating": 2000, "color": "#FFFEFC", "icon": "🜅"},
    "Samyag-Ájīva": {"min_rating": 2500, "color": "#07CFFC", "icon": "🜄"},
    "Samyag-Vyāyāma": {"min_rating": 3000, "color": "#E5FF00", "icon": "🜃"},
    "SampaJanna": {"min_rating": 3500, "color": "#AE00FF", "icon": "🜂"},
    "Deva Samyak-Samādhi": {"min_rating": 4000, "color": "#FF6B00", "icon": "🜁"},
}

MECHS = [
    "Archer", "Bombard", "Rainmaker", "Seeder", "Sniper", "Hive", "Information", "Medusa", "Mirage", "Specter", "Witch", "Aegis", "Barricade", "Bastion", "Goliath", "Ace", "Assault", "Berserker", "Breacher", "Cataphract", "Demolisher", "Hornet", "Ronin", "Engineer", "Operator", "Priest", "Scourer", "Scout", "Support", "GMS Everest", "GMS Sagarmatha", "GMS Chomolungma", "ISP-N Blackbear", "ISP-N Caliban", "ISP-N Drake", "ISP-N Nelson", "ISP-N Raleigh", "ISP-N Tortuga", "ISP-N Vlad", "ISP-N Zheng", "ISP-N Storebeker", "ISP-N Empakaai", "ISP-N Kidd", "SSC Atlas", "SSC Dusk Wing", "SSC Metalmarl", "SSC Mourning Cloak", "SSC Swallowtail", "SSC Monarch", "SSC Viceroy", "SSC Emperor", "SSC Calendula",
    "HO Balor", "HO Goblin", "HO Gorgon", "HO Hydra", "HO Manticore", "HO Minotaur", "HO Pegasus", "HO Kobold", "HO Lich", "HA Gilgamesh", "HA Barbarossa", "HA Genghis", "HA Napoleon", "HA Saladin", "HA Sherman", "HA Tokugawa", "HA Sunzi",
]

LEGACY_MECH_REMAP = {
    "Atlas": "SSC Atlas",
    "Behemoth": "HA Barbarossa",
    "Bishop": "HO Goblin",
    "Dawneye": "Engineer",
    "Dominator": "Assault",
    "Kestrel": "Hornet",
    "Maverick": "Ace",
    "Oklop": "Bastion",
    "Paladin": "HA Saladin",
    "Phantom": "Mirage",
    "Rampart": "Barricade",
    "Sabre": "Ronin",
    "Spectre": "Specter",
    "Stalker": "Scout",
    "Tempest": "ISP-N Raleigh",
    "Watcher": "Information",
    "Weaver": "Seeder",
    "Nova": "SSC Monarch",
    "Rhino": "Cataphract",
    "Kaiju": "HO Balor",
    "Maestro": "SSC Emperor",
    "Piper": "SSC Dusk Wing",
    "Purifier": "HA Tokugawa",
    "Titan": "Goliath",
    "Vortex": "HO Hydra",
    "Ironclad": "Bastion",
    "Shadow": "Mirage",
    "Phoenix": "HA Gilgamesh",
    "Astraeus": "SSC Viceroy",
}


def canonicalize_mech_name(mech_name):
    if not mech_name:
        return ""

    normalized = str(mech_name).strip()
    if normalized in MECHS:
        return normalized

    remapped = LEGACY_MECH_REMAP.get(normalized, "")
    if remapped in MECHS:
        return remapped

    return ""

MAPS = ["Steel Valley", "Crimson Canyon", "Azure Wastes", "Neon City", "Volcanic Core"]
SEASON_PROMOTION_SPOTS = 3
TEAM_POINTS_RESET_REVISION = 1

DEFAULT_TEAMS = [
    {
        "id": "team_1",
        "name": "Quantrix",
        "tier": "Deva Samyak-Samādhi",
        "points": 0,
        "wins": 12,
        "losses": 5,
        "created": datetime.now().isoformat(),
        "players": ["Shiva (Ha-Rin)","Yamajara (Kanae tobik)","Skanda (Arik Madi)","Indra (Ayet)"],
        "player_mechs": {"Astra": "SSC Atlas", "Blaze": "HA Barbarossa", "Cipher": "HO Goblin", "Dynamo": "Engineer", "Echo": "Assault", "Falcon": "Hornet"}
    },
    {
        "id": "team_2",
        "name": "Shadows Grasp",
        "tier": "Deva Samyak-Samādhi",
        "points": 0,
        "wins": 14,
        "losses": 7,
        "created": datetime.now().isoformat(),
        "players": ["Nova", "Rogue", "Sable", "Talon", "Viper", "Warden"],
        "player_mechs": {"Nova": "SSC Monarch", "Rogue": "Barricade", "Sable": "Ronin", "Talon": "Specter", "Viper": "Scout", "Warden": "ISP-N Raleigh"}
    },
    {
        "id": "team_3",
        "name": "Platinum Style",
        "tier": "Deva Samyak-Samādhi",
        "points": 0,
        "wins": 13,
        "losses": 6,
        "created": datetime.now().isoformat(),
        "players": ["Hex", "Ion", "Jinx", "Kestrel", "Lumina", "Maverick"],
        "player_mechs": {"Hex": "Witch", "Ion": "Seeder", "Jinx": "Berserker", "Kestrel": "Hornet", "Lumina": "SSC Emperor", "Maverick": "Ace"}
    },
    {
        "id": "team_4",
        "name": "The Four Lords",
        "tier": "Deva Samyak-Samādhi",
        "points": 0,
        "wins": 13,
        "losses": 6,
        "created": datetime.now().isoformat(),
        "players": ["Hex", "Ion", "Jinx", "Kestrel", "Lumina", "Maverick"],
        "player_mechs": {"Hex": "Witch", "Ion": "Seeder", "Jinx": "Berserker", "Kestrel": "Hornet", "Lumina": "SSC Emperor", "Maverick": "Ace"}
    }
]

# Persistent storage for teams and images
DATA_DIR = Path(__file__).resolve().parent
TEAMS_FILE = DATA_DIR / "teams.json"
IMAGES_FILE = DATA_DIR / "images.json"
MATCHES_FILE = DATA_DIR / "matches.json"
MAPS_FILE = DATA_DIR / "maps.json"
SECURITY_FILE = DATA_DIR / "security.json"
SPONSORSHIPS_FILE = DATA_DIR / "sponsorships.json"
BRANDS_FILE = DATA_DIR / "brands.json"
ARENA_ASSIGNMENTS_FILE = DATA_DIR / "arena_assignments.json"
SEASON_STATE_FILE = DATA_DIR / "season_state.json"
SOCIAL_MEDIA_FILE = DATA_DIR / "social_media.json"
TEAM_CHALLENGES_FILE = DATA_DIR / "team_challenges.json"
DELETED_TEAMS_FILE = DATA_DIR / "deleted_teams.json"
SNAPSHOTS_DIR = DATA_DIR / "snapshots"
MAX_SNAPSHOTS_PER_KIND = 120
PERSISTENT_DATA_FILES = {
    "teams.json",
    "images.json",
    "matches.json",
    "maps.json",
    "security.json",
    "sponsorships.json",
    "brands.json",
    "arena_assignments.json",
    "season_state.json",
    "social_media.json",
    "team_challenges.json",
    "deleted_teams.json",
}

DEFAULT_BRANDS = [{
    "id": "emberline",
    "name": "Emberline",
    "logo_url": "",
    "description": "Sports fashion house supporting the Emberline Rookies."
}]

SEASON_LEGS = 2
SPRINTS_PER_LEG = 2
MATCHES_PER_SPRINT = 4
MATCHES_PER_LEG = SPRINTS_PER_LEG * MATCHES_PER_SPRINT
MATCHES_PER_SEASON = SEASON_LEGS * MATCHES_PER_LEG
MATCH_WIN_POINTS = 10
MATCH_DRAW_POINTS = 5
SOCIAL_MEDIA_SERVICES = ("Sutra", "Holo Muse", "Starpulse")
SOCIAL_MEDIA_MULTIPLIERS = (1, 2, 5, 10)


def write_json_atomic(file_path, payload, *, default_serializer=None):
    storage_key = (
        file_path.name
        if file_path.name in PERSISTENT_DATA_FILES
        else ""
    )
    save_json_payload(
        file_path,
        payload,
        database_url=SUPABASE_DB_URL if storage_key else "",
        storage_key=storage_key,
        default_serializer=default_serializer
    )


def load_json_data(file_path):
    storage_key = (
        file_path.name
        if file_path.name in PERSISTENT_DATA_FILES
        else ""
    )
    try:
        return load_json_payload(
            file_path,
            database_url=SUPABASE_DB_URL if storage_key else "",
            storage_key=storage_key
        )
    except PersistentStorageError as error:
        st.error(str(error))
        raise


def create_snapshot(kind, payload):
    """Persist a timestamped snapshot file for recovery after host sleep/wake."""
    if not kind:
        return False

    try:
        SNAPSHOTS_DIR.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        snapshot_path = SNAPSHOTS_DIR / f"{timestamp}_{kind}.json"
        snapshot_payload = {
            "kind": kind,
            "created_at": datetime.now().isoformat(),
            "payload": payload,
        }
        write_json_atomic(snapshot_path, snapshot_payload, default_serializer=str)
        cleanup_old_snapshots(kind, keep=MAX_SNAPSHOTS_PER_KIND)
        return True
    except Exception:
        return False


def cleanup_old_snapshots(kind, keep=MAX_SNAPSHOTS_PER_KIND):
    prefix = f"_{kind}.json"
    snapshot_files = sorted(
        [p for p in SNAPSHOTS_DIR.glob(f"*{prefix}") if p.is_file()],
        key=lambda p: p.name,
        reverse=True,
    )
    for old_file in snapshot_files[keep:]:
        try:
            old_file.unlink()
        except Exception:
            pass


def load_latest_snapshot_payload(kind):
    """Return the most recent snapshot payload for a given kind, if available."""
    try:
        candidates = sorted(
            [p for p in SNAPSHOTS_DIR.glob(f"*_{kind}.json") if p.is_file()],
            key=lambda p: p.name,
            reverse=True,
        )
    except Exception:
        return None

    for candidate in candidates:
        try:
            with candidate.open("r", encoding="utf-8") as f:
                snapshot = json.load(f)
            if isinstance(snapshot, dict):
                payload = snapshot.get("payload")
                if payload is not None:
                    return payload
        except Exception:
            continue
    return None


def show_save_failure(kind, file_path, err):
    st.error(
        f"Could not save {kind} data to {file_path}. "
        f"Changes are still in memory for this session. Error: {err}"
    )


def load_deleted_teams_from_disk():
    try:
        found, data = load_json_data(DELETED_TEAMS_FILE)
        if found and isinstance(data, dict):
            ids = data.get("ids", [])
            names = data.get("names", [])
            return {
                "ids": [str(x).strip() for x in ids if str(x).strip()],
                "names": [str(x).strip().lower() for x in names if str(x).strip()],
            }
    except PersistentStorageError:
        raise
    except (OSError, json.JSONDecodeError):
        return {"ids": [], "names": []}
    return {"ids": [], "names": []}


def save_deleted_teams_to_disk(deleted_teams):
    try:
        payload = {
            "ids": [str(x).strip() for x in deleted_teams.get("ids", []) if str(x).strip()],
            "names": [str(x).strip().lower() for x in deleted_teams.get("names", []) if str(x).strip()],
        }
        write_json_atomic(DELETED_TEAMS_FILE, payload)
        return True
    except Exception:
        return False


def filter_deleted_teams(teams):
    deleted = load_deleted_teams_from_disk()
    deleted_ids = set(deleted.get("ids", []))
    deleted_names = set(deleted.get("names", []))
    if not deleted_ids and not deleted_names:
        return teams

    filtered = []
    for team in teams:
        team_id = str(team.get("id", "")).strip()
        team_name = str(team.get("name", "")).strip().lower()
        if team_id in deleted_ids or team_name in deleted_names:
            continue
        filtered.append(team)
    return filtered


def get_deleted_team_name_set():
    deleted = load_deleted_teams_from_disk()
    return set(deleted.get("names", []))

def load_teams_from_disk():
    backup_file = DATA_DIR / "teams.backup.json"

    try:
        found, data = load_json_data(TEAMS_FILE)
        if found and isinstance(data, list):
            filtered = filter_deleted_teams(data)
            if len(filtered) != len(data):
                write_json_atomic(TEAMS_FILE, filtered)
            return filtered
    except PersistentStorageError:
        raise
    except (OSError, json.JSONDecodeError):
        pass

    if backup_file.exists():
        try:
            with backup_file.open("r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    filtered = filter_deleted_teams(data)
                    write_json_atomic(TEAMS_FILE, filtered)
                    return filtered
        except PersistentStorageError:
            raise
        except Exception:
            pass

    snapshot_payload = load_latest_snapshot_payload("teams")
    if isinstance(snapshot_payload, list):
        filtered = filter_deleted_teams(snapshot_payload)
        try:
            write_json_atomic(TEAMS_FILE, filtered)
        except Exception:
            pass
        return filtered

    return []

def save_teams_to_disk(teams):
    try:
        write_json_atomic(TEAMS_FILE, teams)
        write_json_atomic(DATA_DIR / "teams.backup.json", teams)
        create_snapshot("teams", teams)
        return True
    except Exception as err:
        show_save_failure("roster", TEAMS_FILE, err)
        return False


def load_images_from_disk():
    try:
        found, data = load_json_data(IMAGES_FILE)
        if found and isinstance(data, dict):
            return {
                "teams": data.get("teams", {}),
                "players": data.get("players", {})
            }
    except PersistentStorageError:
        raise
    except (OSError, json.JSONDecodeError):
        return {"teams": {}, "players": {}}
    return {"teams": {}, "players": {}}


MAX_IMAGE_UPLOAD_BYTES = 15 * 1024 * 1024
MAX_IMAGE_PIXELS = 40_000_000


def uploaded_image_to_data_uri(uploaded_file):
    if uploaded_file is None:
        return None

    raw_image = uploaded_file.getvalue()
    if not raw_image:
        raise ValueError("The uploaded image is empty.")
    if len(raw_image) > MAX_IMAGE_UPLOAD_BYTES:
        raise ValueError("Images must be 15 MB or smaller.")

    try:
        with Image.open(BytesIO(raw_image)) as source_image:
            if source_image.width * source_image.height > MAX_IMAGE_PIXELS:
                raise ValueError("Images cannot exceed 40 megapixels.")
            image = ImageOps.exif_transpose(source_image)
            image.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
            has_alpha = "A" in image.getbands() or "transparency" in image.info
            image = image.convert("RGBA" if has_alpha else "RGB")
            output = BytesIO()
            image.save(output, format="WEBP", quality=82, method=6)
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError) as err:
        raise ValueError(f"Could not process the uploaded image: {err}") from err

    encoded_image = base64.b64encode(output.getvalue()).decode("ascii")
    return f"data:image/webp;base64,{encoded_image}"


def save_images_to_disk(images):
    try:
        write_json_atomic(IMAGES_FILE, images)
        return True
    except Exception as err:
        show_save_failure("image", IMAGES_FILE, err)
        return False


def save_player_images_to_disk(player_images):
    existing_images = load_images_from_disk()
    payload = {
        "teams": existing_images.get("teams", {}),
        "players": player_images,
    }
    return save_images_to_disk(payload)


def load_matches_from_disk():
    try:
        found, data = load_json_data(MATCHES_FILE)
        if found and isinstance(data, list):
            return data
    except PersistentStorageError:
        raise
    except (OSError, json.JSONDecodeError):
        return []
    return []


def save_matches_to_disk(matches):
    try:
        write_json_atomic(MATCHES_FILE, matches, default_serializer=str)
        create_snapshot("matches", matches)
        return True
    except Exception as err:
        show_save_failure("match", MATCHES_FILE, err)
        return False


def load_maps_from_disk():
    try:
        found, data = load_json_data(MAPS_FILE)
        if found and isinstance(data, list):
            return data
    except PersistentStorageError:
        raise
    except (OSError, json.JSONDecodeError):
        return []
    return []


def save_maps_to_disk(maps):
    try:
        write_json_atomic(MAPS_FILE, maps)
        return True
    except Exception:
        return False


def load_security_from_disk():
    try:
        found, data = load_json_data(SECURITY_FILE)
        if found and isinstance(data, list):
            return data
    except PersistentStorageError:
        raise
    except (OSError, json.JSONDecodeError):
        return []
    return []


def save_security_to_disk(entries):
    try:
        write_json_atomic(SECURITY_FILE, entries)
        return True
    except Exception:
        return False


def load_json_list(file_path):
    try:
        found, data = load_json_data(file_path)
        if not found:
            return []
        if isinstance(data, list):
            return data
        st.error(f"Could not load data from {file_path}: expected a JSON list.")
    except PersistentStorageError:
        raise
    except (OSError, json.JSONDecodeError) as err:
        st.error(f"Could not load data from {file_path}: {err}")
    return []


def load_json_dict(file_path):
    try:
        found, data = load_json_data(file_path)
        if not found:
            return {}
        if isinstance(data, dict):
            return data
        st.error(f"Could not load data from {file_path}: expected a JSON object.")
    except PersistentStorageError:
        raise
    except (OSError, json.JSONDecodeError) as err:
        st.error(f"Could not load data from {file_path}: {err}")
    return {}


def save_management_data(file_path, payload, data_kind):
    try:
        write_json_atomic(file_path, payload)
        return True
    except OSError as err:
        st.error(f"Could not save {data_kind} to {file_path}: {err}")
        return False


def ensure_social_media_season(social_data, season_number):
    season_number = int(season_number)
    if int(social_data.get("season_number", 0) or 0) == season_number:
        return False

    social_data["season_number"] = season_number
    for profile in social_data.setdefault("players", {}).values():
        profile["season_number"] = season_number
        profile["season_growth"] = {service: 0 for service in SOCIAL_MEDIA_SERVICES}
    return True


def ensure_social_media_profile(social_data, username, pilot, season_number):
    profiles = social_data.setdefault("players", {})
    profile_key = str(username).strip().casefold()
    profile = profiles.setdefault(profile_key, {
        "username": str(username),
        "pilot": str(pilot or username),
        "season_number": int(season_number),
        "following": {service: 0 for service in SOCIAL_MEDIA_SERVICES},
        "season_growth": {service: 0 for service in SOCIAL_MEDIA_SERVICES},
        "activity": []
    })
    profile["username"] = str(username)
    profile["pilot"] = str(pilot or username)
    profile.setdefault("following", {})
    profile.setdefault("season_growth", {})
    profile.setdefault("activity", [])
    for service in SOCIAL_MEDIA_SERVICES:
        profile["following"][service] = int(profile["following"].get(service, 0) or 0)
        profile["season_growth"][service] = int(profile["season_growth"].get(service, 0) or 0)
    if int(profile.get("season_number", 0) or 0) != int(season_number):
        profile["season_number"] = int(season_number)
        profile["season_growth"] = {service: 0 for service in SOCIAL_MEDIA_SERVICES}
    return profile


def record_social_media_content(
    social_data,
    username,
    pilot,
    season_number,
    content,
    multiplier=1,
    team_post_id="",
    team_name=""
):
    multiplier = int(multiplier)
    if multiplier not in SOCIAL_MEDIA_MULTIPLIERS:
        raise ValueError("Content multiplier must be 1x, 2x, 5x, or 10x.")
    profile = ensure_social_media_profile(social_data, username, pilot, season_number)
    rolls = {service: random.randint(1, 100) for service in SOCIAL_MEDIA_SERVICES}
    growth = {service: roll * 1000 * multiplier for service, roll in rolls.items()}
    for service, followers in growth.items():
        profile["following"][service] += followers
        profile["season_growth"][service] += followers
    event = {
        "id": f"content_{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
        "type": "content",
        "content": str(content).strip(),
        "date": datetime.now().isoformat(),
        "season_number": int(season_number),
        "multiplier": multiplier,
        "rolls": rolls,
        "growth": growth
    }
    if team_post_id:
        event["team_post_id"] = team_post_id
        event["team_name"] = team_name
    profile["activity"].append(event)
    return {"rolls": rolls, "growth": growth, "multiplier": multiplier}


def record_social_media_team_content(
    social_data,
    team_name,
    team_members,
    season_number,
    content,
    multiplier
):
    team_post_id = f"team_content_{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
    results = {}
    for username, account, roster_name in team_members:
        results[username] = record_social_media_content(
            social_data,
            username,
            account.get("pilot", roster_name),
            season_number,
            content,
            multiplier,
            team_post_id=team_post_id,
            team_name=team_name
        )
    return {"id": team_post_id, "members": results}


def adjust_social_media_followers(social_data, username, pilot, season_number, adjustments):
    profile = ensure_social_media_profile(social_data, username, pilot, season_number)
    normalized_adjustments = {
        service: int(adjustments.get(service, 0) or 0)
        for service in SOCIAL_MEDIA_SERVICES
    }
    if any(
        profile["following"][service] + delta < 0
        for service, delta in normalized_adjustments.items()
    ):
        return None

    for service, delta in normalized_adjustments.items():
        profile["following"][service] += delta
        profile["season_growth"][service] += delta
    if any(normalized_adjustments.values()):
        profile["activity"].append({
            "id": f"manual_adjustment_{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            "type": "manual_adjustment",
            "content": "Manual follower adjustment",
            "date": datetime.now().isoformat(),
            "season_number": int(season_number),
            "growth": normalized_adjustments
        })
    return normalized_adjustments


def update_social_media_content(social_data, username, activity_index, season_number, content, multiplier):
    multiplier = int(multiplier)
    if multiplier not in SOCIAL_MEDIA_MULTIPLIERS:
        raise ValueError("Content multiplier must be 1x, 2x, 5x, or 10x.")
    profile_key = str(username).strip().casefold()
    profile = social_data.get("players", {}).get(profile_key)
    if not profile:
        return None
    activity = profile.get("activity", [])
    if not 0 <= int(activity_index) < len(activity):
        return None
    event = activity[int(activity_index)]
    if event.get("type") != "content":
        return None

    team_post_id = event.get("team_post_id")
    targets = []
    for candidate_profile in social_data.get("players", {}).values():
        for candidate in candidate_profile.get("activity", []):
            if candidate.get("type") != "content":
                continue
            if candidate is event or (team_post_id and candidate.get("team_post_id") == team_post_id):
                targets.append((candidate_profile, candidate))

    for candidate_profile, candidate in targets:
        rolls = candidate.get("rolls", {})
        old_growth = candidate.get("growth", {})
        new_growth = {
            service: int(rolls.get(service, 0) or 0) * 1000 * multiplier
            for service in SOCIAL_MEDIA_SERVICES
        }
        for service in SOCIAL_MEDIA_SERVICES:
            change = new_growth[service] - int(old_growth.get(service, 0) or 0)
            candidate_profile["following"][service] = max(
                0,
                int(candidate_profile["following"].get(service, 0) or 0) + change
            )
            if int(candidate.get("season_number", 0) or 0) == int(season_number):
                candidate_profile["season_growth"][service] = (
                    int(candidate_profile["season_growth"].get(service, 0) or 0) + change
                )
        candidate["content"] = str(content).strip()
        candidate["multiplier"] = multiplier
        candidate["growth"] = new_growth
    return {
        "content": event["content"],
        "growth": event["growth"],
        "multiplier": multiplier,
        "members_updated": len(targets)
    }


def remove_social_media_content(social_data, username, activity_index, season_number):
    profile_key = str(username).strip().casefold()
    profile = social_data.get("players", {}).get(profile_key)
    if not profile:
        return None
    activity = profile.get("activity", [])
    if not 0 <= int(activity_index) < len(activity):
        return None
    event = activity[int(activity_index)]
    if event.get("type") != "content":
        return None

    team_post_id = event.get("team_post_id")
    targets = []
    for candidate_profile in social_data.get("players", {}).values():
        for candidate_index, candidate in enumerate(candidate_profile.get("activity", [])):
            if candidate.get("type") != "content":
                continue
            if candidate is event or (team_post_id and candidate.get("team_post_id") == team_post_id):
                targets.append((candidate_profile, candidate_index, candidate))

    removed = {service: 0 for service in SOCIAL_MEDIA_SERVICES}
    for candidate_profile, candidate_index, candidate in targets:
        growth = candidate.get("growth", {})
        for service in SOCIAL_MEDIA_SERVICES:
            followers = max(0, int(growth.get(service, 0) or 0))
            candidate_profile["following"][service] = max(
                0,
                int(candidate_profile["following"].get(service, 0) or 0) - followers
            )
            if int(candidate.get("season_number", 0) or 0) == int(season_number):
                candidate_profile["season_growth"][service] = (
                    int(candidate_profile["season_growth"].get(service, 0) or 0) - followers
                )
            removed[service] += followers
    for candidate_profile, candidate_index, _ in sorted(
        targets,
        key=lambda target: target[1],
        reverse=True
    ):
        candidate_profile["activity"].pop(candidate_index)
    return {
        "content": event.get("content", ""),
        "growth": removed,
        "members_removed": len(targets)
    }


def award_social_media_match_win(social_data, team, season_number, match_id, pilot_accounts):
    awards = {}
    roster = {str(name).strip().casefold() for name in team.get("players", [])}
    if not roster:
        return awards

    for username, account in pilot_accounts.items():
        roster_name = str(account.get("roster_name") or account.get("pilot") or "").strip()
        if roster_name.casefold() not in roster:
            continue
        profile = ensure_social_media_profile(
            social_data,
            username,
            account.get("pilot", roster_name),
            season_number
        )
        player_awards = {}
        for service in SOCIAL_MEDIA_SERVICES:
            check_roll = random.randint(1, 4)
            follower_roll = None
            added = 0
            if check_roll > 1:
                follower_roll = random.randint(1, {2: 20, 3: 60, 4: 100}[check_roll])
                added = follower_roll * 1000
                profile["following"][service] += added
                profile["season_growth"][service] += added
            player_awards[service] = {
                "check_roll": check_roll,
                "follower_roll": follower_roll,
                "added": added
            }
        profile["activity"].append({
            "type": "match_win",
            "content": f"Match win · {team.get('name', 'Unknown team')}",
            "date": datetime.now().isoformat(),
            "season_number": int(season_number),
            "match_id": str(match_id),
            "services": player_awards
        })
        awards[username] = {
            "pilot": account.get("pilot", roster_name),
            "services": player_awards
        }
    return awards


def save_social_media_data(social_data):
    return save_management_data(SOCIAL_MEDIA_FILE, social_data, "social media following")


def load_brands_from_disk():
    found, data = load_json_data(BRANDS_FILE)
    if not found:
        return copy.deepcopy(DEFAULT_BRANDS)
    if isinstance(data, list):
        return data
    st.error(f"Could not load data from {BRANDS_FILE}: expected a JSON list.")
    return []


def save_brands_to_disk(brands):
    return save_management_data(BRANDS_FILE, brands, "brand catalog")


def account_pilot_options(accounts):
    return [
        (username, account)
        for username, account in accounts.items()
        if account.get("role") == "pilot"
    ]


def match_team_social_accounts(team, pilot_accounts):
    accounts_by_name = {}
    for username, account in pilot_accounts:
        for name in (account.get("roster_name"), account.get("pilot")):
            normalized_name = str(name or "").strip().casefold()
            if normalized_name:
                accounts_by_name.setdefault(normalized_name, (username, account))

    members = []
    missing = []
    used_usernames = set()
    for roster_name in team.get("players", []):
        match = accounts_by_name.get(str(roster_name).strip().casefold())
        if not match or match[0].casefold() in used_usernames:
            missing.append(roster_name)
            continue
        username, account = match
        used_usernames.add(username.casefold())
        members.append((username, account, roster_name))
    return members, missing


def new_season_leg(leg_number):
    return {
        "number": leg_number,
        "suvara_matches": [{
            "id": f"leg{leg_number}_match{match_number}",
            "number": match_number,
            "sprint": (match_number - 1) // MATCHES_PER_SPRINT + 1,
            "opponent": "",
            "arena_id": "",
            "outcome": "",
            "resolved": False,
            "waived": False
        } for match_number in range(1, MATCHES_PER_LEG + 1)],
        "league_rounds": [],
        "league_rounds_by_tier": {},
        "league_excluded_teams": [],
        "suvara_excluded_from_leg_pairings": False,
        "league_pairing_generated": False,
        "league_matches_finalized": False
    }


def new_season_state(teams, season_number=1):
    return {
        "season_number": season_number,
        "remaining": {
            str(team["id"]): {
                "matches": MATCHES_PER_SEASON,
                "sprints": SEASON_LEGS * SPRINTS_PER_LEG,
                "legs": SEASON_LEGS
            }
            for team in teams
        },
        "legs": [new_season_leg(number) for number in range(1, SEASON_LEGS + 1)]
    }


def ensure_season_state(teams):
    state = st.session_state.get("season_state")
    if not isinstance(state, dict) or not isinstance(state.get("legs"), list):
        state = new_season_state(teams)

    state.setdefault("remaining", {})
    for team in teams:
        state["remaining"].setdefault(str(team["id"]), {
            "matches": MATCHES_PER_SEASON,
            "sprints": SEASON_LEGS * SPRINTS_PER_LEG,
            "legs": SEASON_LEGS
        })

    existing_legs = {int(leg.get("number", 0)): leg for leg in state["legs"] if isinstance(leg, dict)}
    for number in range(1, SEASON_LEGS + 1):
        leg = existing_legs.get(number)
        if leg is None:
            leg = new_season_leg(number)
            state["legs"].append(leg)
        leg.setdefault("suvara_matches", new_season_leg(number)["suvara_matches"])
        leg.setdefault("league_rounds", [])
        leg.setdefault("league_rounds_by_tier", {})
        if not isinstance(leg["league_rounds_by_tier"], dict):
            leg["league_rounds_by_tier"] = {}
        leg.setdefault("league_excluded_teams", [])
        leg.setdefault("suvara_excluded_from_leg_pairings", False)
        leg.setdefault("league_pairing_generated", bool(leg["league_rounds"]))
        leg.setdefault("league_matches_finalized", False)
        for round_data in leg["league_rounds"]:
            round_data.setdefault("finalized", bool(leg["league_matches_finalized"]))
        for rounds in leg["league_rounds_by_tier"].values():
            for round_data in rounds:
                round_data.setdefault("finalized", False)
    state["legs"].sort(key=lambda leg: int(leg["number"]))
    st.session_state.season_state = state
    return state


def save_season_state(state=None):
    return save_management_data(
        SEASON_STATE_FILE,
        state if state is not None else st.session_state.season_state,
        "season schedule"
    )


def generate_league_rounds(opponents, suvara_opponents, leg_number, pairing_group=""):
    used_pairs = set()
    rounds = []
    round_prefix = f"leg{leg_number}"
    if pairing_group:
        group_slug = re.sub(r"[^a-z0-9]+", "_", pairing_group.casefold()).strip("_")
        round_prefix = f"{round_prefix}_{group_slug}"
    for round_number, suvara_opponent in enumerate(suvara_opponents, start=1):
        available = [name for name in opponents if name != suvara_opponent]
        random.shuffle(available)
        round_pairs = []
        byes = []
        while len(available) >= 2:
            team_a = available.pop()
            candidates = [
                index for index, team_b in enumerate(available)
                if tuple(sorted((team_a, team_b), key=str.casefold)) not in used_pairs
            ]
            if not candidates:
                byes.append(team_a)
                continue
            team_b = available.pop(random.choice(candidates))
            pair_key = tuple(sorted((team_a, team_b), key=str.casefold))
            used_pairs.add(pair_key)
            round_pairs.append({
                "id": f"{round_prefix}_round{round_number}_pair{len(round_pairs) + 1}",
                "team_a": team_a,
                "team_b": team_b,
                "arena_id": "",
                "winner": "",
                "outcome": "",
                "resolved": False
            })
        byes.extend(available)
        rounds.append({
            "number": round_number,
            "matches": round_pairs,
            "byes": byes,
            "finalized": False
        })
    return rounds


def update_remaining_for_match(season_state, team):
    remaining = season_state["remaining"].setdefault(str(team["id"]), {
        "matches": MATCHES_PER_SEASON,
        "sprints": SEASON_LEGS * SPRINTS_PER_LEG,
        "legs": SEASON_LEGS
    })
    remaining["matches"] = max(0, int(remaining.get("matches", 0)) - 1)


def set_sponsorship_status(offer_id, status):
    offer = next(
        (item for item in st.session_state.sponsorship_offers if item.get("id") == offer_id),
        None
    )
    if not offer or offer.get("status") != "pending":
        return False
    offer["status"] = status
    offer["responded_at"] = datetime.now().isoformat()
    saved = save_management_data(
        SPONSORSHIPS_FILE,
        st.session_state.sponsorship_offers,
        "sponsorship offers"
    )
    if not saved:
        offer["status"] = "pending"
        offer.pop("responded_at", None)
    return saved


def sponsorship_expiration_label(offer):
    expires_on = str(offer.get("expires_on", "")).strip()
    if expires_on:
        try:
            expiry_date = datetime.strptime(expires_on, "%Y-%m-%d").date()
            return f"{expiry_date.strftime('%B')} {expiry_date.day}, {expiry_date.year}"
        except ValueError:
            return expires_on
    length = str(offer.get("length", "")).strip()
    return f"After {length}" if length else "Not specified"


def send_sponsorship_acceptance_notification(offer):
    if not DEFAULT_MATCH_REQUESTS_WEBHOOK:
        return False, "Set MATCH_REQUESTS_WEBHOOK in Streamlit secrets to notify Discord."
    recipient = (
        offer.get("team_name", "the team")
        if offer.get("recipient_type") == "team"
        else offer.get("pilot", offer.get("recipient", "the pilot"))
    )
    expiration = sponsorship_expiration_label(offer)
    content = (
        f"**Sponsorship accepted** — {recipient} is sponsored by "
        f"{offer.get('company', 'Unknown company')}. Expires: {expiration}."
    )
    return post_to_discord(
        DEFAULT_MATCH_REQUESTS_WEBHOOK,
        content,
        username="Sister",
        avatar_url=SISTER_AVATAR_URL
    )


def record_sponsorship_acceptance_notice(offer):
    notified, message = send_sponsorship_acceptance_notification(offer)
    st.session_state["sponsorship_acceptance_notice"] = {
        "message": (
            f"Sponsorship with {offer.get('company', 'Unknown company')} accepted "
            f"for {offer.get('pilot', offer.get('team_name', 'the recipient'))}; "
            f"expires {sponsorship_expiration_label(offer)}."
        ),
        "notification_error": "" if notified else message,
    }


def delete_sponsorship_offer(offer_id):
    offers = st.session_state.sponsorship_offers
    offer_index = next(
        (index for index, item in enumerate(offers) if item.get("id") == offer_id),
        None
    )
    if offer_index is None:
        return False

    deleted_offer = offers.pop(offer_index)
    saved = save_management_data(
        SPONSORSHIPS_FILE,
        offers,
        "sponsorship offers"
    )
    if not saved:
        offers.insert(offer_index, deleted_offer)
    return saved


def normalize_map_name(name):
    return name.strip()


def get_map_by_name(name):
    return next((m for m in st.session_state.maps if m.get("name") == name), None)


def add_map(name, description, objectives, image_url, deployment_image_url, special_reaction, environment):
    if not name or not name.strip():
        return False
    name = normalize_map_name(name)
    if any(m["name"].lower() == name.lower() for m in st.session_state.maps):
        return False
    map_entry = {
        "id": f"map_{len(st.session_state.maps) + 1}",
        "name": name,
        "description": description.strip(),
        "objectives": [obj.strip() for obj in objectives if obj and obj.strip()],
        "image_url": image_url.strip(),
        "deployment_image_url": deployment_image_url.strip(),
        "special_reaction": special_reaction.strip(),
        "environment": environment.strip(),
        "created": datetime.now().isoformat()
    }
    st.session_state.maps.append(map_entry)
    save_maps_to_disk(st.session_state.maps)
    return True


def update_map(map_id, name=None, description=None, objectives=None, image_url=None, deployment_image_url=None, special_reaction=None, environment=None):
    map_entry = next((m for m in st.session_state.maps if m.get("id") == map_id), None)
    if not map_entry:
        return False
    if name and name.strip():
        map_entry["name"] = normalize_map_name(name)
    if description is not None:
        map_entry["description"] = description.strip()
    if objectives is not None:
        map_entry["objectives"] = [obj.strip() for obj in objectives if obj and obj.strip()]
    if image_url is not None:
        map_entry["image_url"] = image_url.strip()
    if deployment_image_url is not None:
        map_entry["deployment_image_url"] = deployment_image_url.strip()
    if special_reaction is not None:
        map_entry["special_reaction"] = special_reaction.strip()
    if environment is not None:
        map_entry["environment"] = environment.strip()
    save_maps_to_disk(st.session_state.maps)
    return True


def delete_map(map_id):
    before = len(st.session_state.maps)
    st.session_state.maps = [m for m in st.session_state.maps if m.get("id") != map_id]
    if len(st.session_state.maps) < before:
        save_maps_to_disk(st.session_state.maps)
        return True
    return False


def parse_map_data(entry):
    if not isinstance(entry, dict):
        return None
    name = entry.get("name") or entry.get("title") or entry.get("map") or entry.get("map_name")
    if not name:
        return None
    description = entry.get("description") or entry.get("desc") or ""
    objectives_raw = entry.get("objectives") or entry.get("mission_objectives") or entry.get("missionObjectives") or entry.get("objectives_list") or []
    if isinstance(objectives_raw, str):
        objectives = [line.strip() for line in objectives_raw.split("\n") if line.strip()]
    elif isinstance(objectives_raw, list):
        objectives = [str(item).strip() for item in objectives_raw if item]
    else:
        objectives = []
    image_url = entry.get("image_url") or entry.get("image") or entry.get("map_image") or entry.get("imageUrl") or ""
    deployment_image_url = entry.get("deployment_image_url") or entry.get("deployment_image") or entry.get("deployment_plan") or entry.get("deploymentImage") or ""
    special_reaction = entry.get("special_reaction") or entry.get("specialReaction") or entry.get("special") or ""
    environment = entry.get("environment") or entry.get("env") or ""
    return {
        "name": normalize_map_name(name),
        "description": description.strip(),
        "objectives": objectives,
        "image_url": image_url.strip(),
        "deployment_image_url": deployment_image_url.strip(),
        "special_reaction": special_reaction.strip(),
        "environment": environment.strip()
    }


def import_maps_from_files(uploaded_files):
    imported = []
    for uploaded_file in uploaded_files:
        if not uploaded_file.name.lower().endswith(".json"):
            continue
        try:
            raw = uploaded_file.read()
            data = json.loads(raw.decode("utf-8"))
        except Exception:
            continue
        if isinstance(data, list):
            for entry in data:
                mapped = parse_map_data(entry)
                if mapped:
                    imported.append(mapped)
        elif isinstance(data, dict):
            if "maps" in data and isinstance(data["maps"], list):
                for entry in data["maps"]:
                    mapped = parse_map_data(entry)
                    if mapped:
                        imported.append(mapped)
            else:
                mapped = parse_map_data(data)
                if mapped:
                    imported.append(mapped)
    return imported


def extract_yaml_frontmatter(text):
    match = re.search(r"^---\s*\n(.*?)\n---\s*\n", text, flags=re.S | re.M)
    if not match:
        return {}
    content = match.group(1)
    result = {}
    for line in content.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            key = key.strip()
            value = value.strip()
            if value.startswith("[") and value.endswith("]"):
                try:
                    result[key] = json.loads(value)
                except Exception:
                    result[key] = [item.strip().strip('"\'') for item in value[1:-1].split(",") if item.strip()]
            else:
                result[key] = value
    return result


def parse_obsidian_markdown(text):
    teams = []
    frontmatter = extract_yaml_frontmatter(text)
    if frontmatter:
        if isinstance(frontmatter.get("teams"), list):
            for team in frontmatter["teams"]:
                if isinstance(team, dict):
                    teams.append({
                        "name": team.get("name", "Imported Team"),
                        "players": [normalize_player_name(p) for p in team.get("players", []) if p],
                        "player_mechs": {normalize_player_name(p): m for p, m in team.get("player_mechs", {}).items() if p},
                        "player_mech_names": {
                            normalize_player_name(p): str(mech_name).strip()
                            for p, mech_name in team.get("player_mech_names", {}).items()
                            if p
                        } if isinstance(team.get("player_mech_names"), dict) else {},
                        "points": int(team.get("points", 0)) if team.get("points") else 0
                    })
        elif isinstance(frontmatter.get("players"), list):
            teams.append({
                "name": frontmatter.get("name", "Imported Team"),
                "players": [normalize_player_name(p) for p in frontmatter.get("players", []) if p],
                "player_mechs": {},
                "points": int(frontmatter.get("points", 0)) if frontmatter.get("points") else 0
            })
    current = None
    first_line = None
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if first_line is None:
            first_line = stripped
        heading = re.match(r"^#{1,6}\s+(.+)", line)
        if heading:
            if current and current["players"]:
                teams.append(current)
            current = {"name": heading.group(1).strip(), "players": [], "player_mechs": {}, "player_mech_names": {}, "points": 0}
            continue
        if current is None:
            # Use bare title line as the team name when no markdown heading is provided
            if not re.match(r"^\[\[.*\]\]", stripped) and not re.match(r"^\d+\s*[:.)\-]*\s*\[\[.*\]\]", stripped, flags=re.I) and "tier" not in stripped.lower():
                current = {"name": first_line, "players": [], "player_mechs": {}, "player_mech_names": {}, "points": 0}
            else:
                continue
        bullet = re.match(r"^[-*+]\s+(.+)", line)
        if not bullet:
            bullet = re.match(r"^\d+\s*[:.)\-]*\s+(.+)", line)
        if bullet:
            item = bullet.group(1).strip()
            item = re.sub(r"^\d+\s*[:.)\-]*\s*", "", item)
            bracketed = re.search(r"\[\[([^\]]+)\]\]", item)
            if bracketed:
                item = bracketed.group(1).strip()
            mech = None
            if item.endswith(")") and "(" in item:
                name, mech_part = item.rsplit("(", 1)
                mech = mech_part[:-1].strip()
                name = name.strip()
            elif " - " in item:
                name, mech = item.split(" - ", 1)
                name = name.strip()
                mech = mech.strip()
            elif ":" in item:
                name, mech = item.split(":", 1)
                name = name.strip()
                mech = mech.strip()
            else:
                name = item
            if name:
                parsed_name = normalize_player_name(name)
                current["players"].append(parsed_name)
                if mech:
                    current["player_mechs"][parsed_name] = canonicalize_mech_name(mech) or mech
    if current and current["players"]:
        teams.append(current)
    return teams


def parse_team_json_data(data):
    teams = []
    if isinstance(data, dict):
        if "teams" in data and isinstance(data["teams"], list):
            for item in data["teams"]:
                if isinstance(item, dict):
                    teams.append({
                        "name": item.get("name", "Imported Team"),
                        "players": [normalize_player_name(p) for p in item.get("players", []) if p],
                        "player_mechs": {normalize_player_name(p): canonicalize_mech_name(m) or m for p, m in item.get("player_mechs", {}).items() if p} if isinstance(item.get("player_mechs"), dict) else {},
                        "player_mech_names": {
                            normalize_player_name(p): str(mech_name).strip()
                            for p, mech_name in item.get("player_mech_names", {}).items()
                            if p
                        } if isinstance(item.get("player_mech_names"), dict) else {},
                        "points": int(item.get("points", 0)) if item.get("points") else 0
                    })
        elif "players" in data and isinstance(data["players"], list):
            teams.append({
                "name": data.get("name", "Imported Team"),
                "players": [normalize_player_name(p) for p in data["players"] if p],
                "player_mechs": {normalize_player_name(p): canonicalize_mech_name(m) or m for p, m in data.get("player_mechs", {}).items() if p} if isinstance(data.get("player_mechs"), dict) else {},
                "player_mech_names": {
                    normalize_player_name(p): str(mech_name).strip()
                    for p, mech_name in data.get("player_mech_names", {}).items()
                    if p
                } if isinstance(data.get("player_mech_names"), dict) else {},
                "points": int(data.get("points", 0)) if data.get("points") else 0
            })
        elif any(k in data for k in ("name", "pilot", "callsign", "character")):
            name = normalize_player_name(data.get("name") or data.get("pilot") or data.get("callsign") or data.get("character") or "Imported Pilot")
            mech = data.get("mech") or data.get("frame") or data.get("chassis")
            team_name = data.get("team") or data.get("company") or "Imported Team"
            teams.append({
                "name": team_name,
                "players": [name],
                "player_mechs": {name: canonicalize_mech_name(mech) or mech} if mech else {},
                "player_mech_names": {name: str(data.get("mech_name", "")).strip()} if data.get("mech_name") else {},
                "points": int(data.get("points", 0)) if data.get("points") else 0
            })
    elif isinstance(data, list):
        if all(isinstance(item, dict) and item.get("team") for item in data):
            grouped = {}
            for item in data:
                name = normalize_player_name(item.get("name") or item.get("pilot") or item.get("callsign") or item.get("character") or "Imported Pilot")
                team_name = item.get("team")
                mech = item.get("mech") or item.get("frame") or item.get("chassis")
                if team_name not in grouped:
                    grouped[team_name] = {"name": team_name, "players": [], "player_mechs": {}, "player_mech_names": {}, "points": 0}
                grouped[team_name]["players"].append(name)
                if mech:
                    grouped[team_name]["player_mechs"][name] = canonicalize_mech_name(mech) or mech
                if item.get("mech_name"):
                    grouped[team_name]["player_mech_names"][name] = str(item["mech_name"]).strip()
            teams.extend(grouped.values())
        else:
            players = []
            player_mechs = {}
            player_mech_names = {}
            for item in data:
                if isinstance(item, dict):
                    name = normalize_player_name(item.get("name") or item.get("pilot") or item.get("callsign") or item.get("character") or "Imported Pilot")
                    mech = item.get("mech") or item.get("frame") or item.get("chassis")
                    players.append(name)
                    if mech:
                        player_mechs[name] = canonicalize_mech_name(mech) or mech
                    if item.get("mech_name"):
                        player_mech_names[name] = str(item["mech_name"]).strip()
            if players:
                teams.append({
                    "name": "Imported Team",
                    "players": players,
                    "player_mechs": player_mechs,
                    "player_mech_names": player_mech_names,
                    "points": 0
                })
    return teams


def import_teams_from_files(uploaded_files):
    imported = []
    for uploaded_file in uploaded_files:
        content_type = uploaded_file.type
        raw = uploaded_file.read()
        try:
            text = raw.decode("utf-8")
        except Exception:
            continue
        if uploaded_file.name.lower().endswith(".json"):
            try:
                data = json.loads(text)
                imported.extend(parse_team_json_data(data))
            except Exception:
                continue
        else:
            imported.extend(parse_obsidian_markdown(text))
    return imported


def normalize_import_team_name(name, existing_names):
    base = name.strip() or "Imported Team"
    if base not in existing_names:
        return base
    counter = 2
    while f"{base} {counter}" in existing_names:
        counter += 1
    return f"{base} {counter}"


def pad_or_split_team(team):
    players = [p for p in team["players"] if p]
    player_mechs = team.get("player_mechs", {}) or {}
    player_mech_names = team.get("player_mech_names", {})
    if not isinstance(player_mech_names, dict):
        player_mech_names = {}
    if len(players) == 0:
        return []
    if len(players) <= 6:
        while len(players) < 6:
            placeholder = f"Vacant {len(players) + 1}"
            players.append(placeholder)
            player_mechs[placeholder] = MECHS[0]
        return [{
            "name": team["name"],
            "players": players,
            "player_mechs": player_mechs,
            "player_mech_names": player_mech_names,
            "points": team.get("points", 0) or 0
        }]
    split_teams = []
    chunk = 1
    for i in range(0, len(players), 6):
        chunk_players = players[i:i+6]
        while len(chunk_players) < 6:
            placeholder = f"Vacant {len(chunk_players) + 1}"
            chunk_players.append(placeholder)
            player_mechs[placeholder] = MECHS[0]
        chunk_mech_names = {
            player: player_mech_names[player]
            for player in chunk_players
            if player in player_mech_names
        }
        split_teams.append({
            "name": f"{team['name']} {chunk}",
            "players": chunk_players,
            "player_mechs": player_mechs,
            "player_mech_names": chunk_mech_names,
            "points": int(team.get("points", 0) or 0)
        })
        chunk += 1
    return split_teams


def generate_team_id(teams):
    max_id = 0
    for t in teams:
        tid = t.get("id", "")
        if isinstance(tid, str) and tid.startswith("team_"):
            try:
                n = int(tid.split("_")[-1])
                if n > max_id:
                    max_id = n
            except Exception:
                pass
    return f"team_{max_id + 1}"

RANK_ORDER = sorted(RANKS.keys(), key=lambda rank: RANKS[rank]["min_rating"])
DISPLAY_RANK_ORDER = list(reversed(RANK_ORDER))


def get_rank(rating):
    """Get rank tier based on rating."""
    for rank in reversed(list(RANKS.keys())):
        if rating >= RANKS[rank]["min_rating"]:
            return rank
    return "Bronze"


def get_promotion_pairings(teams, pair_count=3):
    pairings = []
    for i in range(len(RANK_ORDER) - 1):
        lower_rank = RANK_ORDER[i]
        higher_rank = RANK_ORDER[i + 1]
        lower_teams = [t for t in teams if t["tier"] == lower_rank]
        higher_teams = [t for t in teams if t["tier"] == higher_rank]
        lower_teams = sorted(lower_teams, key=lambda t: t.get("points", 0), reverse=True)
        higher_teams = sorted(higher_teams, key=lambda t: t.get("points", 0))
        count = min(pair_count, len(lower_teams), len(higher_teams))
        for j in range(count):
            pairings.append({
                "pair_id": f"{lower_rank}_{higher_rank}_{j}",
                "lower_rank": lower_rank,
                "higher_rank": higher_rank,
                "lower_team": lower_teams[j]["name"],
                "higher_team": higher_teams[j]["name"],
            })
    return pairings


def apply_end_of_season_results(pairings, winners):
    summary = []
    previous_tiers = {}
    if st.session_state.season_state.get("pending_promotion_results"):
        st.error("Send the pending promotion results before applying another promotion round.")
        return summary

    for pair in pairings:
        winner = winners.get(pair["pair_id"])
        if winner not in (pair["lower_team"], pair["higher_team"]):
            continue
        lower_team = get_team_by_name(pair["lower_team"])
        higher_team = get_team_by_name(pair["higher_team"])
        if not lower_team or not higher_team:
            continue
        previous_tiers.setdefault(lower_team["name"], lower_team.get("tier", ""))
        previous_tiers.setdefault(higher_team["name"], higher_team.get("tier", ""))
        if winner == pair["lower_team"]:
            lower_team["tier"] = pair["higher_rank"]
            higher_team["tier"] = pair["lower_rank"]
            summary.append(f"{lower_team['name']} promoted to {pair['higher_rank']} and {higher_team['name']} relegated to {pair['lower_rank']}")
        else:
            lower_team["tier"] = pair["lower_rank"]
            higher_team["tier"] = pair["higher_rank"]
            summary.append(f"{higher_team['name']} remains in {pair['higher_rank']} and {lower_team['name']} remains in {pair['lower_rank']}")
    if summary:
        pending_results = {
            "summary": summary,
            "previous_tiers": previous_tiers,
            "message": format_season_final_results_message(summary),
            "discord_result_sent": False
        }
        season_state = copy.deepcopy(st.session_state.season_state)
        season_state["pending_promotion_results"] = pending_results
        if not save_teams_to_disk(st.session_state.teams):
            for team in st.session_state.teams:
                if team["name"] in previous_tiers:
                    team["tier"] = previous_tiers[team["name"]]
            return []
        if not save_season_state(season_state):
            for team in st.session_state.teams:
                if team["name"] in previous_tiers:
                    team["tier"] = previous_tiers[team["name"]]
            save_teams_to_disk(st.session_state.teams)
            return []
        st.session_state.season_state = season_state
    st.session_state.promotion_pairings = []
    return summary


def publish_pending_promotion_results(webhook_url):
    season_state = copy.deepcopy(st.session_state.season_state)
    pending_results = season_state.get("pending_promotion_results")
    if not isinstance(pending_results, dict):
        return False, "There are no pending promotion results."

    if not pending_results.get("discord_result_sent"):
        if not webhook_url:
            return False, "Configure MATCH_RESULTS_WEBHOOK in Streamlit secrets to send the promotion results."
        posted, message = post_to_discord(
            webhook_url,
            pending_results["message"],
            username="Miyo",
            avatar_url=st.session_state.get("match_results_avatar")
        )
        if not posted:
            return False, message
        pending_results["discord_result_sent"] = True
        if not save_season_state(season_state):
            st.session_state.season_state = season_state
            return False, "Promotion results were sent, but their delivery status could not be saved."
        st.session_state.season_state = season_state

    season_state.pop("pending_promotion_results", None)
    if not save_season_state(season_state):
        st.session_state.season_state = season_state
        return False, "Promotion results were sent, but the pending state could not be cleared."
    st.session_state.season_state = season_state
    return True, "Promotion results posted and released to the leaderboard."


def reset_season():
    existing_seasons = []
    for team in st.session_state.teams:
        existing_seasons.extend(
            int(entry["season"])
            for entry in team.get("season_history", [])
            if str(entry.get("season", "")).isdigit()
        )
    season_number = max(existing_seasons, default=0) + 1
    for team in st.session_state.teams:
        history = team.setdefault("season_history", [])
        history.append({
            "season": season_number,
            "league": team.get("tier", ""),
            "points": int(team.get("points", 0)),
            "wins": int(team.get("wins", 0)),
            "losses": int(team.get("losses", 0)),
            "draws": int(team.get("draws", 0))
        })
        team["points"] = 0
        team["wins"] = 0
        team["losses"] = 0
        team["draws"] = 0
        team["points_change"] = 0
    save_teams_to_disk(st.session_state.teams)
    st.session_state.matches = []
    save_matches_to_disk(st.session_state.matches)
    st.session_state.season_state = new_season_state(st.session_state.teams, season_number)
    save_season_state()
    social_data = copy.deepcopy(st.session_state.social_media)
    if ensure_social_media_season(social_data, season_number):
        if save_social_media_data(social_data):
            st.session_state.social_media = social_data
    return True


def generate_sample_players(count=10):
    """Generate sample player data."""
    players = []
    for i in range(count):
        rating = random.randint(500, 3500)
        rank = get_rank(rating)
        players.append({
            "Username": f"Pilot_{random.choice(['Alpha', 'Beta', 'Gamma', 'Delta', 'Sigma'])}_{i+1}",
            "Rank": rank,
            "Rating": rating,
            "Wins": random.randint(10, 200),
            "Losses": random.randint(5, 100),
            "Winrate": f"{random.randint(45, 75)}%",
            "Main Mech": random.choice(MECHS),
            "Last Played": f"{random.randint(1, 7)} days ago"
        })
    return sorted(players, key=lambda x: x["Rating"], reverse=True)

def generate_match_history(count=10):
    """Generate sample match history."""
    matches = []
    for i in range(count):
        result = random.choice(["Win", "Loss"])
        rating_change = random.randint(15, 35) if result == "Win" else -random.randint(10, 25)
        matches.append({
            "Date": datetime.now() - timedelta(days=random.randint(0, 30)),
            "Result": result,
            "Opponent": f"Pilot_{random.choice(['Omega', 'Zeta', 'Eta', 'Theta'])}_{random.randint(1, 100)}",
            "Arena": random.choice(MAPS),
            "Mech Used": random.choice(MECHS),
            "Rating Change": f"{rating_change:+d}",
            "Duration": f"{random.randint(5, 15)} min"
        })
    return sorted(matches, key=lambda x: x["Date"], reverse=True)

def normalize_player_name(name):
    return name.strip()


def generate_player_profile(username, team=None, points=0, mech=None, call_sign=None):
    username = normalize_player_name(username)
    if not username:
        return None

    seed = sum(ord(ch) for ch in username)
    rng = random.Random(seed)
    base_rating = max(400, min(3800, int(points * 1.5 + rng.randint(-150, 250))))
    rating = max(400, min(3800, base_rating + rng.randint(-100, 100)))
    rank = get_rank(rating)
    wins = max(5, int((rating + rng.randint(0, 200)) / 18))
    losses = max(1, int((4200 - rating + rng.randint(0, 150)) / 30))
    winrate_val = min(98, max(40, int(50 + (rating - 1500) / 40 + rng.randint(-5, 5))))
    selected_mech = canonicalize_mech_name(mech) or rng.choice(MECHS)

    return {
        "Username": username,
        "Call Sign": call_sign or "",
        "Rank": rank,
        "Rating": rating,
        "Wins": wins,
        "Losses": losses,
        "Winrate": f"{winrate_val}%",
        "Main Mech": selected_mech,
        "Last Played": f"{rng.randint(1, 7)} days ago",
        "Team": team or "Free Agent"
    }


def generate_player_match_history(username, count=8):
    seed = sum(ord(ch) for ch in username) + 1
    rng = random.Random(seed)
    matches = []

    for _ in range(count):
        result = rng.choice(["Win", "Loss"])
        rating_change = rng.randint(15, 35) if result == "Win" else -rng.randint(10, 25)
        matches.append({
            "Date": datetime.now() - timedelta(days=rng.randint(0, 30)),
            "Result": result,
            "Opponent": f"Pilot_{rng.choice(['Omega', 'Zeta', 'Eta', 'Theta'])}_{rng.randint(1, 100)}",
            "Arena": rng.choice(MAPS),
            "Mech Used": rng.choice(MECHS),
            "Rating Change": f"{rating_change:+d}",
            "Duration": f"{rng.randint(5, 15)} min"
        })

    return sorted(matches, key=lambda x: x["Date"], reverse=True)


DEFAULT_MIYO_AVATAR = "https://imgup.uk/i/qZxsu8YO.jpg"
DEFAULT_CHAT_AVATAR = "https://imgup.uk/i/qMBLy1lJ.png"


def format_discord_match_result(match):
    return (
        f"**Miyo Match Report**\n"
        f"Result: {match['Result']}\n"
        f"Opponent: {match['Opponent']}\n"
        f"Arena: {match['Arena']}\n"
        f"Mech: {match['Mech Used']}\n"
        f"Rating Change: {match['Rating Change']}\n"
        f"Duration: {match['Duration']}\n"
        f"Date: {match['Date'].strftime('%Y-%m-%d %H:%M')}"
    )


def format_match_result_message(match):
    participants = ", ".join(match["participants"])
    detail_lines = []
    for team in match["updated_teams"]:
        point_change = match["win_points"] if team["result"] == "Win" else match["loss_points"]
        sign = "+" if point_change >= 0 else ""
        detail_lines.append(
            f"- {team['name']}: {team['result']} ({sign}{point_change} pts), now {team['points']} pts, tier {team['tier']}"
        )

    pilot_roster_lines = []
    for roster in match.get("participant_pilots", []):
        pilots = []
        for pilot in roster.get("pilots", []):
            name = pilot.get("name", "")
            callsign = pilot.get("callsign", "")
            if name:
                pilots.append(f"{name} ({callsign})" if callsign else name)
        if pilots:
            pilot_roster_lines.append(f"- {roster['team']}: {', '.join(pilots)}")
    pilot_roster = "\n".join(pilot_roster_lines) or "No pilot details recorded."

    notes = f"\nNotes: {match['notes']}" if match.get("notes") else ""
    return (
        f"**Miyo Match Result**\n"
        f"Winner: {match['winner']}\n"
        f"Arena: {match.get('map', 'Unknown')}\n"
        f"Mission: {match.get('mission', 'Unknown')}\n"
        f"Participants: {participants}\n"
        f"Pilots:\n{pilot_roster}\n"
        f"""Details:\n{ '\n'.join(detail_lines) }"""
        f"{notes}"
    )


def format_security_work_message(entry):
    tupperbox_prefix = str(entry.get("tupperbox_prefix", "")).strip()
    teams = ", ".join(entry.get("teams", [])) if entry.get("teams") else "None"
    pilots = ", ".join(entry.get("pilots", [])) if entry.get("pilots") else "None"

    team_lines = []
    for update in entry.get("team_updates", []):
        sign = "+" if int(update.get("points", 0)) >= 0 else ""
        team_lines.append(f"- Team {update['team']}: {sign}{update['points']} league pts (now {update['new_points']})")

    pilot_lines = []
    for update in entry.get("pilot_updates", []):
        sign = "+" if int(update.get("points", 0)) >= 0 else ""
        pilot_lines.append(
            f"- Pilot {update['pilot']} ({update['team']}): {sign}{update['points']} league pts (team now {update['new_points']})"
        )

    details = []
    if team_lines:
        details.append("Team Point Changes:\n" + "\n".join(team_lines))
    if pilot_lines:
        details.append("Pilot Point Changes:\n" + "\n".join(pilot_lines))
    season_adjustment = entry.get("season_adjustment")
    if season_adjustment:
        details.append(
            "Season Capacity:\n"
            f"- Removed {season_adjustment['matches_removed']} matches, "
            f"{season_adjustment['sprints_removed']} sprints, and "
            f"{season_adjustment['legs_removed']} legs; "
            f"awarded {season_adjustment['points_awarded']} league pts."
        )

    detail_text = "\n\n".join(details) if details else "No league points awarded."
    report = (
        "**SPC Security Work Report**\n"
        f"Mission: {entry.get('mission', 'Unknown')}\n"
        f"Description: {entry.get('description', '')}\n"
        f"Work: {entry.get('work', '')}\n"
        f"Teams Involved: {teams}\n"
        f"Pilots Involved: {pilots}\n\n"
        f"{detail_text}"
    )
    return f"{tupperbox_prefix}\n{report}" if tupperbox_prefix else report


def normalize_discord_webhook_url(raw_url):
    if not raw_url:
        return raw_url

    raw_url = raw_url.strip()
    parsed = urlparse(raw_url)
    if parsed.netloc.endswith("safelinks.protection.outlook.com"):
        qs = parse_qs(parsed.query)
        extracted = qs.get("url") or qs.get("u")
        if extracted:
            return normalize_discord_webhook_url(unquote(extracted[0]))

    if parsed.scheme.lower() in ("http", "https") and parsed.netloc.endswith(("discord.com", "discordapp.com")):
        return raw_url

    safe_match = re.search(r"https://(?:canary\\.|ptb\\.)?(?:discord|discordapp)\\.com/api/webhooks/[A-Za-z0-9_-]+/[A-Za-z0-9_-]+", raw_url)
    if safe_match:
        return safe_match.group(0)

    return raw_url


def post_to_discord(webhook_url, content, username="Miyo", avatar_url=None):
    if not webhook_url:
        return False, "Discord webhook URL is required."

    webhook_url = normalize_discord_webhook_url(webhook_url)
    payload = {"username": username, "content": content}
    payload["avatar_url"] = avatar_url or DEFAULT_MIYO_AVATAR
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        webhook_url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "MiyoBot/1.0"
        }
    )

    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            if 200 <= resp.getcode() < 300:
                return True, "Posted match result to Discord successfully."
            return False, f"Discord returned status {resp.getcode()}."
    except urllib.error.HTTPError as e:
        if e.code == 403:
            return False, "Discord forbidden (403). Check that the webhook URL is correct and still active."
        return False, f"Discord error {e.code}: {e.reason}"
    except urllib.error.URLError as e:
        return False, f"Discord request failed: {e.reason}"
    except Exception as e:
        return False, str(e)


DEFAULT_AVATAR_URL = "https://imgup.uk/i/5Q1amHsg.png"


def get_webhook_secret(name):
    try:
        return str(st.secrets.get(name, "")).strip()
    except FileNotFoundError:
        return ""


DEFAULT_MATCH_RESULTS_WEBHOOK = get_webhook_secret("MATCH_RESULTS_WEBHOOK")
DEFAULT_SECURITY_WORK_WEBHOOK = get_webhook_secret("SECURITY_WORK_WEBHOOK")
DEFAULT_MATCH_REQUESTS_WEBHOOK = get_webhook_secret("MATCH_REQUESTS_WEBHOOK")
SUPABASE_DB_URL = (
    os.environ.get("SUPABASE_DB_URL", "").strip()
    or get_webhook_secret("SUPABASE_DB_URL")
)

HYPE_SALT_MESSAGES = [
    "What a fight! Next season is heating up!",
    "That was brutal — the arena is still smoking!",
    "Oof, salt levels are off the charts!",
    "Miyo says: ‘That was a spicy one!’",
    "Hype incoming! Winners are climbing!",
    "Next season is going to be legendary after that!",
    "Did you feel that? That was icy competition!",
    "The energy is real — this league is wild!",
    "Somebody’s got to bounce back after that!",
    "Winners be flexing, losers be studying tapes.",
    "This clash was a masterpiece of mayhem and mechanics!",
    "The arena is still buzzing from that last showdown!",
    "Salt is flowing, but so is the glory — what a match!",
    "The fight was fierce; may the best pilots rise!",
    "GGs were exchanged; rivalries were upgraded.",
    "Somebody just made the highlight reel—and somebody's planning the rematch.",
    "Victory tastes sweet; the rematch is going to taste even sweeter.",
    "That scoreboard is going to need a moment to recover.",
    "Brains, bold plays, and a little bit of chaos—what a match!",
    "The clutch plays were real; the salt is merely a seasoning.",
    "That loss stings now; the comeback story starts here.",
    "Reset, regroup, and bring the thunder next round.",
    "No shame in a close loss—only fuel for the next fight.",
    "Today's rivals are tomorrow's rematch legends.",
    "Steel met steel, and the arena got a show.",
    "Someone bring a mop—the salt spilled all over the scoreboard.",
    "One team celebrates; the other is loading the rematch.",
    "No surrender, just a tactical pause before the comeback.",
    "That was less a match and more a fireworks display.",
    "Keep the salt shaker handy—the rivalry is just getting started.",
    "New season, fresh ladder, same unstoppable energy.",
    "Every rank is up for grabs; make every move count.",
    "The next chapter starts now—bring your best and bring your nerve.",
    "The arena is calling, and the leaderboard is listening.",
    "Fresh season, fresh rivalries, and plenty of room for an upset.",
    "May your tactics be sharp and your rematches even sharper.",
    "Climb together, compete fiercely, and give the crowd a show.",
    "The season's not over until the last mech rolls out.",
    "Promotion dreams are alive; time to prove them on the battlefield.",
    "A new season means a clean slate and a whole new set of grudges."
]

CONGRATULATION_MESSAGES = [
    "Congrats to the teams who proved they belong in the next rank!",
    "What a season — champions earned every inch of that climb.",
    "Respect to every pilot who brought the heat and held the line.",
    "Promotion and survival both taste sweet tonight — well done!",
    "You showed heart, grit, and the kind of plays that make legends.",
    "This season belonged to those who refused to back down."
]


def format_end_of_season_pairings_message(pairings):
    if not pairings:
        return "No end-of-season promotion pairings are available."

    pair_lines = [f"{p['lower_team']} ({p['lower_rank']}) vs {p['higher_team']} ({p['higher_rank']})" for p in pairings]
    hype_message = random.choice(HYPE_SALT_MESSAGES)
    return (
        "**Miyo End of Season Pairings**\n"
        "It's time for the finals, let's see who will climb towards Deva, and who falls towards Naraka. "
        "Top three teams from each rank battle it out with the bottom three of the next to see who deserves to move up and down.\n\n"
        "**Pairings:**\n"
        + "\n".join(pair_lines)
        + "\n\n"
        + hype_message
    )


def format_season_final_results_message(summary):
    if not summary:
        result_text = "The season ended with no promotion results applied."
    else:
        result_text = "\n".join([f"- {line}" for line in summary])

    congratulations = random.sample(CONGRATULATION_MESSAGES, min(3, len(CONGRATULATION_MESSAGES)))
    hype_salt_messages = random.sample(HYPE_SALT_MESSAGES, min(2, len(HYPE_SALT_MESSAGES)))
    return (
        "**Miyo Season Results**\n"
        "That's it for this season, we've had excitement, death, tears and oodles of promotion, love you all, me our fights and Sutra will see you in a month.\n\n"
        "**Season Summary:**\n"
        + result_text
        + "\n\n"
        + "\n".join(congratulations)
        + "\n\n"
        + "\n".join(hype_salt_messages)
    )


def build_hype_or_salt_messages(match):
    winner = match["winner"]
    losing_teams = [team for team in match["participants"] if team != winner]
    pilot_rosters = {
        roster["team"]: [
            f"{pilot['name']} ({pilot['callsign']})" if pilot.get("callsign") else pilot["name"]
            for pilot in roster.get("pilots", [])
            if pilot.get("name")
        ]
        for roster in match.get("participant_pilots", [])
    }

    def choose_team_or_pilot(team_name):
        pilots = pilot_rosters.get(team_name, [])
        if pilots and random.choice([True, False]):
            return random.choice(pilots)
        return team_name

    if winner == "Draw":
        team_a, team_b = match["participants"][:2]
        reference_a = choose_team_or_pilot(team_a)
        reference_b = choose_team_or_pilot(team_b)
        personalized_messages = [
            random.choice([
                f"{reference_a} and {reference_b} fought to a draw—nobody is leaving the arena quietly!",
                f"{reference_a} held the line against {reference_b}; call it even and queue the rematch!",
                f"No victor this time: {reference_a} and {reference_b} split the points."
            ]),
            random.choice([
                f"{reference_a} and {reference_b} both have something to prove next round.",
                f"The crowd wants a rematch for {reference_a} versus {reference_b}!",
                f"Neither side blinked: {reference_a} and {reference_b} leave with five points apiece."
            ])
        ]
    else:
        winner_reference = choose_team_or_pilot(winner)
        loser_reference = choose_team_or_pilot(random.choice(losing_teams))
        personalized_messages = [
            random.choice([
                f"Raise the banners for {winner_reference}—the victor brought the heat!",
                f"{winner_reference} takes the glory this round. Somebody's tactics were on point!",
                f"Give it up for {winner_reference}! The scoreboard has spoken!",
                f"Oh, of course {winner_reference} had to show off again. We get it, you won!",
                f"Someone check {winner_reference} for a horseshoe—how are they this lucky?"
            ]),
            random.choice([
                f"Feel for {loser_reference}—a rough round, but the comeback starts now.",
                f"{loser_reference}, don't let the salt win. There's always a rematch!",
                f"Sympathy for {loser_reference}; tough rounds happen to everyone.",
                f"{loser_reference}, that strategy needs a post-match debrief!",
                f"Somebody tell {loser_reference} the arena is the other way!"
            ])
        ]
    total_count = random.randint(5, 10)
    chosen = personalized_messages + random.sample(HYPE_SALT_MESSAGES, total_count - len(personalized_messages))
    random.shuffle(chosen)
    return chosen


def send_hype_or_salt_messages(webhook_url, match, avatar_url=None):
    if not webhook_url:
        return False, "No webhook configured for hype messages."

    chosen = build_hype_or_salt_messages(match)
    for msg in chosen:
        success, error = post_to_discord(
            webhook_url,
            msg,
            username="chat",
            avatar_url=DEFAULT_CHAT_AVATAR
        )
        if not success:
            return False, f"Hype/salt send failed: {error}"
    return True, f"Sent {len(chosen)} hype/salt messages as chat."


def send_season_hype_or_salt_messages(webhook_url, pairings, winners, teams):
    if not webhook_url:
        return False, "No webhook configured for season hype messages."

    team_by_name = {team.get("name"): team for team in teams}
    outcomes = []
    for pairing in pairings:
        winner = winners.get(pairing["pair_id"])
        participants = [pairing["lower_team"], pairing["higher_team"]]
        if winner not in participants:
            continue
        outcomes.append({"winner": winner, "loser": next(team for team in participants if team != winner)})

    if not outcomes:
        return False, "No completed promotion results to personalize."

    winner_messages = [
        "Raise the banners for {team}; the season finale belongs to them!",
        "{team} got the result they wanted. Go ahead, take that victory lap.",
        "Somebody check {team}; that win has gone straight to their heads.",
        "{team} closed out the season in style. The rest of the league can file complaints tomorrow.",
        "The final word this season belongs to {team}. They will definitely remind us next season.",
        "Cue the celebrations for {team}; they came through when it counted.",
    ]
    loser_messages = [
        "That ending stings, {team}; complain tonight and plot the comeback tomorrow.",
        "{team}, the rematch calendar is open. Bring that grudge into next season.",
        "Save some salt for {team}; this could still become a legendary comeback story.",
        "Rough finale for {team}. Reset, regroup, and make next season answer for it.",
        "{team} can file an official complaint with the league office first thing next season.",
        "No one likes ending the season this way, {team}; turn it into fuel for the next climb.",
    ]

    def choose_team_or_pilot(team_name):
        team = team_by_name.get(team_name, {})
        players = team.get("players", [])
        if players and random.choice([True, False]):
            pilot = random.choice(players)
            callsign = team.get("player_callsigns", {}).get(pilot, "")
            return f"{pilot} ({callsign})" if callsign else pilot
        return team_name

    featured_outcomes = random.sample(outcomes, min(2, len(outcomes)))
    personalized_messages = []
    for outcome in featured_outcomes:
        personalized_messages.append(random.choice(winner_messages).format(
            team=choose_team_or_pilot(outcome["winner"])
        ))
        personalized_messages.append(random.choice(loser_messages).format(
            team=choose_team_or_pilot(outcome["loser"])
        ))

    total_count = random.randint(max(5, len(personalized_messages)), max(8, len(personalized_messages)))
    chosen = personalized_messages + random.sample(HYPE_SALT_MESSAGES, total_count - len(personalized_messages))
    random.shuffle(chosen)

    for message in chosen:
        success, error = post_to_discord(
            webhook_url,
            message,
            username="chat",
            avatar_url=DEFAULT_CHAT_AVATAR
        )
        if not success:
            return False, f"Season hype/salt send failed: {error}"
    return True, f"Sent {len(chosen)} season hype/salt messages as chat."


def get_avatar_url(name):
    custom_url = get_custom_avatar_url(name)
    if custom_url:
        return custom_url
    safe_name = quote(name.replace(' ', '_'))
    return f"https://robohash.org/{safe_name}.png?set=set2&size=180x180"


def get_custom_avatar_url(name):
    if "player_images" in st.session_state and name in st.session_state.player_images:
        return st.session_state.player_images[name]
    return None


def get_avatar_url_for_player(name):
    return get_custom_avatar_url(name) or DEFAULT_AVATAR_URL


def get_avatar_url_for_team(team):
    if isinstance(team, dict):
        custom_url = team.get("avatar_url")
        if custom_url:
            return custom_url
        return DEFAULT_AVATAR_URL
    return DEFAULT_AVATAR_URL


def get_all_pilots():
    teams = st.session_state.teams if "teams" in st.session_state else DEFAULT_TEAMS
    pilots = []
    seen = set()
    for team in teams:
        for player in team["players"]:
            if player not in seen:
                seen.add(player)
                pilots.append({
                    "Username": player,
                    "Call Sign": get_player_call_sign(team, player),
                    "Team": team["name"],
                    "Team Points": team["points"],
                    "Team Tier": team["tier"],
                    "Main Mech": get_player_mech(team, player) or "Unknown"
                })
    return pilots


def get_team_summary(team):
    profiles = [generate_player_profile(
        name,
        team=team["name"],
        points=team["points"],
        mech=get_player_mech(team, name)
    ) for name in team["players"]]
    total_wins = sum(p["Wins"] for p in profiles if p)
    total_losses = sum(p["Losses"] for p in profiles if p)
    avg_rating = int(sum(p["Rating"] for p in profiles if p) / len(profiles)) if profiles else 0
    avg_winrate = f"{int(sum(int(p["Winrate"].replace('%', '')) for p in profiles if p) / len(profiles))}%" if profiles else "0%"
    return {
        "profiles": profiles,
        "total_wins": total_wins,
        "total_losses": total_losses,
        "avg_rating": avg_rating,
        "avg_winrate": avg_winrate,
        "roster_table": pd.DataFrame([{
            "Pilot": p["Username"],
            "Rank": p["Rank"],
            "Rating": p["Rating"],
            "Winrate": p["Winrate"],
            "Main Mech": p["Main Mech"]
        } for p in profiles])
    }


def get_team_by_name(name):
    return next((t for t in st.session_state.teams if t["name"] == name), None)


def authenticate_account(accounts, username, password):
    normalized_username = username.strip().casefold()
    for account_key, account in accounts.items():
        if str(account_key).strip().casefold() != normalized_username:
            continue
        expected_password = str(account.get("password", ""))
        if expected_password and hmac.compare_digest(expected_password, password):
            return account_session_details(account_key, account)
    return None


def account_session_details(account_key, account):
    return {
        "username": str(account_key),
        "role": account.get("role", "pilot"),
        "pilot": account.get("pilot", ""),
        "roster_name": account.get("roster_name", account.get("pilot", "")),
        "team": account.get("team", "")
    }


def create_remembered_login_token(account, accounts, secret):
    account_record = accounts.get(account["username"])
    if not secret or not account_record:
        return None
    payload = {
        "username": account["username"],
        "credential_digest": hashlib.sha256(
            str(account_record.get("password", "")).encode("utf-8")
        ).hexdigest(),
        "expires_at": int((datetime.now() + timedelta(days=30)).timestamp())
    }
    encoded_payload = base64.urlsafe_b64encode(
        json.dumps(payload, separators=(",", ":")).encode("utf-8")
    ).decode("ascii").rstrip("=")
    signature = hmac.new(
        secret.encode("utf-8"),
        encoded_payload.encode("ascii"),
        hashlib.sha256
    ).hexdigest()
    return f"{encoded_payload}.{signature}"


def account_from_remembered_login(accounts, token, secret):
    if not token or not secret:
        return None
    try:
        encoded_payload, signature = token.rsplit(".", 1)
        expected_signature = hmac.new(
            secret.encode("utf-8"),
            encoded_payload.encode("ascii"),
            hashlib.sha256
        ).hexdigest()
        if not hmac.compare_digest(expected_signature, signature):
            return None
        payload_bytes = base64.urlsafe_b64decode(
            encoded_payload + "=" * (-len(encoded_payload) % 4)
        )
        payload = json.loads(payload_bytes)
    except (ValueError, UnicodeDecodeError, TypeError):
        return None

    if not isinstance(payload, dict):
        return None
    expires_at = payload.get("expires_at")
    if not isinstance(expires_at, (int, float)) or expires_at <= datetime.now().timestamp():
        return None
    username = payload.get("username")
    if not isinstance(username, str):
        return None
    account_entry = next(
        (
            (account_key, account)
            for account_key, account in accounts.items()
            if str(account_key) == username
        ),
        None
    )
    if not account_entry:
        return None
    account_key, account = account_entry
    credential_digest = hashlib.sha256(
        str(account.get("password", "")).encode("utf-8")
    ).hexdigest()
    if not hmac.compare_digest(
        credential_digest,
        str(payload.get("credential_digest", ""))
    ):
        return None
    return account_session_details(account_key, account)


@st.dialog("Sign in", width="small")
def render_sign_in_dialog(
    accounts,
    cookie_manager,
    remembered_login_cookie,
    remembered_login_cookie_name,
    remembered_login_secret
):
    if not accounts:
        st.info("Account sign-in is not configured for this deployment.")
        return

    with st.form("sign_in_form"):
        login_username = st.text_input("User")
        login_password = st.text_input("Password", type="password")
        stay_signed_in = st.checkbox(
            "Stay signed in on this device",
            disabled=cookie_manager is None
        )
        submit_login = st.form_submit_button("Sign in", use_container_width=True)

    if cookie_manager is None:
        st.caption(
            "Persistent sign-in needs extra-streamlit-components. "
            "Run `uv sync` or install `requirements.txt` in this app's Python environment."
        )

    if submit_login:
        authenticated_account = authenticate_account(accounts, login_username, login_password)
        if authenticated_account:
            st.session_state["current_account"] = authenticated_account
            st.session_state.pop("login_error", None)
            if stay_signed_in and remembered_login_secret and cookie_manager:
                token = create_remembered_login_token(
                    authenticated_account,
                    accounts,
                    remembered_login_secret
                )
                if token:
                    cookie_manager.set(
                        "mara_rank_remembered_login",
                        token,
                        key="set_remembered_login",
                        expires_at=datetime.now() + timedelta(days=30),
                        same_site="lax"
                    )
            elif stay_signed_in:
                notice = (
                    "Staying signed in is not configured. Set auth_cookie_secret in Streamlit secrets."
                    if remembered_login_secret == ""
                    else "Persistent sign-in is unavailable because its cookie component is not installed."
                )
                st.session_state["auth_notice"] = f"You are signed in for this session. {notice}"
            elif remembered_login_cookie and cookie_manager:
                cookie_manager.delete(
                    remembered_login_cookie_name,
                    key="delete_remembered_login"
                )
            st.rerun()
        else:
            st.session_state["login_error"] = "Access denied. Check your user and password."

    if st.session_state.get("login_error"):
        st.error(st.session_state["login_error"])


def add_team(
    name,
    tier,
    players,
    player_mechs,
    points,
    player_callsigns=None,
    npc_mechs=None,
    player_mech_names=None
):
    if not name or not name.strip():
        return False
    name = name.strip()
    if any(t["name"].lower() == name.lower() for t in st.session_state.teams):
        return False

    deleted = load_deleted_teams_from_disk()
    normalized_name = name.lower()
    deleted["names"] = [n for n in deleted.get("names", []) if n != normalized_name]
    save_deleted_teams_to_disk(deleted)

    players = [p.strip() for p in players if p and p.strip()]
    team_mechs = {player: mech for player, mech in zip(players, player_mechs) if player}
    player_mech_names = player_mech_names or []
    team_mech_names = {
        player: mech_name.strip()
        for player, mech_name in zip(players, player_mech_names)
        if player
    }
    team_callsigns = {}
    if player_callsigns:
        for i, player in enumerate(players):
            if i < len(player_callsigns) and player:
                team_callsigns[player] = player_callsigns[i].strip()

    team = {
        "id": generate_team_id(st.session_state.teams),
        "name": name,
        "tier": tier,
        "points": int(points),
        "wins": 0,
        "losses": 0,
        "draws": 0,
        "points_change": 0,
        "season_history": [],
        "created": datetime.now().isoformat(),
        "players": players,
        "player_mechs": team_mechs,
        "player_mech_names": team_mech_names,
        "player_callsigns": team_callsigns,
        "npc_mechs": npc_mechs or [],
        "avatar_url": ""
    }
    st.session_state.teams.append(team)
    save_teams_to_disk(st.session_state.teams)
    return True


def update_team_points(team_id, delta):
    team = next((t for t in st.session_state.teams if t.get("id") == team_id), None)
    if not team:
        return False
    team["points"] = int(team.get("points", 0)) + int(delta)
    team["points_change"] = int(team.get("points_change", 0)) + int(delta)
    save_teams_to_disk(st.session_state.teams)
    return True


def update_team(
    team_id,
    name=None,
    tier=None,
    points=None,
    players=None,
    player_mechs=None,
    player_callsigns=None,
    npc_mechs=None,
    player_mech_names=None,
    home_arena_id=None
):
    team = next((t for t in st.session_state.teams if t.get("id") == team_id), None)
    if not team:
        return False
    if name is not None:
        team["name"] = name.strip()
    if tier is not None:
        team["tier"] = tier
    if points is not None:
        new_points = int(points)
        team["points_change"] = int(team.get("points_change", 0)) + (new_points - int(team.get("points", 0)))
        team["points"] = new_points
    if players is not None:
        current_mechs = team.get("player_mechs", {})
        current_mech_names = team.get("player_mech_names", {})
        if not isinstance(current_mech_names, dict):
            current_mech_names = {}
        current_callsigns = team.get("player_callsigns", {})
        team["players"] = players
        if player_mechs is None:
            team["player_mechs"] = {p: canonicalize_mech_name(current_mechs.get(p, MECHS[0])) or MECHS[0] for p in players}
        else:
            team["player_mechs"] = {
                p: canonicalize_mech_name(player_mechs.get(p, current_mechs.get(p, MECHS[0]))) or MECHS[0]
                for p in players
            }
        team["player_mech_names"] = {
            p: str(
                player_mech_names.get(p, current_mech_names.get(p, ""))
                if player_mech_names is not None else current_mech_names.get(p, "")
            ).strip()
            for p in players
        }
        if player_callsigns is None:
            team["player_callsigns"] = {p: current_callsigns.get(p, "") for p in players}
        else:
            team["player_callsigns"] = {p: player_callsigns.get(p, current_callsigns.get(p, "")) for p in players}
    else:
        if player_mechs is not None:
            current_mechs = team.get("player_mechs", {})
            team["player_mechs"] = {
                p: canonicalize_mech_name(player_mechs.get(p, current_mechs.get(p, MECHS[0]))) or MECHS[0]
                for p in team.get("players", [])
            }
        if player_callsigns is not None:
            current_callsigns = team.get("player_callsigns", {})
            team["player_callsigns"] = {p: player_callsigns.get(p, current_callsigns.get(p, "")) for p in team.get("players", [])}
        if player_mech_names is not None:
            current_mech_names = team.get("player_mech_names", {})
            if not isinstance(current_mech_names, dict):
                current_mech_names = {}
            team["player_mech_names"] = {
                p: str(player_mech_names.get(p, current_mech_names.get(p, ""))).strip()
                for p in team.get("players", [])
            }
    # update npc mechs if provided
    if npc_mechs is not None:
        team["npc_mechs"] = npc_mechs
    if home_arena_id is not None:
        team["home_arena_id"] = str(home_arena_id)
    return save_teams_to_disk(st.session_state.teams)


def delete_team(team_id):
    team = next((t for t in st.session_state.teams if t.get("id") == team_id), None)
    deleted = load_deleted_teams_from_disk()
    if team:
        team_name = str(team.get("name", "")).strip().lower()
        if team_name and team_name not in deleted.get("names", []):
            deleted.setdefault("names", []).append(team_name)
    team_id_str = str(team_id).strip()
    if team_id_str and team_id_str not in deleted.get("ids", []):
        deleted.setdefault("ids", []).append(team_id_str)
    save_deleted_teams_to_disk(deleted)

    st.session_state.teams = [t for t in st.session_state.teams if t.get("id") != team_id]
    save_teams_to_disk(st.session_state.teams)
    return True


def move_pilot(pilot_name, source_team_name, target_team_name):
    source_team = get_team_by_name(source_team_name)
    target_team = get_team_by_name(target_team_name)
    if not source_team or not target_team:
        return False
    if pilot_name not in source_team["players"]:
        return False
    if len(target_team["players"]) >= 6:
        return False

    source_team["players"].remove(pilot_name)
    target_team["players"].append(pilot_name)
    if "player_mechs" in source_team:
        mech = source_team["player_mechs"].pop(pilot_name, None)
        if mech:
            target_team.setdefault("player_mechs", {})[pilot_name] = mech
    if "player_mech_names" in source_team:
        mech_name = source_team["player_mech_names"].pop(pilot_name, None)
        if mech_name is not None:
            target_team.setdefault("player_mech_names", {})[pilot_name] = mech_name
    if "player_callsigns" in source_team:
        callsign = source_team["player_callsigns"].pop(pilot_name, None)
        if callsign is not None:
            target_team.setdefault("player_callsigns", {})[pilot_name] = callsign
    save_teams_to_disk(st.session_state.teams)
    return True


def get_promotion_candidates(teams, spots=SEASON_PROMOTION_SPOTS):
    return sorted(teams, key=lambda t: int(t.get("points", 0)), reverse=True)[:spots]


def apply_match_result(participant_names, winner_name, win_points=20, loss_points=-10, notes="", map_name="", mission_name=""):
    if len(participant_names) < 2:
        return False, "Select at least two teams for a match."
    if winner_name not in participant_names:
        return False, "Winning team must be one of the participating teams."

    now = datetime.now()
    updated_teams = []
    participant_pilots = []
    for team_name in participant_names:
        team = get_team_by_name(team_name)
        if not team:
            return False, f"Team {team_name} not found."

        if team_name == winner_name:
            team["points"] = int(team.get("points", 0)) + int(win_points)
            team["wins"] = int(team.get("wins", 0)) + 1
            team["points_change"] = int(team.get("points_change", 0)) + int(win_points)
            result = "Win"
        else:
            team["points"] = int(team.get("points", 0)) + int(loss_points)
            team["losses"] = int(team.get("losses", 0)) + 1
            team["points_change"] = int(team.get("points_change", 0)) + int(loss_points)
            result = "Loss"

        updated_teams.append({
            "name": team["name"],
            "points": team["points"],
            "tier": team["tier"],
            "result": result
        })
        participant_pilots.append({
            "team": team["name"],
            "pilots": [
                {"name": pilot, "callsign": get_player_call_sign(team, pilot)}
                for pilot in team.get("players", [])
            ]
        })

    save_teams_to_disk(st.session_state.teams)
    season_number = ensure_season_state(st.session_state.teams).get("season_number", 1)
    match_id = f"match_{season_number}_{len(st.session_state.matches) + 1}"
    social_data = copy.deepcopy(st.session_state.social_media)
    winning_team = get_team_by_name(winner_name)
    social_awards = award_social_media_match_win(
        social_data,
        winning_team,
        season_number,
        match_id,
        dict(account_pilot_options(st.secrets.get("accounts", {})))
    )
    match_record = {
        "id": match_id,
        "date": now.isoformat(),
        "participants": participant_names,
        "winner": winner_name,
        "points_awarded": {
            team_name: int(win_points) if team_name == winner_name else int(loss_points)
            for team_name in participant_names
        },
        "map": map_name,
        "mission": mission_name,
        "win_points": int(win_points),
        "loss_points": int(loss_points),
        "notes": notes,
        "updated_teams": updated_teams,
        "participant_pilots": participant_pilots,
        "social_media_awards": social_awards,
        "discord_result_sent": False,
        "leaderboard_released": False
    }
    match_record["discord_result_message"] = format_match_result_message(match_record)
    st.session_state.matches.append(match_record)
    save_matches_to_disk(st.session_state.matches)
    if not save_social_media_data(social_data):
        return False, "Match result saved, but social media growth could not be saved."
    st.session_state.social_media = social_data
    return True, "Match result recorded."


def get_player_mech(team, name):
    return canonicalize_mech_name(team.get("player_mechs", {}).get(name)) or ""


def get_player_mech_name(team, name):
    mech_names = team.get("player_mech_names", {})
    if not isinstance(mech_names, dict):
        return ""
    return str(mech_names.get(name, "")).strip()


def get_player_call_sign(team, name):
    return team.get("player_callsigns", {}).get(name, "")


def get_team_matches(team_name):
    matches = [m for m in st.session_state.matches if team_name in m.get("participants", [])]
    return sorted(matches, key=lambda x: x.get("date", ""), reverse=True)


def get_season_leg(season_state, leg_number):
    return next(
        (leg for leg in season_state.get("legs", []) if int(leg.get("number", 0)) == int(leg_number)),
        None
    )


def get_arena_name(arena_id):
    arena = next(
        (item for item in st.session_state.maps if item.get("id") == arena_id),
        None
    )
    return arena.get("name", "Unknown arena") if arena else "Unknown arena"


def get_team_accessible_arena_ids(team, arena_assignments, accounts):
    arena_ids = set()
    home_arena_id = team.get("home_arena_id")
    if home_arena_id:
        arena_ids.add(str(home_arena_id))

    team_id = str(team.get("id", ""))
    team_name = str(team.get("name", "")).strip().casefold()
    for offer in st.session_state.get("sponsorship_offers", []):
        if (
            offer.get("recipient_type") == "team"
            and sponsorship_is_active(offer)
            and (
                str(offer.get("team_id", "")) == team_id
                or str(offer.get("team_name", "")).strip().casefold() == team_name
            )
            and offer.get("arena_id")
        ):
            arena_ids.add(str(offer["arena_id"]))

    team_pilots = {
        str(name).strip().casefold()
        for name in team.get("players", []) or []
        if str(name).strip()
    }
    if not team_pilots:
        return arena_ids

    for username, account in accounts.items():
        if account.get("role") != "pilot":
            continue
        account_pilots = {
            str(account.get(name, "")).strip().casefold()
            for name in ("pilot", "roster_name")
            if str(account.get(name, "")).strip()
        }
        if not team_pilots.intersection(account_pilots):
            continue

        assigned_ids = arena_assignments.get(str(username).casefold(), [])
        if isinstance(assigned_ids, (list, tuple, set)):
            arena_ids.update(str(arena_id) for arena_id in assigned_ids if arena_id)
        arena_ids.update(get_pilot_sponsorship_arena_ids(username))
    return arena_ids


def get_arenas_available_to_teams(
    team_names,
    arena_names,
    arena_ids_by_name,
    arena_ids_by_team
):
    accessible_ids = set()
    for team_name in team_names:
        accessible_ids.update(arena_ids_by_team.get(team_name, set()))
    return [
        arena_name for arena_name in arena_names
        if str(arena_ids_by_name.get(arena_name, "")) in accessible_ids
    ]


def get_team_accounts(team, accounts):
    roster = {
        str(name).strip().casefold()
        for name in team.get("players", []) or []
        if str(name).strip()
    }
    team_name = str(team.get("name", "")).strip().casefold()
    team_accounts = []
    for username, account in accounts.items():
        if account.get("role") != "pilot":
            continue
        account_names = {
            str(account.get(name, "")).strip().casefold()
            for name in ("pilot", "roster_name")
            if str(account.get(name, "")).strip()
        }
        account_team = str(account.get("team", "")).strip().casefold()
        if roster.intersection(account_names) or account_team == team_name:
            team_accounts.append((username, account))
    return team_accounts


def get_team_challenge_voting_team(challenge):
    suvara = next(
        (
            team for team in st.session_state.teams
            if str(team.get("name", "")).casefold() == "suvara six"
        ),
        None
    )
    participant_ids = {
        str(challenge.get("from_team_id", "")),
        str(challenge.get("to_team_id", ""))
    }
    participant_names = {
        challenge.get("from_team_name"),
        challenge.get("to_team_name")
    }
    if suvara and (
        str(suvara.get("id", "")) in participant_ids
        or suvara.get("name") in participant_names
    ):
        return suvara
    return next(
        (
            team for team in st.session_state.teams
            if (
                str(team.get("id", "")) == str(challenge.get("to_team_id", ""))
                or team.get("name") == challenge.get("to_team_name")
            )
        ),
        None
    )


def get_team_challenge_voters(challenge, accounts):
    voting_team = get_team_challenge_voting_team(challenge)
    if not voting_team:
        return []
    return get_team_accounts(voting_team, accounts)


def get_team_challenge_vote_summary(challenge, accounts):
    voters = get_team_challenge_voters(challenge, accounts)
    eligible_usernames = {
        str(username).strip().casefold()
        for username, _ in voters
    }
    valid_votes = {}
    for username, vote in challenge.get("votes", {}).items():
        username_key = str(username).strip().casefold()
        if username_key in eligible_usernames and vote in {"accept", "reject"}:
            valid_votes[username_key] = vote
    voting_team = get_team_challenge_voting_team(challenge)
    is_suvara_vote = bool(
        voting_team
        and str(voting_team.get("name", "")).casefold() == "suvara six"
    )
    required_votes = 6 if is_suvara_vote else len(eligible_usernames)
    return {
        "accept": sum(vote == "accept" for vote in valid_votes.values()),
        "reject": sum(vote == "reject" for vote in valid_votes.values()),
        "submitted": len(valid_votes),
        "required": required_votes,
        "eligible": eligible_usernames
    }


def get_team_challenge_accessible_arena_ids(challenge, accounts):
    participant_names = {
        challenge.get("from_team_name"),
        challenge.get("to_team_name")
    }
    participant_teams = [
        team for team in st.session_state.teams
        if team.get("name") in participant_names
    ]
    if len(participant_names) != 2 or len(participant_teams) != 2:
        return set()
    return set().union(*(
        get_team_accessible_arena_ids(
            team,
            st.session_state.arena_assignments,
            accounts
        )
        for team in participant_teams
    ))


def get_team_social_totals(team, accounts, social_data):
    totals = {service: 0 for service in SOCIAL_MEDIA_SERVICES}
    for username, _ in get_team_accounts(team, accounts):
        profile = social_data.get("players", {}).get(str(username).strip().casefold(), {})
        for service in SOCIAL_MEDIA_SERVICES:
            totals[service] += int(profile.get("following", {}).get(service, 0) or 0)
    return totals


def get_team_sponsorships(team, sponsorships):
    team_id = str(team.get("id", ""))
    team_name = str(team.get("name", "")).strip().casefold()
    return [
        offer for offer in sponsorships
        if offer.get("recipient_type") == "team"
        and (
            str(offer.get("team_id", "")) == team_id
            or str(offer.get("team_name", "")).strip().casefold() == team_name
        )
    ]


def sponsorship_is_active(offer):
    if offer.get("status") != "accepted":
        return False
    expires_on = str(offer.get("expires_on", "")).strip()
    if not expires_on:
        return True
    try:
        expiry_date = datetime.strptime(expires_on, "%Y-%m-%d").date()
    except ValueError:
        return False
    return expiry_date >= datetime.now().date()


def get_pilot_sponsorship_arena_ids(username, team=None):
    username_key = str(username).strip().casefold()
    team_id = str(team.get("id", "")) if team else ""
    team_name = str(team.get("name", "")).strip().casefold() if team else ""
    arena_ids = set()
    for offer in st.session_state.get("sponsorship_offers", []):
        if not sponsorship_is_active(offer) or not offer.get("arena_id"):
            continue
        is_team_offer = (
            offer.get("recipient_type") == "team"
            and team is not None
            and (
                str(offer.get("team_id", "")) == team_id
                or str(offer.get("team_name", "")).strip().casefold() == team_name
            )
        )
        is_pilot_offer = (
            offer.get("recipient_type") != "team"
            and str(offer.get("recipient", "")).strip().casefold() == username_key
        )
        if is_team_offer or is_pilot_offer:
            arena_ids.add(str(offer["arena_id"]))
    return arena_ids


def save_team_challenges(challenges):
    return save_management_data(
        TEAM_CHALLENGES_FILE,
        challenges,
        "team match requests"
    )


def create_team_challenge(challenger, target, created_by):
    if str(challenger.get("id")) == str(target.get("id")):
        return None, "A team cannot challenge itself."
    if challenger.get("tier") != target.get("tier"):
        return None, "Challenges must be sent to a team in the same league."
    active_statuses = {
        "pending", "accepted", "awaiting_toss", "arena_selection", "scheduled"
    }
    if any(
        item.get("status") in active_statuses
        and {
            str(item.get("from_team_id", "")),
            str(item.get("to_team_id", ""))
        } == {str(challenger.get("id")), str(target.get("id"))}
        for item in st.session_state.team_challenges
    ):
        return None, "There is already an active match request between these teams."

    challenge = {
        "id": f"challenge_{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
        "from_team_id": str(challenger.get("id", "")),
        "from_team_name": str(challenger.get("name", "")),
        "to_team_id": str(target.get("id", "")),
        "to_team_name": str(target.get("name", "")),
        "league": str(challenger.get("tier", "")),
        "created_by": str(created_by),
        "created_at": datetime.now().isoformat(),
        "status": "pending",
        "votes": {}
    }
    return challenge, ""


def send_team_challenge_notification(challenge):
    if not DEFAULT_MATCH_REQUESTS_WEBHOOK:
        return False, "Set MATCH_REQUESTS_WEBHOOK in Streamlit secrets to notify Discord."
    content = (
        f"**Match request** — {challenge['from_team_name']} challenges "
        f"{challenge['to_team_name']} in {challenge['league']}.>"
    )
    return post_to_discord(
        DEFAULT_MATCH_REQUESTS_WEBHOOK,
        content,
        username="Sister",
        avatar_url=SISTER_AVATAR_URL
    )


def send_sponsorship_offer_notification(pilot_name):
    if not DEFAULT_MATCH_REQUESTS_WEBHOOK:
        return False, "Set MATCH_REQUESTS_WEBHOOK in Streamlit secrets to notify Discord."
    pilot_name = str(pilot_name).strip()
    if not pilot_name:
        return False, "The sponsorship offer has no player name to notify."
    content = f"@{pilot_name} you have an outstanding Sponsorship offer"
    return post_to_discord(
        DEFAULT_MATCH_REQUESTS_WEBHOOK,
        content,
        username="Sister",
        avatar_url=SISTER_AVATAR_URL
    )


def get_available_team_match_slots(challenge, season_state, matches, challenges):
    participants = [challenge.get("from_team_name", ""), challenge.get("to_team_name", "")]
    teams_by_name = {
        team.get("name", ""): team
        for team in st.session_state.teams
    }
    if any(name not in teams_by_name for name in participants):
        return []

    season_number = int(season_state.get("season_number", 1))
    challenge_id = str(challenge.get("id", ""))
    reserved_statuses = {"awaiting_toss", "arena_selection", "scheduled"}
    for name in participants:
        team = teams_by_name[name]
        remaining = season_state.get("remaining", {}).get(str(team.get("id", "")), {})
        active_reservations = sum(
            1 for other in challenges
            if str(other.get("id", "")) != challenge_id
            and other.get("status") in reserved_statuses
            and name in (other.get("from_team_name"), other.get("to_team_name"))
        )
        if int(remaining.get("matches", MATCHES_PER_SEASON)) <= active_reservations:
            return []

    occupied_slots = set()
    for record in matches:
        if int(record.get("season_number", season_number) or season_number) != season_number:
            continue
        if not record.get("leg") or not record.get("match_number"):
            continue
        for name in participants:
            if name in record.get("participants", []):
                occupied_slots.add((
                    name,
                    int(record["leg"]),
                    int(record["match_number"])
                ))

    for other in challenges:
        if str(other.get("id", "")) == challenge_id or other.get("status") not in reserved_statuses:
            continue
        if not other.get("leg") or not other.get("match_number"):
            continue
        for name in participants:
            if name in (other.get("from_team_name"), other.get("to_team_name")):
                occupied_slots.add((
                    name,
                    int(other["leg"]),
                    int(other["match_number"])
                ))

    slots = []
    suvara_name = next(
        (
            team["name"] for team in teams_by_name.values()
            if team.get("name", "").casefold() == "suvara six"
        ),
        ""
    )
    for leg_data in season_state.get("legs", []):
        leg_number = int(leg_data.get("number", 0))
        for sprint in range(1, SPRINTS_PER_LEG + 1):
            for match in range(1, MATCHES_PER_SPRINT + 1):
                match_number = (sprint - 1) * MATCHES_PER_SPRINT + match
                if any(
                    (name, leg_number, match_number) in occupied_slots
                    for name in participants
                ):
                    continue

                suvara_slot_id = ""
                if suvara_name in participants:
                    if leg_data.get("suvara_excluded_from_leg_pairings"):
                        continue
                    suvara_slot = next(
                        (
                            item for item in leg_data.get("suvara_matches", [])
                            if int(item.get("number", 0)) == match_number
                        ),
                        None
                    )
                    if (
                        not suvara_slot
                        or suvara_slot.get("waived")
                        or suvara_slot.get("resolved")
                        or (
                            suvara_slot.get("opponent")
                            and suvara_slot.get("challenge_id") != challenge_id
                        )
                    ):
                        continue
                    suvara_slot_id = str(suvara_slot.get("id", ""))

                if any(
                    team_name in participants
                    and challenge_slot_is_occupied(
                        leg_data,
                        match_number,
                        team_name,
                        suvara_name
                    )
                    for team_name in participants
                ):
                    continue

                slots.append({
                    "leg": leg_number,
                    "sprint": sprint,
                    "match": match,
                    "match_number": match_number,
                    "suvara_slot_id": suvara_slot_id
                })
    return slots


def challenge_slot_is_occupied(leg_data, match_number, team_name, suvara_name):
    if team_name == suvara_name:
        return False
    if any(
        int(slot.get("number", 0)) == match_number
        and slot.get("opponent") == team_name
        and not slot.get("waived")
        for slot in leg_data.get("suvara_matches", [])
    ):
        return True
    round_groups = [leg_data.get("league_rounds", [])]
    round_groups.extend(leg_data.get("league_rounds_by_tier", {}).values())
    return any(
        int(round_data.get("number", 0)) == match_number
        and any(
            team_name in (slot.get("team_a"), slot.get("team_b"))
            for slot in round_data.get("matches", [])
        )
        for rounds in round_groups
        for round_data in rounds
    )


def cast_team_challenge_vote(challenge_id, username, vote, accounts):
    if vote not in ("accept", "reject"):
        return False, "Choose accept or reject."
    challenges = copy.deepcopy(st.session_state.team_challenges)
    challenge = next(
        (item for item in challenges if item.get("id") == challenge_id),
        None
    )
    if not challenge or challenge.get("status") != "pending":
        return False, "This match request is no longer accepting votes."
    username_key = str(username).strip().casefold()
    vote_summary = get_team_challenge_vote_summary(challenge, accounts)
    if username_key not in vote_summary["eligible"]:
        return False, "This login is not eligible to vote on this match request."
    challenge.setdefault("votes", {})[username_key] = vote
    if not save_team_challenges(challenges):
        return False, "The vote could not be saved."
    st.session_state.team_challenges = challenges
    return True, "Your vote was recorded."


def close_team_challenge_vote(challenge_id, decision, admin_name, accounts):
    if decision not in ("votes", "accept", "reject"):
        return False, "Choose how to close the vote."
    challenges = copy.deepcopy(st.session_state.team_challenges)
    challenge = next(
        (item for item in challenges if item.get("id") == challenge_id),
        None
    )
    if not challenge or challenge.get("status") != "pending":
        return False, "This match request is no longer pending."
    decided_by_votes = decision == "votes"
    if decision == "votes":
        vote_summary = get_team_challenge_vote_summary(challenge, accounts)
        decision = (
            "accept"
            if vote_summary["accept"] > vote_summary["reject"]
            else "reject"
        )
    challenge["status"] = "accepted" if decision == "accept" else "rejected"
    challenge["decision_by"] = str(admin_name)
    challenge["decision_at"] = datetime.now().isoformat()
    challenge["decision_source"] = "vote" if decided_by_votes else "admin"
    if not save_team_challenges(challenges):
        return False, "The match request decision could not be saved."
    st.session_state.team_challenges = challenges
    return True, f"Match request {challenge['status']}."


def delete_team_challenge(challenge_id):
    challenges = copy.deepcopy(st.session_state.team_challenges)
    challenge = next(
        (item for item in challenges if item.get("id") == challenge_id),
        None
    )
    if not challenge:
        return False, "The match request no longer exists."
    if challenge.get("status") != "pending":
        return False, "Only pending match requests can be deleted."
    challenges.remove(challenge)
    if not save_team_challenges(challenges):
        return False, "The match request could not be deleted."
    st.session_state.team_challenges = challenges
    return True, "The pending match request was deleted."


def assign_team_challenge_slot(challenge_id, slot, accepting_team_name):
    challenges = copy.deepcopy(st.session_state.team_challenges)
    challenge = next(
        (item for item in challenges if item.get("id") == challenge_id),
        None
    )
    if not challenge or challenge.get("status") != "accepted":
        return False, "This match request is not ready to be scheduled."
    if accepting_team_name != challenge.get("to_team_name"):
        return False, "Only the team receiving the request can choose its match slot."

    available_slots = get_available_team_match_slots(
        challenge,
        st.session_state.season_state,
        st.session_state.matches,
        challenges
    )
    selected_slot = next(
        (
            candidate for candidate in available_slots
            if (
                int(candidate["leg"]) == int(slot.get("leg", 0))
                and int(candidate["sprint"]) == int(slot.get("sprint", 0))
                and int(candidate["match"]) == int(slot.get("match", 0))
            )
        ),
        None
    )
    if not selected_slot:
        return False, "That match slot is no longer available to both teams."

    season_state = copy.deepcopy(st.session_state.season_state)
    challenge["season_number"] = int(season_state.get("season_number", 1))
    challenge["leg"] = selected_slot["leg"]
    challenge["sprint"] = selected_slot["sprint"]
    challenge["match"] = selected_slot["match"]
    challenge["match_number"] = selected_slot["match_number"]
    challenge["suvara_slot_id"] = selected_slot["suvara_slot_id"]
    challenge["status"] = "awaiting_toss"
    challenger_name = challenge["from_team_name"]
    target_name = challenge["to_team_name"]
    suvara = next(
        (
            team for team in st.session_state.teams
            if team.get("name", "").casefold() == "suvara six"
        ),
        None
    )
    participant_names = {challenger_name, target_name}
    caller_team_name = (
        suvara["name"]
        if suvara and suvara["name"] in participant_names
        else challenger_name
    )
    challenge["coin_caller_team_name"] = caller_team_name

    if selected_slot["suvara_slot_id"]:
        leg_data = get_season_leg(season_state, selected_slot["leg"])
        suvara_slot = next(
            (
                item for item in leg_data.get("suvara_matches", [])
                if item.get("id") == selected_slot["suvara_slot_id"]
            ),
            None
        ) if leg_data else None
        if (
            not suvara_slot
            or suvara_slot.get("opponent")
            or suvara_slot.get("resolved")
            or suvara_slot.get("waived")
        ):
            return False, "That Suvara Six match slot is no longer free."
        suvara_slot["opponent"] = (
            target_name if challenger_name == suvara["name"] else challenger_name
        )
        suvara_slot["challenge_id"] = challenge_id
        if not save_season_state(season_state):
            return False, "The Suvara Six schedule could not be updated."

    if not save_team_challenges(challenges):
        if selected_slot["suvara_slot_id"]:
            save_season_state(st.session_state.season_state)
        return False, "The match request could not be scheduled."
    if selected_slot["suvara_slot_id"]:
        st.session_state.season_state = season_state
    st.session_state.team_challenges = challenges
    return True, "The match slot is reserved. Suvara Six can now call the coin toss."


def flip_team_challenge_coin(challenge_id, caller_team_name, call):
    if call not in ("Heads", "Tails"):
        return False, "Call heads or tails before flipping."
    challenges = copy.deepcopy(st.session_state.team_challenges)
    challenge = next(
        (item for item in challenges if item.get("id") == challenge_id),
        None
    )
    if (
        not challenge
        or challenge.get("status") != "awaiting_toss"
        or challenge.get("coin_caller_team_name") != caller_team_name
    ):
        return False, "This team cannot call the toss for the selected request."
    result = random.choice(("Heads", "Tails"))
    other_team = (
        challenge["to_team_name"]
        if caller_team_name == challenge["from_team_name"]
        else challenge["from_team_name"]
    )
    challenge["coin_call"] = call
    challenge["coin_result"] = result
    challenge["arena_picker_team_name"] = (
        caller_team_name if call == result else other_team
    )
    challenge["status"] = "arena_selection"
    challenge["coin_flipped_at"] = datetime.now().isoformat()
    if not save_team_challenges(challenges):
        return False, "The coin toss result could not be saved."
    st.session_state.team_challenges = challenges
    return True, f"The coin landed {result}. {challenge['arena_picker_team_name']} chooses the arena."


def select_team_challenge_arena(challenge_id, arena_id, accounts):
    challenges = copy.deepcopy(st.session_state.team_challenges)
    challenge = next(
        (item for item in challenges if item.get("id") == challenge_id),
        None
    )
    if not challenge or challenge.get("status") != "arena_selection":
        return False, "This match request is not waiting for an arena."
    arena_picker = next(
        (
            team for team in st.session_state.teams
            if team.get("name") == challenge.get("arena_picker_team_name")
        ),
        None
    )
    arena = next(
        (
            item for item in st.session_state.maps
            if str(item.get("id", "")) == str(arena_id)
            and item.get("name")
        ),
        None
    )
    if not arena_picker or not arena:
        return False, "The arena or team selecting it is no longer available."
    accessible_ids = get_team_challenge_accessible_arena_ids(
        challenge,
        accounts
    )
    if str(arena.get("id")) not in accessible_ids:
        return False, "That arena is not available to either team."

    season_state = copy.deepcopy(st.session_state.season_state)
    if challenge.get("suvara_slot_id"):
        leg_data = get_season_leg(season_state, challenge["leg"])
        suvara_slot = next(
            (
                item for item in leg_data.get("suvara_matches", [])
                if item.get("id") == challenge["suvara_slot_id"]
                and item.get("challenge_id") == challenge_id
            ),
            None
        ) if leg_data else None
        if not suvara_slot:
            return False, "The reserved Suvara Six match slot could not be found."
        suvara_slot["arena_id"] = arena["id"]

    challenge["arena_id"] = arena["id"]
    challenge["arena_name"] = arena["name"]
    challenge["status"] = "scheduled"
    challenge["scheduled_at"] = datetime.now().isoformat()
    if challenge.get("suvara_slot_id") and not save_season_state(season_state):
        return False, "The selected arena could not be saved to the Suvara Six schedule."
    if not save_team_challenges(challenges):
        if challenge.get("suvara_slot_id"):
            save_season_state(st.session_state.season_state)
        return False, "The selected arena could not be saved to the match request."
    if challenge.get("suvara_slot_id"):
        st.session_state.season_state = season_state
    st.session_state.team_challenges = challenges
    return True, f"{arena['name']} is set for the scheduled match."


def complete_team_challenge_result(challenge_id, winner, record):
    updated_challenges = copy.deepcopy(st.session_state.team_challenges)
    updated_challenge = next(
        (
            item for item in updated_challenges
            if item.get("id") == challenge_id
        ),
        None
    )
    if not updated_challenge or updated_challenge.get("status") != "scheduled":
        return False, "The scheduled match request could not be found or is no longer scheduled."

    updated_challenge["status"] = "completed"
    updated_challenge["winner"] = winner
    updated_challenge["result_record_id"] = record["id"]
    updated_challenge["completed_at"] = datetime.now().isoformat()
    record["team_challenge_id"] = challenge_id
    if not save_matches_to_disk(st.session_state.matches):
        return False, "The result was saved, but its challenge link could not be saved."
    if not save_team_challenges(updated_challenges):
        return False, "The result was saved, but the challenge status could not be updated."
    st.session_state.team_challenges = updated_challenges
    return True, "The match result was recorded."


def resolve_team_challenge(challenge_id, winner):
    challenge = next(
        (
            item for item in st.session_state.team_challenges
            if item.get("id") == challenge_id
        ),
        None
    )
    if not challenge or challenge.get("status") != "scheduled":
        return False, "This match request is not scheduled.", None
    if challenge.get("suvara_slot_id"):
        return (
            False,
            "Resolve this Suvara Six match from Season Management's scheduled lineup.",
            None
        )
    if int(challenge.get("season_number", st.session_state.season_state.get("season_number", 1))) != int(
        st.session_state.season_state.get("season_number", 1)
    ):
        return False, "This match was scheduled in a previous season and cannot be recorded in the current season.", None
    participants = [challenge["from_team_name"], challenge["to_team_name"]]
    if winner != "Draw" and winner not in participants:
        return False, "Choose one of the teams or a draw.", None

    season_state = copy.deepcopy(st.session_state.season_state)
    teams = copy.deepcopy(st.session_state.teams)
    matches = copy.deepcopy(st.session_state.matches)
    social_data = copy.deepcopy(st.session_state.social_media)
    team_by_name = {team.get("name"): team for team in teams}
    if any(name not in team_by_name for name in participants):
        return False, "A participating team no longer exists.", None
    try:
        record = create_scheduled_match_record(
            teams,
            participants,
            winner,
            challenge["arena_id"],
            {
                "schedule_id": challenge["id"],
                "leg": challenge["leg"],
                "sprint": challenge["sprint"],
                "match_number": challenge["match_number"],
                "suvara_match": False
            },
            season_state,
            social_data
        )
    except (KeyError, ValueError) as err:
        return False, str(err), None
    for team in teams:
        if team["name"] in participants:
            update_remaining_for_match(season_state, team)
    record["discord_messages"] = build_scheduled_match_messages(record)
    record["discord_messages_sent"] = 0
    matches.append(record)
    if not save_teams_to_disk(teams):
        return False, "The match result could not be saved to the team roster.", None
    if not save_matches_to_disk(matches):
        return False, "Team stats were saved, but match history could not be updated.", None
    if not save_season_state(season_state):
        return False, "Team stats and match history were saved, but season progress could not be updated.", None
    if not save_social_media_data(social_data):
        return False, "The result was saved, but social-media growth could not be saved.", None
    st.session_state.teams = teams
    st.session_state.matches = matches
    st.session_state.season_state = season_state
    st.session_state.social_media = social_data

    completed, completion_message = complete_team_challenge_result(
        challenge_id,
        winner,
        record
    )
    return completed, completion_message, record


RANDOM_MATCH_ARENA_LABEL = "Random at finalization"


RANDOM_ARENA_SELECTION = "__random_arena__"


def assign_team_home_arenas(teams, arena_selections, arenas):
    available_arenas = [
        arena for arena in arenas
        if arena.get("id") and arena.get("name")
    ]
    if not available_arenas:
        return False, "Create at least one arena before assigning team home arenas."

    arena_by_id = {str(arena["id"]): arena for arena in available_arenas}
    assignments = []
    for team in teams:
        selected_arena_id = arena_selections.get(str(team["id"]), RANDOM_ARENA_SELECTION)
        if selected_arena_id == RANDOM_ARENA_SELECTION:
            selected_arena = random.choice(available_arenas)
        else:
            selected_arena = arena_by_id.get(str(selected_arena_id))
            if not selected_arena:
                return False, f"The selected arena for {team['name']} is no longer available."
        assignments.append((team, selected_arena["id"]))

    for team, arena_id in assignments:
        team["home_arena_id"] = arena_id
    return True, f"Assigned home arenas to {len(assignments)} team(s)."


def create_scheduled_match_record(
    teams,
    participants,
    winner,
    arena_id,
    schedule_details,
    season_state,
    social_data
):
    now = datetime.now().isoformat()
    is_draw = winner == "Draw"
    winner_name = "Draw" if is_draw else winner
    point_awards = {}
    team_results = {}
    updated_teams = []
    participant_pilots = []

    for participant in participants:
        team = next((item for item in teams if item.get("name") == participant), None)
        if not team:
            raise ValueError(f"Team '{participant}' no longer exists.")
        if is_draw:
            points = MATCH_DRAW_POINTS
            result = "Draw"
            team["draws"] = int(team.get("draws", 0)) + 1
        elif participant == winner:
            points = MATCH_WIN_POINTS
            result = "Win"
            team["wins"] = int(team.get("wins", 0)) + 1
        else:
            points = 0
            result = "Loss"
            team["losses"] = int(team.get("losses", 0)) + 1

        team["points"] = int(team.get("points", 0)) + points
        team["points_change"] = int(team.get("points_change", 0)) + points
        point_awards[participant] = points
        team_results[participant] = result
        updated_teams.append({
            "name": participant,
            "points": team["points"],
            "tier": team.get("tier", ""),
            "result": result,
            "points_awarded": points
        })
        participant_pilots.append({
            "team": participant,
            "pilots": [
                {"name": pilot, "callsign": get_player_call_sign(team, pilot), "mech": get_player_mech(team, pilot)}
                for pilot in team.get("players", [])
            ]
        })

    arena_name = get_arena_name(arena_id)
    match_id = f"season_{season_state['season_number']}_{schedule_details['schedule_id']}"
    social_awards = {}
    if not is_draw:
        winning_team = next(team for team in teams if team.get("name") == winner_name)
        social_awards = award_social_media_match_win(
            social_data,
            winning_team,
            season_state["season_number"],
            match_id,
            dict(account_pilot_options(st.secrets.get("accounts", {})))
        )
    record = {
        "id": match_id,
        "date": now,
        "participants": participants,
        "winner": winner_name,
        "outcome": "Draw" if is_draw else "Win",
        "map": arena_name,
        "arena_id": arena_id,
        "mission": "",
        "win_points": MATCH_WIN_POINTS,
        "loss_points": 0,
        "draw_points": MATCH_DRAW_POINTS,
        "points_awarded": point_awards,
        "team_results": team_results,
        "notes": "",
        "updated_teams": updated_teams,
        "participant_pilots": participant_pilots,
        "season_number": season_state["season_number"],
        "leg": schedule_details["leg"],
        "sprint": schedule_details["sprint"],
        "match_number": schedule_details["match_number"],
        "suvara_match": schedule_details["suvara_match"],
        "social_media_awards": social_awards,
        "discord_result_sent": False,
        "leaderboard_released": False
    }
    return record


def commit_scheduled_match(leg_number, slot, participants, winner, round_number, suvara_match):
    season_state = copy.deepcopy(st.session_state.season_state)
    teams = copy.deepcopy(st.session_state.teams)
    matches = copy.deepcopy(st.session_state.matches)
    social_data = copy.deepcopy(st.session_state.social_media)
    leg = get_season_leg(season_state, leg_number)
    if not leg:
        return False, "The selected leg does not exist.", None
    if suvara_match:
        slot = next((item for item in leg["suvara_matches"] if item.get("id") == slot.get("id")), None)
    else:
        round_data = next(
            (item for item in leg["league_rounds"] if int(item.get("number", 0)) == int(round_number)),
            None
        )
        slot = next(
            (item for item in round_data.get("matches", []) if item.get("id") == slot.get("id")),
            None
        ) if round_data else None
    if not slot:
        return False, "The scheduled match is no longer available.", None
    if slot.get("resolved") or slot.get("waived"):
        return False, "This scheduled match has already been resolved or removed.", None

    try:
        details = {
            "schedule_id": slot["id"],
            "leg": int(leg_number),
            "sprint": int(slot["sprint"]) if suvara_match else (int(round_number) - 1) // MATCHES_PER_SPRINT + 1,
            "match_number": int(slot.get("number", 0)) if suvara_match else int(round_number),
            "suvara_match": bool(suvara_match)
        }
        record = create_scheduled_match_record(
            teams,
            participants,
            winner,
            slot.get("arena_id", ""),
            details,
            season_state,
            social_data
        )
    except (KeyError, ValueError) as err:
        return False, str(err), None

    matches.append(record)
    slot["resolved"] = True
    slot["winner"] = record["winner"]
    slot["resolved_at"] = record["date"]
    for team in teams:
        if team["name"] in participants:
            update_remaining_for_match(season_state, team)

    if suvara_match:
        sprint = int(slot["sprint"])
        sprint_slots = [item for item in leg["suvara_matches"] if int(item["sprint"]) == sprint]
        completed_sprints = leg.setdefault("completed_sprints", [])
        if all(item.get("resolved") or item.get("waived") for item in sprint_slots) and sprint not in completed_sprints:
            completed_sprints.append(sprint)
            suvara = next((team for team in teams if team["name"].casefold() == "suvara six".casefold()), None)
            remaining = season_state["remaining"][str(suvara["id"])] if suvara else None
            if remaining:
                remaining["sprints"] = max(0, int(remaining.get("sprints", 0)) - 1)
        completed_legs = season_state.setdefault("completed_legs", [])
        if all(item.get("resolved") or item.get("waived") for item in leg["suvara_matches"]) and int(leg_number) not in completed_legs:
            completed_legs.append(int(leg_number))
            suvara = next((team for team in teams if team["name"].casefold() == "suvara six".casefold()), None)
            if suvara:
                remaining = season_state["remaining"][str(suvara["id"])]
                remaining["legs"] = max(0, int(remaining.get("legs", 0)) - 1)

    if not save_teams_to_disk(teams):
        return False, "Match results could not be saved to the team roster.", None
    if not save_matches_to_disk(matches):
        return False, "Match history could not be saved.", None
    if not save_season_state(season_state):
        return False, "Season progress could not be saved.", None
    if not save_social_media_data(social_data):
        return False, "Match result saved, but social media growth could not be saved.", None
    st.session_state.teams = teams
    st.session_state.matches = matches
    st.session_state.season_state = season_state
    st.session_state.social_media = social_data
    return True, "Scheduled match resolved and points awarded.", record


def finalize_league_matches(leg_number, round_number, tier=None):
    season_state = copy.deepcopy(st.session_state.season_state)
    teams = copy.deepcopy(st.session_state.teams)
    matches = copy.deepcopy(st.session_state.matches)
    social_data = copy.deepcopy(st.session_state.social_media)
    arena_names = [
        arena.get("name", "")
        for arena in st.session_state.maps
        if arena.get("name") and arena.get("id")
    ]
    arena_ids_by_name = {
        arena.get("name"): arena.get("id")
        for arena in st.session_state.maps
        if arena.get("name") and arena.get("id")
    }
    accounts = st.secrets.get("accounts", {})
    arena_ids_by_team = {
        team["name"]: get_team_accessible_arena_ids(
            team,
            st.session_state.arena_assignments,
            accounts
        )
        for team in teams
    }
    leg = get_season_leg(season_state, leg_number)
    suvara = next(
        (team for team in teams if team.get("name", "").casefold() == "suvara six"),
        None
    )
    if not leg or not suvara:
        return False, "The selected leg or Suvara Six team is unavailable.", []
    selected_tier = tier or suvara.get("tier")
    is_suvara_tier = selected_tier == suvara.get("tier")
    if is_suvara_tier:
        rounds = leg["league_rounds"]
        if not leg.get("league_pairing_generated"):
            return False, "Pair the league teams for this leg before finalizing.", []
    else:
        rounds = leg.get("league_rounds_by_tier", {}).get(selected_tier, [])
        if not rounds:
            return False, f"Set up pairings for {selected_tier} before finalizing.", []

    if len(rounds) != MATCHES_PER_LEG:
        return False, f"Leg {leg_number} must have {MATCHES_PER_LEG} match rounds.", []
    round_data = next(
        (item for item in rounds if int(item.get("number", 0)) == int(round_number)),
        None
    )
    if not round_data:
        return False, "The selected match set does not exist.", []
    if round_data.get("finalized"):
        return False, f"{selected_tier} match set {round_number} has already been finalized.", []

    previous_pairs = set()
    excluded_teams = set(leg.get("league_excluded_teams", []))
    eligible_teams = {
        team["name"] for team in teams
        if team.get("tier") == selected_tier
        and team.get("name") != suvara.get("name")
        and team.get("name") not in excluded_teams
    }
    for other_round in rounds:
        other_round_number = int(other_round.get("number", 0))
        if not 1 <= other_round_number <= MATCHES_PER_LEG:
            return False, "A league match round has an invalid number.", []
        suvara_opponent = ""
        if is_suvara_tier and not leg.get("suvara_excluded_from_leg_pairings"):
            suvara_opponent = leg["suvara_matches"][other_round_number - 1].get("opponent", "")
            if suvara_opponent in excluded_teams:
                return False, "An excluded team cannot play Suvara Six this leg.", []
        round_teams = set()
        for slot in other_round.get("matches", []):
            team_a = slot.get("team_a", "")
            team_b = slot.get("team_b", "")
            if not team_a or not team_b or team_a == team_b:
                return False, "Every league match needs two distinct teams and an arena.", []
            pair = tuple(sorted((team_a, team_b), key=str.casefold))
            if team_a in excluded_teams or team_b in excluded_teams:
                return False, "An excluded team cannot appear in a league match.", []
            if team_a not in eligible_teams or team_b not in eligible_teams:
                return False, f"Every match must include two teams from {selected_tier}.", []
            if team_a == suvara_opponent or team_b == suvara_opponent:
                return False, "Suvara Six's opponent cannot also play in that round's league matches.", []
            if team_a in round_teams or team_b in round_teams:
                return False, "A team can only appear in one non-Suvara match per round.", []
            if pair in previous_pairs:
                return False, "A team matchup cannot be repeated during the same leg.", []
            round_teams.update((team_a, team_b))
            previous_pairs.add(pair)

    pending_matches = [
        slot for slot in round_data.get("matches", [])
        if not slot.get("resolved")
    ]
    if not pending_matches and round_data.get("matches"):
        return False, "There are no league matches to finalize.", []

    records = []
    try:
        for slot in pending_matches:
            participants = [slot.get("team_a", ""), slot.get("team_b", "")]
            if not all(participants) or participants[0] == participants[1]:
                return False, "Every league match needs two distinct teams and an arena.", []
            available_arena_names = get_arenas_available_to_teams(
                participants,
                arena_names,
                arena_ids_by_name,
                arena_ids_by_team
            )
            available_arena_ids = [
                arena_ids_by_name[name]
                for name in available_arena_names
            ]
            selected_arena_id = slot.get("arena_id")
            if selected_arena_id:
                if str(selected_arena_id) not in {
                    str(arena_id) for arena_id in available_arena_ids
                }:
                    return False, "The selected arena is no longer available to either team.", []
            elif available_arena_ids:
                slot["arena_id"] = random.choice(available_arena_ids)
            else:
                return False, "No arenas are available to either team for this match.", []
            winner = slot.get("winner", "")
            winner_randomized = not winner
            if winner_randomized:
                winner = random.choice(participants)
            if winner != "Draw" and winner not in participants:
                return False, "A league match winner must be one of its participating teams or a draw.", []

            match_number = int(round_data["number"])
            record = create_scheduled_match_record(
                teams,
                participants,
                winner,
                slot["arena_id"],
                {
                    "schedule_id": slot["id"],
                    "leg": int(leg_number),
                    "sprint": (match_number - 1) // MATCHES_PER_SPRINT + 1,
                    "match_number": match_number,
                    "suvara_match": False
                },
                season_state,
                social_data
            )
            record["winner_randomized"] = winner_randomized
            record["league_tier"] = selected_tier
            record["discord_messages"] = build_scheduled_match_messages(record)
            record["discord_messages_sent"] = 0
            slot["winner"] = winner
            slot["resolved"] = True
            slot["resolved_at"] = record["date"]
            for team in teams:
                if team["name"] in participants:
                    update_remaining_for_match(season_state, team)
            matches.append(record)
            records.append(record)
    except (KeyError, ValueError) as err:
        return False, str(err), []

    round_data["finalized"] = True
    if is_suvara_tier:
        leg["league_matches_finalized"] = all(
            item.get("finalized") for item in rounds
        )
    if not records:
        if not save_season_state(season_state):
            return False, "League schedule results could not be saved.", []
        st.session_state.season_state = season_state
        return True, f"Finalized {selected_tier} match set {round_number}; no matches were scheduled.", []
    if not save_teams_to_disk(teams):
        return False, "League results could not be saved to the team roster.", []
    if not save_matches_to_disk(matches):
        return False, "League match history could not be saved.", []
    if not save_season_state(season_state):
        return False, "League schedule results could not be saved.", []
    if not save_social_media_data(social_data):
        return False, "League results saved, but social media growth could not be saved.", []
    st.session_state.teams = teams
    st.session_state.matches = matches
    st.session_state.season_state = season_state
    st.session_state.social_media = social_data
    return True, f"Finalized {len(records)} {selected_tier} match(es) in set {round_number}.", records


def undo_social_media_match_awards(social_data, match_record):
    match_id = str(match_record.get("id", ""))
    season_number = int(match_record.get("season_number", 0) or 0)
    awards_by_username = {
        str(username).strip().casefold(): award
        for username, award in match_record.get("social_media_awards", {}).items()
    }
    for username, profile in social_data.get("players", {}).items():
        matching_events = [
            event for event in profile.get("activity", [])
            if event.get("type") == "match_win"
            and str(event.get("match_id", "")) == match_id
        ]
        award = awards_by_username.get(str(username).strip().casefold(), {})
        service_awards = award.get("services", {})
        if not service_awards and matching_events:
            service_awards = matching_events[0].get("services", {})

        for service, service_award in service_awards.items():
            added = max(0, int(service_award.get("added", 0) or 0))
            following = profile.setdefault("following", {})
            following[service] = max(
                0,
                int(following.get(service, 0) or 0) - added
            )
            if int(profile.get("season_number", 0) or 0) == season_number:
                season_growth = profile.setdefault("season_growth", {})
                season_growth[service] = max(
                    0,
                    int(season_growth.get(service, 0) or 0) - added
                )

        retained_activity = []
        for event in profile.get("activity", []):
            if event.get("type") == "match_win" and str(event.get("match_id", "")) == match_id:
                continue
            retained_activity.append(event)
        profile["activity"] = retained_activity


def undo_finalized_league_match_set(leg_number, round_number, tier=None):
    season_state = copy.deepcopy(st.session_state.season_state)
    teams = copy.deepcopy(st.session_state.teams)
    matches = copy.deepcopy(st.session_state.matches)
    social_data = copy.deepcopy(st.session_state.social_media)
    leg = get_season_leg(season_state, leg_number)
    suvara = next(
        (team for team in teams if team.get("name", "").casefold() == "suvara six"),
        None
    )
    if not leg or not suvara:
        return False, "The selected leg or Suvara Six team is unavailable."

    selected_tier = tier or suvara.get("tier")
    rounds = (
        leg.get("league_rounds", [])
        if selected_tier == suvara.get("tier")
        else leg.get("league_rounds_by_tier", {}).get(selected_tier, [])
    )
    round_data = next(
        (item for item in rounds if int(item.get("number", 0)) == int(round_number)),
        None
    )
    if not round_data or not round_data.get("finalized"):
        return False, "The selected match set is not finalized."

    season_number = int(season_state.get("season_number", 1))
    records_by_id = {
        str(record.get("id", "")): record
        for record in matches
    }
    undo_items = []
    team_by_name = {team.get("name", ""): team for team in teams}
    for slot in round_data.get("matches", []):
        record_id = f"season_{season_number}_{slot.get('id', '')}"
        record = records_by_id.get(record_id)
        if not record:
            return False, f"Could not find the saved result for {slot.get('id', 'a match')}."
        participants = record.get("participants", [])
        if set(participants) != {slot.get("team_a"), slot.get("team_b")}:
            return False, f"The saved result for {slot.get('id', 'a match')} no longer matches its teams."
        if any(name not in team_by_name for name in participants):
            return False, f"A team from {slot.get('id', 'a match')} no longer exists."
        undo_items.append((slot, record))

    for slot, record in undo_items:
        team_results = record.get("team_results", {})
        points_awarded = record.get("points_awarded", {})
        for team_name in record.get("participants", []):
            team = team_by_name[team_name]
            result = team_results.get(team_name)
            if result == "Win":
                team["wins"] = max(0, int(team.get("wins", 0)) - 1)
            elif result == "Loss":
                team["losses"] = max(0, int(team.get("losses", 0)) - 1)
            elif result == "Draw":
                team["draws"] = max(0, int(team.get("draws", 0)) - 1)

            points = int(points_awarded.get(team_name, 0) or 0)
            team["points"] = int(team.get("points", 0)) - points
            team["points_change"] = int(team.get("points_change", 0)) - points

            remaining = season_state.setdefault("remaining", {}).setdefault(
                str(team["id"]),
                {
                    "matches": MATCHES_PER_SEASON,
                    "sprints": SEASON_LEGS * SPRINTS_PER_LEG,
                    "legs": SEASON_LEGS
                }
            )
            remaining["matches"] = int(remaining.get("matches", 0)) + 1

        undo_social_media_match_awards(social_data, record)
        slot["resolved"] = False
        slot.pop("resolved_at", None)
        slot["winner"] = "" if record.get("winner_randomized") else record.get("winner", "")
        slot["outcome"] = ""

    removed_record_ids = {str(record.get("id", "")) for _, record in undo_items}
    matches = [
        record for record in matches
        if str(record.get("id", "")) not in removed_record_ids
    ]
    round_data["finalized"] = False
    if selected_tier == suvara.get("tier"):
        leg["league_matches_finalized"] = bool(rounds) and all(
            item.get("finalized") for item in rounds
        )

    if not save_teams_to_disk(teams):
        return False, "Match results could not be removed from the team roster."
    if not save_matches_to_disk(matches):
        return False, "Team stats were reverted, but match history could not be updated."
    if not save_season_state(season_state):
        return False, "Team stats and match history were updated, but season progress could not be saved."
    if not save_social_media_data(social_data):
        return False, "Match results and season progress were updated, but social media could not be reverted."

    st.session_state.teams = teams
    st.session_state.matches = matches
    st.session_state.season_state = season_state
    st.session_state.social_media = social_data
    return True, f"Undid {len(undo_items)} match result(s) in {selected_tier} set {round_number}."


def consume_season_capacity(season_state, team, matches, sprints, legs):
    remaining = season_state["remaining"].setdefault(str(team["id"]), {
        "matches": MATCHES_PER_SEASON,
        "sprints": SEASON_LEGS * SPRINTS_PER_LEG,
        "legs": SEASON_LEGS
    })
    matches = int(matches)
    sprints = int(sprints)
    legs = int(legs)
    requested_legs = legs
    equivalent_matches = matches + sprints * MATCHES_PER_SPRINT + legs * MATCHES_PER_LEG
    equivalent_sprints = sprints + legs * SPRINTS_PER_LEG
    if matches < 0 or sprints < 0 or legs < 0:
        return False, "Season adjustments cannot be negative."
    if equivalent_matches > int(remaining.get("matches", 0)):
        return False, f"{team['name']} has only {remaining.get('matches', 0)} matches remaining."
    if equivalent_sprints > int(remaining.get("sprints", 0)):
        return False, f"{team['name']} has only {remaining.get('sprints', 0)} sprints remaining."
    if legs > int(remaining.get("legs", 0)):
        return False, f"{team['name']} has only {remaining.get('legs', 0)} legs remaining."

    if team["name"].casefold() == "suvara six":
        ordered_legs = sorted(
            season_state["legs"],
            key=lambda leg_data: int(leg_data.get("number", 0))
        )
        pending_slots = [
            (leg, slot)
            for leg in ordered_legs
            for slot in sorted(
                leg["suvara_matches"],
                key=lambda match_slot: int(match_slot.get("number", 0))
            )
            if not slot.get("resolved") and not slot.get("waived")
        ]
        if len(pending_slots) < equivalent_matches:
            return False, "There are not enough unresolved Suvara Six match slots to remove that much season capacity."

        used_slots = set()
        for leg_data in ordered_legs:
            if legs <= 0:
                break
            if all(not item.get("resolved") and not item.get("waived") for item in leg_data["suvara_matches"]):
                for slot in leg_data["suvara_matches"]:
                    slot["waived"] = True
                    used_slots.add(slot["id"])
                leg_data.setdefault("completed_sprints", []).extend(
                    sprint for sprint in (1, 2) if sprint not in leg_data.get("completed_sprints", [])
                )
                season_state.setdefault("completed_legs", []).append(int(leg_data["number"]))
                legs -= 1
        if legs:
            return False, "A whole leg can only be removed when all of its matches are still unresolved."

        for leg_data in ordered_legs:
            for sprint in (1, 2):
                if sprints <= 0:
                    break
                sprint_slots = sorted(
                    (
                        item for item in leg_data["suvara_matches"]
                        if int(item["sprint"]) == sprint
                    ),
                    key=lambda match_slot: int(match_slot.get("number", 0))
                )
                if sprint in leg_data.get("completed_sprints", []):
                    continue
                if all(not item.get("resolved") and not item.get("waived") for item in sprint_slots):
                    for slot in sprint_slots:
                        slot["waived"] = True
                        used_slots.add(slot["id"])
                    leg_data.setdefault("completed_sprints", []).append(sprint)
                    sprints -= 1
            if sprints <= 0:
                break
        if sprints:
            return False, "A sprint can only be removed when all four of its matches are unresolved."

        remaining_to_waive = equivalent_matches - len(used_slots)
        for _, slot in pending_slots:
            if remaining_to_waive <= 0:
                break
            if slot["id"] not in used_slots:
                slot["waived"] = True
                used_slots.add(slot["id"])
                remaining_to_waive -= 1
        if remaining_to_waive:
            return False, "There are not enough unplayed Suvara Six matches to apply that adjustment."

        for leg_data in season_state["legs"]:
            if (
                not leg_data.get("league_matches_finalized")
                and any(slot.get("id") in used_slots for slot in leg_data["suvara_matches"])
            ):
                leg_data["league_rounds"] = []
                leg_data["league_pairing_generated"] = False

    completed_sprint_count = 0
    completed_leg_count = 0
    if team["name"].casefold() == "suvara six":
        for leg_data in season_state["legs"]:
            completed_sprints = leg_data.setdefault("completed_sprints", [])
            for sprint in (1, 2):
                sprint_slots = [item for item in leg_data["suvara_matches"] if int(item["sprint"]) == sprint]
                if all(item.get("resolved") or item.get("waived") for item in sprint_slots) and sprint not in completed_sprints:
                    completed_sprints.append(sprint)
                    completed_sprint_count += 1
            completed_legs = season_state.setdefault("completed_legs", [])
            leg_number = int(leg_data["number"])
            if all(item.get("resolved") or item.get("waived") for item in leg_data["suvara_matches"]) and leg_number not in completed_legs:
                completed_legs.append(leg_number)
                completed_leg_count += 1

    remaining["matches"] -= equivalent_matches
    remaining["sprints"] -= max(equivalent_sprints, completed_sprint_count)
    remaining["legs"] -= max(requested_legs, completed_leg_count)
    return True, {
        "matches_removed": equivalent_matches,
        "sprints_removed": equivalent_sprints,
        "legs_removed": requested_legs,
        "points_awarded": equivalent_matches * MATCH_WIN_POINTS
    }


def build_scheduled_match_message(match):
    details = (
        f"Season {match['season_number']} · Leg {match['leg']} · "
        f"Sprint {match['sprint']} · Match {match['match_number']}"
    )
    outcome = "Draw" if match.get("winner") == "Draw" else f"{match['winner']} wins"
    awards = ", ".join(
        f"{team}: +{points} pts"
        for team, points in match.get("points_awarded", {}).items()
    )
    return (
        f"**Miyo Match Result**\n{details}\n"
        f"{' vs '.join(match['participants'])}\n"
        f"Arena: {match.get('map', 'Unknown arena')}\n"
        f"Result: {outcome}\n{awards}"
    )


def build_scheduled_match_messages(match):
    return [
        build_scheduled_match_message(match),
        *build_hype_or_salt_messages(match)
    ]


def build_upcoming_pairing_announcement_messages(
    season_number,
    leg_number,
    tier,
    round_number,
    slot
):
    team_a = slot["team_a"]
    team_b = slot["team_b"]
    arena_name = (
        get_arena_name(slot.get("arena_id"))
        if slot.get("arena_id")
        else "To be announced"
    )
    update = (
        "**New Season Update**\n"
        f"Season {season_number} · Leg {leg_number} · {tier} · Match set {round_number}\n"
        f"**Upcoming match:** {team_a} vs {team_b}\n"
        f"Arena: {arena_name}"
    )
    crowd_hype = [
        f"The crowd is already buzzing—everyone wants to see {team_a} take on {team_b}!",
        f"You can feel the excitement building: {team_a} vs {team_b} is coming up!",
        "Fans are on their feet already. Who will make the first big play?",
        "The arena is alive with anticipation—this matchup could steal the show!",
        "No result yet, just pure anticipation. The crowd can't wait for this one!",
        f"All eyes are on {team_a} and {team_b}; the season's next big moment is almost here!",
        "The roar is growing as the teams get ready to take the arena!",
        "The stands are filling fast, and the crowd wants to see every moment!"
    ]
    return [
        update,
        *random.sample(crowd_hype, min(5, len(crowd_hype)))
    ]


def send_upcoming_pairing_announcement(
    slot,
    webhook_url,
    season_number,
    leg_number,
    tier,
    round_number
):
    if not webhook_url:
        return False, "Configure MATCH_RESULTS_WEBHOOK to announce upcoming pairings.", True

    messages = slot.get("pairing_announcement_messages")
    if not isinstance(messages, list) or not messages:
        messages = build_upcoming_pairing_announcement_messages(
            season_number,
            leg_number,
            tier,
            round_number,
            slot
        )
        slot["pairing_announcement_messages"] = messages
        slot["pairing_announcement_messages_sent"] = 0
        if not save_season_state():
            return (
                False,
                "The pairing announcement could not be saved; no Discord messages were sent.",
                False
            )

    sent_count = min(
        max(int(slot.get("pairing_announcement_messages_sent", 0)), 0),
        len(messages)
    )
    for index in range(sent_count, len(messages)):
        is_update = index == 0
        posted, message = post_to_discord(
            webhook_url,
            messages[index],
            username="Miyo" if is_update else "chat",
            avatar_url=(
                st.session_state.get("match_results_avatar")
                if is_update else DEFAULT_CHAT_AVATAR
            )
        )
        if not posted:
            slot["pairing_announcement_messages_sent"] = index
            slot["pairing_announcement_status"] = message
            progress_saved = save_season_state()
            if not progress_saved:
                return (
                    False,
                    f"Discord delivery failed and announcement progress could not be saved: {message}",
                    False
                )
            prefix = "Pairing announcement" if is_update else "Crowd-hype send"
            return False, f"{prefix} failed: {message}", True

        slot["pairing_announcement_messages_sent"] = index + 1
        if not save_season_state():
            return (
                False,
                f"Discord post {index + 1} was sent, but announcement progress could not be saved.",
                False
            )

    slot["pairing_announcement_sent"] = True
    slot["pairing_announcement_status"] = (
        f"Sent the upcoming match announcement and {len(messages) - 1} crowd-hype messages."
    )
    if not save_season_state():
        return False, "Discord posts were sent, but announcement completion could not be saved.", False
    return True, slot["pairing_announcement_status"], True


def has_pairing_announcement_activity(rounds):
    return any(
        slot.get("pairing_announcement_sent")
        or int(slot.get("pairing_announcement_messages_sent", 0) or 0) > 0
        or bool(slot.get("pairing_announcement_messages"))
        for round_data in rounds
        for slot in round_data.get("matches", [])
    )


def post_individual_match_result(match, webhook_url):
    if not webhook_url:
        message = "Configure MATCH_RESULTS_WEBHOOK in Streamlit secrets to send this result."
        match["discord_result_sent"] = False
        match["leaderboard_released"] = False
        match["discord_result_status"] = message
        return False, message

    content = match.get("discord_result_message") or format_match_result_message(match)
    match["discord_result_message"] = content
    success, message = post_to_discord(
        webhook_url,
        content,
        username="Miyo",
        avatar_url=st.session_state.get("match_results_avatar")
    )
    match["discord_result_sent"] = success
    match["leaderboard_released"] = success
    match["discord_result_status"] = message
    return success, message


def post_scheduled_match(match, webhook_url):
    if not webhook_url:
        return False, "Configure the match-results Discord webhook to post this result."
    messages = match.get("discord_messages")
    if not isinstance(messages, list) or not messages:
        messages = build_scheduled_match_messages(match)
        match["discord_messages"] = messages

    sent_count = min(max(int(match.get("discord_messages_sent", 0)), 0), len(messages))
    if sent_count:
        match["discord_result_sent"] = True
        match["leaderboard_released"] = True
    for index in range(sent_count, len(messages)):
        is_result = index == 0
        success, message = post_to_discord(
            webhook_url,
            messages[index],
            username="Miyo" if is_result else "chat",
            avatar_url=(
                st.session_state.get("match_results_avatar")
                if is_result else DEFAULT_CHAT_AVATAR
            )
        )
        if not success:
            match["discord_messages_sent"] = index
            prefix = "Match result" if is_result else "Hype/salt send"
            return False, f"{prefix} failed: {message}"
        match["discord_messages_sent"] = index + 1
        if is_result:
            match["discord_result_sent"] = True
            match["leaderboard_released"] = True

    return True, f"Posted the match result and {len(messages) - 1} hype/salt messages."


def build_match_history_df(matches):
    if not matches:
        return pd.DataFrame(columns=["Date", "Winner", "Arena", "Mission", "Participants", "Win Points", "Loss Points", "Notes"])
    df = pd.DataFrame(matches)
    df["Date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
    df["Winner"] = df["winner"]
    df["Participants"] = df["participants"].apply(lambda x: ", ".join(x) if isinstance(x, list) else str(x))
    # Keep compatibility with existing match records.
    if "map" in df.columns:
        df["Arena"] = df["map"].fillna("")
    else:
        df["Arena"] = ""
    # Support stored mission name on match records
    if "mission" in df.columns:
        df["Mission"] = df["mission"].fillna("")
    else:
        df["Mission"] = ""
    df["Win Points"] = df["win_points"]
    df["Loss Points"] = df["loss_points"]
    df["Notes"] = df.get("notes", "")
    return df[["Date", "Winner", "Arena", "Mission", "Participants", "Win Points", "Loss Points", "Notes"]]


def get_league_players():
    team_players = []
    teams = st.session_state.teams if "teams" in st.session_state else DEFAULT_TEAMS

    for team in teams:
        for name in team["players"]:
            profile = generate_player_profile(
                name,
                team=team["name"],
                points=team["points"],
                mech=get_player_mech(team, name),
                call_sign=get_player_call_sign(team, name)
            )
            if profile:
                team_players.append(profile)

    return sorted(team_players, key=lambda x: x["Rating"], reverse=True)


def get_rank_progress(rating):
    """Get progress to next rank."""
    current_rank = get_rank(rating)
    rank_list = list(RANKS.keys())
    current_idx = rank_list.index(current_rank)
    
    if current_idx == len(rank_list) - 1:
        return current_rank, 100, "Max rank achieved!"
    
    next_rank = rank_list[current_idx + 1]
    current_min = RANKS[current_rank]["min_rating"]
    next_min = RANKS[next_rank]["min_rating"]
    
    progress = ((rating - current_min) / (next_min - current_min)) * 100
    return next_rank, min(progress, 100), f"To {next_rank}"


def normalize_team_mech_values(teams):
    changed = False
    fallback_mech = MECHS[0] if MECHS else ""

    for team in teams:
        player_mechs = team.get("player_mechs", {})
        if isinstance(player_mechs, dict):
            for player_name, mech_name in list(player_mechs.items()):
                canonical = canonicalize_mech_name(mech_name)
                if canonical:
                    if mech_name != canonical:
                        player_mechs[player_name] = canonical
                        changed = True
                else:
                    player_mechs[player_name] = fallback_mech
                    changed = True

        npc_mechs = team.get("npc_mechs", [])
        if isinstance(npc_mechs, list):
            for i, npc in enumerate(npc_mechs):
                if isinstance(npc, dict):
                    npc_mech_name = npc.get("mech", "")
                    if npc_mech_name:
                        canonical_npc_mech = canonicalize_mech_name(npc_mech_name)
                        if canonical_npc_mech:
                            if npc_mech_name != canonical_npc_mech:
                                npc["mech"] = canonical_npc_mech
                                changed = True
                        else:
                            npc["mech"] = fallback_mech
                            changed = True
                elif isinstance(npc, str) and npc:
                    canonical_npc_mech = canonicalize_mech_name(npc)
                    npc_mechs[i] = canonical_npc_mech or fallback_mech
                    if npc_mechs[i] != npc:
                        changed = True

    return changed


def _to_int(value, default=0):
    try:
        return int(value)
    except Exception:
        return default


def _sanitize_team_for_restore(team, index):
    if not isinstance(team, dict):
        return None

    name = str(team.get("name", "")).strip() or f"Imported Team {index + 1}"
    points = _to_int(team.get("points", 0), 0)
    wins = _to_int(team.get("wins", 0), 0)
    losses = _to_int(team.get("losses", 0), 0)
    players = [normalize_player_name(str(p)) for p in team.get("players", []) if str(p).strip()]
    player_mechs_raw = team.get("player_mechs", {}) if isinstance(team.get("player_mechs", {}), dict) else {}
    player_mech_names_raw = team.get("player_mech_names", {}) if isinstance(team.get("player_mech_names", {}), dict) else {}
    player_callsigns_raw = team.get("player_callsigns", {}) if isinstance(team.get("player_callsigns", {}), dict) else {}
    fallback_mech = MECHS[0] if MECHS else ""

    player_mechs = {}
    player_mech_names = {}
    player_callsigns = {}
    for player in players:
        mech_value = player_mechs_raw.get(player, fallback_mech)
        player_mechs[player] = canonicalize_mech_name(mech_value) or fallback_mech
        player_mech_names[player] = str(player_mech_names_raw.get(player, "")).strip()
        player_callsigns[player] = str(player_callsigns_raw.get(player, ""))

    tier = team.get("tier")
    if tier not in RANKS:
        tier = get_rank(points)

    npc_mechs = team.get("npc_mechs", []) if isinstance(team.get("npc_mechs", []), list) else []
    avatar_url = str(team.get("avatar_url", ""))
    team_id = str(team.get("id", "")).strip() or f"team_{index + 1}"

    return {
        "id": team_id,
        "name": name,
        "tier": tier,
        "points": points,
        "wins": wins,
        "losses": losses,
        "created": team.get("created") or datetime.now().isoformat(),
        "players": players,
        "player_mechs": player_mechs,
        "player_mech_names": player_mech_names,
        "player_callsigns": player_callsigns,
        "npc_mechs": npc_mechs,
        "avatar_url": avatar_url,
    }


def restore_players_backup(payload):
    raw_teams = None
    player_images = None

    if isinstance(payload, list):
        raw_teams = payload
    elif isinstance(payload, dict):
        if isinstance(payload.get("teams"), list):
            raw_teams = payload.get("teams")
        elif isinstance(payload.get("players"), list):
            raw_teams = payload.get("players")
        if isinstance(payload.get("player_images"), dict):
            player_images = payload.get("player_images")

    if not isinstance(raw_teams, list):
        return False, "Players backup must be a JSON list of teams or an object with a 'teams' list."

    restored_teams = []
    for idx, team in enumerate(raw_teams):
        parsed_team = _sanitize_team_for_restore(team, idx)
        if parsed_team:
            restored_teams.append(parsed_team)

    if not restored_teams:
        return False, "No valid teams were found in the players backup file."

    st.session_state.teams = filter_deleted_teams(restored_teams)
    if normalize_team_mech_values(st.session_state.teams):
        pass
    if not save_teams_to_disk(st.session_state.teams):
        return False, "Teams were restored in memory but could not be written to disk."

    if isinstance(player_images, dict):
        st.session_state.player_images = {
            str(k): str(v).strip() for k, v in player_images.items() if str(k).strip()
        }
        if not save_player_images_to_disk(st.session_state.player_images):
            return False, "Teams were restored, but player images could not be written to disk."

    return True, f"Restored {len(restored_teams)} team(s) from players backup."


def _sanitize_match_for_restore(match, index):
    if not isinstance(match, dict):
        return None

    participants_raw = match.get("participants", [])
    participants = [str(name).strip() for name in participants_raw if str(name).strip()] if isinstance(participants_raw, list) else []
    winner = str(match.get("winner", "")).strip()

    updated_teams = match.get("updated_teams", [])
    if not isinstance(updated_teams, list):
        updated_teams = []

    return {
        "id": str(match.get("id", "")).strip() or f"match_{index + 1}",
        "date": match.get("date") or datetime.now().isoformat(),
        "participants": participants,
        "winner": winner,
        "map": str(match.get("map", "")),
        "mission": str(match.get("mission", "")),
        "win_points": _to_int(match.get("win_points", 20), 20),
        "loss_points": _to_int(match.get("loss_points", -10), -10),
        "notes": str(match.get("notes", "")),
        "updated_teams": updated_teams,
    }


def restore_matches_backup(payload):
    raw_matches = None

    if isinstance(payload, list):
        raw_matches = payload
    elif isinstance(payload, dict) and isinstance(payload.get("matches"), list):
        raw_matches = payload.get("matches")

    if not isinstance(raw_matches, list):
        return False, "Matches backup must be a JSON list or an object with a 'matches' list."

    restored_matches = []
    for idx, match in enumerate(raw_matches):
        parsed_match = _sanitize_match_for_restore(match, idx)
        if parsed_match:
            restored_matches.append(parsed_match)

    st.session_state.matches = restored_matches
    if not save_matches_to_disk(st.session_state.matches):
        return False, "Matches were restored in memory but could not be written to disk."

    return True, f"Restored {len(restored_matches)} match record(s)."


def parse_uploaded_json_file(uploaded_file):
    """Parse uploaded JSON with BOM/encoding tolerance and return (payload, error)."""
    if uploaded_file is None:
        return None, "No file provided."

    raw = uploaded_file.getvalue()
    if not raw:
        return None, "The uploaded file is empty."

    decode_attempts = ["utf-8-sig", "utf-8", "latin-1"]
    last_error = None
    for encoding in decode_attempts:
        try:
            text = raw.decode(encoding)
            text = text.lstrip("\ufeff").strip()
            if not text:
                return None, "The uploaded file has no JSON content."
            return json.loads(text), None
        except Exception as err:
            last_error = err

    return None, f"Invalid JSON ({last_error})"

if SUPABASE_DB_URL:
    try:
        ensure_supabase_table(SUPABASE_DB_URL)
    except PersistentStorageError as error:
        st.error(str(error))
        st.stop()

# Session state initialization
if (
    "teams" not in st.session_state
    or st.session_state.get("team_points_reset_revision") != TEAM_POINTS_RESET_REVISION
):
    disk_teams = load_teams_from_disk()
    st.session_state.teams = disk_teams if disk_teams else [dict(t) for t in DEFAULT_TEAMS]
    st.session_state.team_points_reset_revision = TEAM_POINTS_RESET_REVISION

filtered_teams = filter_deleted_teams(st.session_state.teams)
if len(filtered_teams) != len(st.session_state.teams):
    st.session_state.teams = filtered_teams
    save_teams_to_disk(st.session_state.teams)

if normalize_team_mech_values(st.session_state.teams):
    save_teams_to_disk(st.session_state.teams)

if "player_images" not in st.session_state:
    st.session_state.player_images = load_images_from_disk().get("players", {})

if "matches" not in st.session_state:
    st.session_state.matches = load_matches_from_disk()
if "maps" not in st.session_state:
    st.session_state.maps = load_maps_from_disk()
if "security_work" not in st.session_state:
    st.session_state.security_work = load_security_from_disk()
if "sponsorship_offers" not in st.session_state:
    st.session_state.sponsorship_offers = load_json_list(SPONSORSHIPS_FILE)
if "brands" not in st.session_state:
    st.session_state.brands = load_brands_from_disk()
if "arena_assignments" not in st.session_state:
    st.session_state.arena_assignments = load_json_dict(ARENA_ASSIGNMENTS_FILE)
if "season_state" not in st.session_state:
    st.session_state.season_state = load_json_dict(SEASON_STATE_FILE)
active_season_state = ensure_season_state(st.session_state.teams)
if "social_media" not in st.session_state:
    st.session_state.social_media = load_json_dict(SOCIAL_MEDIA_FILE)
if "team_challenges" not in st.session_state:
    st.session_state.team_challenges = load_json_list(TEAM_CHALLENGES_FILE)
if ensure_social_media_season(
    st.session_state.social_media,
    active_season_state.get("season_number", 1)
):
    save_social_media_data(st.session_state.social_media)

if not SUPABASE_DB_URL:
    st.warning(
        "Restart-safe storage is not configured. Progress is currently saved only "
        "to local files; set SUPABASE_DB_URL in Streamlit secrets to retain it "
        "across app restarts."
    )


def get_leaderboard_teams(teams, matches):
    leaderboard_teams = copy.deepcopy(teams)
    teams_by_name = {team.get("name"): team for team in leaderboard_teams}

    for match in matches:
        if match.get("leaderboard_released", True):
            continue

        updated_teams = {
            item.get("name"): item
            for item in match.get("updated_teams", [])
            if item.get("name")
        }
        team_results = match.get("team_results", {})
        points_awarded = match.get("points_awarded", {})
        participants = match.get("participants", [])
        for team_name in participants:
            team = teams_by_name.get(team_name)
            if not team:
                continue
            result = team_results.get(team_name) or updated_teams.get(team_name, {}).get("result")
            points = points_awarded.get(team_name)
            if points is None:
                points = updated_teams.get(team_name, {}).get("points_awarded")
            if points is None:
                points = (
                    match.get("win_points", 0) if result == "Win"
                    else match.get("draw_points", 0) if result == "Draw"
                    else match.get("loss_points", 0)
                )
            points = int(points)
            team["points"] = int(team.get("points", 0)) - points
            team["points_change"] = int(team.get("points_change", 0)) - points
            if result == "Win":
                team["wins"] = max(0, int(team.get("wins", 0)) - 1)
            elif result == "Loss":
                team["losses"] = max(0, int(team.get("losses", 0)) - 1)
            elif result == "Draw":
                team["draws"] = max(0, int(team.get("draws", 0)) - 1)

    pending_promotions = st.session_state.season_state.get("pending_promotion_results", {})
    if isinstance(pending_promotions, dict) and not pending_promotions.get("discord_result_sent"):
        previous_tiers = pending_promotions.get("previous_tiers", {})
        for team_name, previous_tier in previous_tiers.items():
            if team_name in teams_by_name:
                teams_by_name[team_name]["tier"] = previous_tier

    return leaderboard_teams


def team_leaderboard_details(team, position):
    points = int(team.get("points", 0))
    change = int(team.get("points_change", 0))
    change_class = "up" if change > 0 else "down" if change < 0 else "flat"
    change_text = f"+{change}" if change > 0 else str(change) if change < 0 else "0"
    logo_url = html.escape(get_avatar_url_for_team(team), quote=True)
    team_name = html.escape(str(team["name"]))
    medal_class = " team-medal-gold" if position == 1 else " team-medal-silver" if position == 2 else " team-medal-bronze" if position == 3 else ""
    top_three = " top-three" if position <= 3 else ""

    members = []
    for player in team.get("players", []):
        player_name = html.escape(str(player))
        mech = html.escape(get_player_mech(team, player) or "No mech assigned")
        mech_name = html.escape(get_player_mech_name(team, player))
        call_sign = html.escape(get_player_call_sign(team, player))
        call_sign_text = f'<span style="color:#91aebe"> — {call_sign}</span>' if call_sign else ""
        mech_detail = f"<strong>{mech_name}</strong> · {mech}" if mech_name else mech
        members.append(
            f'<div style="margin:8px 0"><strong>{player_name}</strong>{call_sign_text}'
            f'<div style="color:#a8c5d2;font-size:.82rem">{mech_detail}</div></div>'
        )

    team_notes = []
    if team.get("brand"):
        team_notes.append(f'<div><strong>Brand:</strong> {html.escape(str(team["brand"]))}</div>')
    if team.get("prototype_suit"):
        team_notes.append(
            f'<div><strong>Prototype suit:</strong> {html.escape(str(team["prototype_suit"]))}</div>'
        )
    if team.get("other_pilot_count"):
        team_notes.append(f'<div>{int(team["other_pilot_count"])} other pilots</div>')
    if team.get("description"):
        team_notes.append(
            f'<p style="margin:8px 0;color:#a8c5d2">{html.escape(str(team["description"]))}</p>'
        )
    team_notes_html = "".join(team_notes)

    wins = int(team.get("wins", 0))
    losses = int(team.get("losses", 0))
    total = wins + losses
    win_rate = f"{round((wins / total) * 100)}%" if total else "0%"

    history = sorted(team.get("season_history", []), key=lambda entry: int(entry.get("season", 0)), reverse=True)
    if history:
        history_rows = "".join(
            '<tr>'
            f'<td style="padding:6px 10px">Season {html.escape(str(entry.get("season", "?")))}</td>'
            f'<td style="padding:6px 10px">{html.escape(str(entry.get("league", "")))}</td>'
            f'<td style="padding:6px 10px">{int(entry.get("points", 0))}</td>'
            f'<td style="padding:6px 10px">{int(entry.get("wins", 0))}-{int(entry.get("losses", 0))}</td>'
            '</tr>'
            for entry in history
        )
        history_html = (
            '<table style="width:100%;border-collapse:collapse">'
            '<thead><tr><th style="text-align:left;padding:6px 10px">Season</th>'
            '<th style="text-align:left;padding:6px 10px">League</th>'
            '<th style="text-align:left;padding:6px 10px">Points</th>'
            '<th style="text-align:left;padding:6px 10px">W-L</th></tr></thead>'
            f'<tbody>{history_rows}</tbody></table>'
        )
    else:
        history_html = '<span style="color:#91aebe">No previous season records yet.</span>'

    return (
        '<details class="team-details">'
        '<summary>'
        f'<div class="team-ranking-row{top_three}{medal_class}">'
        f'<div class="team-rank">#{position}</div>'
        f'<img class="team-logo" src="{logo_url}" alt="{team_name} logo">'
        f'<div class="team-name">{team_name}</div>'
        f'<div class="team-points">{points:,} pts</div>'
        f'<div class="team-change {change_class}">{change_text} pts</div>'
        '</div>'
        '</summary>'
        '<div class="team-details-content">'
        '<div style="display:grid;grid-template-columns:2fr 1fr;gap:18px">'
        f'<div><strong style="display:block;margin-bottom:6px">Team Roster</strong><div style="columns:3">{''.join(members)}</div>{team_notes_html}</div>'
        f'<div><strong>Current Record</strong><div style="margin-top:8px">{wins} wins · {losses} losses · {win_rate} win rate</div></div>'
        '</div>'
        '<div style="margin-top:16px"><strong>Previous Seasons</strong><div style="margin-top:8px">' + history_html + '</div></div>'
        '</div>'
        '</details>'
    )


def get_brand_for_offer(offer):
    brand_id = str(offer.get("brand_id", ""))
    company = str(offer.get("company", "")).casefold()
    return next(
        (
            brand for brand in st.session_state.brands
            if (brand_id and str(brand.get("id", "")) == brand_id)
            or str(brand.get("name", "")).casefold() == company
        ),
        None
    )


def render_sponsorship_card(offer, *, pending=False):
    company = str(offer.get("company", "Unknown company"))
    brand = get_brand_for_offer(offer) or {}
    logo_url = html.escape(str(brand.get("logo_url", "")), quote=True)
    initials = "".join(word[0] for word in company.split()[:2]).upper() or "BR"
    if logo_url:
        logo = f'<img src="{logo_url}" alt="{html.escape(company, quote=True)} logo">'
    else:
        logo = html.escape(initials)
    status_text = (
        "Pending decision"
        if pending
        else "Active sponsorship" if sponsorship_is_active(offer) else "Expired sponsorship"
    )
    benefit = html.escape(str(offer.get("benefit", "No benefit details provided."))).replace("\n", "<br>")
    length = html.escape(str(offer.get("length", "Unspecified")))
    expiration = html.escape(sponsorship_expiration_label(offer))
    arena_id = str(offer.get("arena_id", ""))
    arena_details = (
        f"<br><strong>Arena access:</strong> {html.escape(get_arena_name(arena_id))}"
        if arena_id else ""
    )
    message = html.escape(str(offer.get("message", ""))).replace("\n", "<br>")
    message_details = (
        f"<br><strong>Message:</strong> {message}"
        if pending and message else ""
    )
    st.markdown(
        '<details class="brand-card-disclosure"><summary class="brand-card-heading">'
        f'<div class="brand-card-logo">{logo}</div>'
        '<div>'
        f'<div class="brand-card-name">{html.escape(company)}</div>'
        f'<div class="brand-card-status">{status_text}</div>'
        '</div></summary>'
        f'<div class="brand-card-details">{benefit}<br><strong>Length:</strong> {length}'
        f'<br><strong>Expires:</strong> {expiration}{arena_details}{message_details}</div>'
        '</details>',
        unsafe_allow_html=True
    )

    if pending:
        accept_col, reject_col = st.columns(2)
        if accept_col.button("Accept", key=f"accept_sponsorship_{offer['id']}"):
            if set_sponsorship_status(offer["id"], "accepted"):
                record_sponsorship_acceptance_notice(offer)
                st.rerun()
        if reject_col.button("Reject", key=f"reject_sponsorship_{offer['id']}"):
            if set_sponsorship_status(offer["id"], "rejected"):
                st.rerun()


def render_brand_management():
    st.header("Brand Management")
    brands = st.session_state.brands

    st.subheader("Add a Brand")
    with st.form("add_brand_form"):
        new_brand_name = st.text_input("Brand name", key="new_brand_name")
        new_brand_logo_upload = st.file_uploader(
            "Upload brand logo (optional)",
            type=["png", "jpg", "jpeg", "webp"],
            max_upload_size=15,
            key="new_brand_logo"
        )
        new_brand_description = st.text_area("Description", key="new_brand_description")
        add_brand = st.form_submit_button("Add Brand")

    if add_brand:
        if not new_brand_name.strip():
            st.error("Enter a brand name.")
        elif any(
            str(brand.get("name", "")).casefold() == new_brand_name.strip().casefold()
            for brand in brands
        ):
            st.error("A brand with that name already exists.")
        else:
            brand_id_base = re.sub(r"[^a-z0-9]+", "-", new_brand_name.strip().casefold()).strip("-") or "brand"
            brand_id = brand_id_base
            suffix = 2
            existing_ids = {str(brand.get("id", "")) for brand in brands}
            while brand_id in existing_ids:
                brand_id = f"{brand_id_base}-{suffix}"
                suffix += 1
            try:
                new_brand_logo = uploaded_image_to_data_uri(new_brand_logo_upload)
            except ValueError as err:
                st.error(str(err))
            else:
                updated_brands = [
                    *brands,
                    {
                        "id": brand_id,
                        "name": new_brand_name.strip(),
                        "logo_url": new_brand_logo or "",
                        "description": new_brand_description.strip()
                    }
                ]
                if save_brands_to_disk(updated_brands):
                    st.session_state.brands = updated_brands
                    st.success(f"Added {new_brand_name.strip()}.")

    st.markdown("---")
    st.subheader("Edit Brand")
    if not brands:
        st.info("No brands are configured yet.")
        return

    brand_by_id = {str(brand.get("id", "")): brand for brand in brands}
    selected_brand_id = st.selectbox(
        "Brand",
        list(brand_by_id),
        format_func=lambda brand_id: brand_by_id[brand_id].get("name", brand_id),
        key="brand_manager_selection"
    )
    selected_brand = brand_by_id[selected_brand_id]
    if selected_brand.get("logo_url"):
        st.image(selected_brand["logo_url"], width=120)
    with st.form(f"edit_brand_{selected_brand_id}"):
        edited_brand_name = st.text_input(
            "Brand name",
            value=selected_brand.get("name", ""),
            key=f"edit_brand_name_{selected_brand_id}"
        )
        edited_brand_logo_upload = st.file_uploader(
            "Upload a replacement logo (optional)",
            type=["png", "jpg", "jpeg", "webp"],
            max_upload_size=15,
            key=f"edit_brand_logo_{selected_brand_id}"
        )
        edited_brand_description = st.text_area(
            "Description",
            value=selected_brand.get("description", ""),
            key=f"edit_brand_description_{selected_brand_id}"
        )
        save_brand = st.form_submit_button("Save Brand")

    if save_brand:
        if not edited_brand_name.strip():
            st.error("Brand name cannot be blank.")
        elif any(
            str(brand.get("id", "")) != selected_brand_id
            and str(brand.get("name", "")).casefold() == edited_brand_name.strip().casefold()
            for brand in brands
        ):
            st.error("A different brand already uses that name.")
        else:
            updated_brands = copy.deepcopy(brands)
            edited_brand = next(
                brand for brand in updated_brands
                if str(brand.get("id", "")) == selected_brand_id
            )
            try:
                edited_logo_url = uploaded_image_to_data_uri(edited_brand_logo_upload)
            except ValueError as err:
                st.error(str(err))
            else:
                edited_brand["name"] = edited_brand_name.strip()
                if edited_logo_url:
                    edited_brand["logo_url"] = edited_logo_url
                edited_brand["description"] = edited_brand_description.strip()
                if save_brands_to_disk(updated_brands):
                    st.session_state.brands = updated_brands
                    show_save_confirmation(f"Saved {edited_brand_name.strip()}.")
                    st.rerun()

    st.markdown("---")
    st.subheader("Brand Catalog")
    for brand in st.session_state.brands:
        with st.container(border=True):
            st.markdown(
                f"**{html.escape(str(brand.get('name', 'Unnamed brand')))}**"
                + (
                    f"<br>{html.escape(str(brand.get('description', '')))}"
                    if brand.get("description") else ""
                ),
                unsafe_allow_html=True
            )
            if brand.get("logo_url"):
                st.image(brand["logo_url"], width=120)


def render_arena_details(arena):
    if arena.get("image_url"):
        st.image(arena["image_url"], caption="Arena", use_container_width=True)
    if arena.get("description"):
        st.write(arena["description"])
    if arena.get("environment"):
        st.markdown(f"**Environment:** {arena['environment']}")
    if arena.get("objectives"):
        st.markdown("**Mission objectives**")
        for objective in arena["objectives"]:
            st.write(f"• {objective}")
    if arena.get("special_reaction"):
        st.markdown(f"**Special reaction:** {arena['special_reaction']}")
    if arena.get("deployment_image_url"):
        st.image(arena["deployment_image_url"], caption="Deployment plan", use_container_width=True)


def build_social_media_growth_chart(profile, season_number):
    chart_events = []
    for item in profile["activity"]:
        if int(item.get("season_number", 0) or 0) != int(season_number):
            continue
        event_date = pd.to_datetime(item.get("date", ""), errors="coerce")
        if pd.isna(event_date):
            continue
        if item.get("type") in ("content", "manual_adjustment"):
            growth = item.get("growth", {})
        else:
            growth = {
                service: item.get("services", {}).get(service, {}).get("added", 0)
                for service in SOCIAL_MEDIA_SERVICES
            }
        chart_events.append({
            "Date": event_date.normalize(),
            **{
                service: int(growth.get(service, 0) or 0)
                for service in SOCIAL_MEDIA_SERVICES
            }
        })

    if not chart_events:
        return None

    growth_chart = (
        pd.DataFrame(chart_events)
        .groupby("Date")[list(SOCIAL_MEDIA_SERVICES)]
        .sum()
        .sort_index()
        .cumsum()
    )
    growth_chart.loc[growth_chart.index.min() - pd.Timedelta(days=1)] = 0
    return growth_chart.sort_index()


def render_social_media_following(account, key_prefix):
    social_data = st.session_state.social_media
    season_number = ensure_season_state(st.session_state.teams).get("season_number", 1)
    profile = ensure_social_media_profile(
        social_data,
        account["username"],
        account.get("pilot", account["username"]),
        season_number
    )
    st.subheader("Social Media Following")
    st.caption(f"Season {season_number}")
    service_columns = st.columns(3)
    for column, service in zip(service_columns, SOCIAL_MEDIA_SERVICES):
        with column:
            if st.button(
                f"{service} · {profile['following'][service]:,}",
                key=f"{key_prefix}_social_{service.casefold().replace(' ', '_')}",
                use_container_width=True
            ):
                st.session_state[f"{key_prefix}_selected_social_service"] = service

    selected_service = st.session_state.get(f"{key_prefix}_selected_social_service")
    if selected_service in SOCIAL_MEDIA_SERVICES:
        st.caption(f"Cumulative {selected_service} follower growth this season")
        growth_chart = build_social_media_growth_chart(profile, season_number)
        if growth_chart is not None:
            st.line_chart(growth_chart[[selected_service]], height=220, y_label="Followers gained")
        else:
            st.info(f"No {selected_service} growth has been recorded this season yet.")
        st.metric(
            f"{selected_service} growth this season",
            f"{profile['season_growth'][selected_service]:+,}"
        )
        service_activity = []
        for item in reversed(profile["activity"]):
            if int(item.get("season_number", 0) or 0) != int(season_number):
                continue
            if item.get("type") in ("content", "manual_adjustment"):
                growth = item.get("growth", {}).get(selected_service, 0)
            else:
                growth = item.get("services", {}).get(selected_service, {}).get("added", 0)
            if growth:
                service_activity.append({
                    "Date": item.get("date", "")[:16].replace("T", " "),
                    "Content": item.get("content", "Match win"),
                    "Followers": f"{int(growth):+,}"
                })
        if service_activity:
            st.dataframe(pd.DataFrame(service_activity[:5]), use_container_width=True, hide_index=True)


def render_pilot_profile(current_account, show_divider=False):
    pilot_name = current_account.get("pilot", "")
    roster_name = current_account.get("roster_name", pilot_name)
    team_name = current_account.get("team", "")
    pilot_team = next(
        (team for team in st.session_state.teams if team.get("name", "").casefold() == team_name.casefold()),
        None
    )
    team_roster_name = next(
        (name for name in pilot_team.get("players", []) if name.casefold() == roster_name.casefold()),
        None
    ) if pilot_team else None

    st.header("Pilot Dossier")
    if show_divider:
        render_sutra_tab_divider("my-stats")
    if not pilot_team:
        st.error(f"Could not find team '{team_name}' in the team roster.")
        return
    if not team_roster_name:
        st.error(f"Could not find pilot '{roster_name}' on {pilot_team['name']}'s roster.")
        return

    mech = get_player_mech(pilot_team, team_roster_name) or "Unassigned"
    mech_name = get_player_mech_name(pilot_team, team_roster_name) or mech
    call_sign = get_player_call_sign(pilot_team, team_roster_name) or "No call sign"
    portrait_url = html.escape(get_avatar_url_for_player(team_roster_name), quote=True)
    team_logo_url = html.escape(get_avatar_url_for_team(pilot_team), quote=True)
    st.markdown(
        '<section class="pilot-hero">'
        '<div class="pilot-portrait-stack">'
        f'<div class="pilot-portrait-frame"><img src="{portrait_url}" alt="{html.escape(pilot_name, quote=True)} portrait"></div>'
        f'<div class="pilot-team-logo-badge" title="{html.escape(pilot_team["name"], quote=True)}">'
        f'<img src="{team_logo_url}" alt="{html.escape(pilot_team["name"], quote=True)} team logo">'
        '</div></div>'
        '<div class="pilot-hero-identity">'
        f'<p class="pilot-hero-intro">{html.escape(pilot_name)}</p>'
        f'<h1 class="pilot-hero-mech">{html.escape(mech_name)}</h1>'
        '<div class="pilot-hero-meta">'
        f'<span><strong>Callsign</strong>{html.escape(call_sign)}</span>'
        f'<span><strong>Team</strong>{html.escape(pilot_team["name"])}</span>'
        f'<span><strong>Mech</strong>{html.escape(mech)}</span>'
        f'<span><strong>Home Arena</strong>{html.escape(get_arena_name(pilot_team.get("home_arena_id")) if pilot_team.get("home_arena_id") else "Not assigned")}</span>'
        '</div></div></section>',
        unsafe_allow_html=True
    )

    season_state = ensure_season_state(st.session_state.teams)
    remaining = season_state["remaining"].get(str(pilot_team["id"]), {})
    left_col, dashboard_col = st.columns([1, 3])

    with left_col:
        st.subheader("Season Standing")
        st.metric("Points", f"{int(pilot_team.get('points', 0)):,}")
        st.metric("Wins", int(pilot_team.get("wins", 0)))
        st.metric("Losses", int(pilot_team.get("losses", 0)))
        total_matches = int(remaining.get("matches", MATCHES_PER_SEASON))
        total_sprints = int(remaining.get("sprints", SEASON_LEGS * SPRINTS_PER_LEG))
        total_legs = int(remaining.get("legs", SEASON_LEGS))
        dials = [
            ("Matches left", total_matches, MATCHES_PER_SEASON),
            ("Sprints left", total_sprints, SEASON_LEGS * SPRINTS_PER_LEG),
            ("Legs left", total_legs, SEASON_LEGS)
        ]
        dial_markup = []
        for label, count, maximum in dials:
            percentage = round(max(0, min(count, maximum)) / maximum * 100) if maximum else 0
            dial_markup.append(
                f'<div class="pilot-dial"><div class="pilot-dial-ring" style="--dial-progress:{percentage * 3.6}deg">'
                f'<div class="pilot-dial-value">{percentage}%</div></div>{html.escape(label)}'
                f'<strong>{count}/{maximum}</strong></div>'
            )
        st.markdown(f'<div class="pilot-dials">{"".join(dial_markup)}</div>', unsafe_allow_html=True)

    with dashboard_col:
        top_row = st.columns(2)
        account_key = current_account["username"].casefold()
        pilot_offers = [
            offer for offer in st.session_state.sponsorship_offers
            if str(offer.get("recipient", "")).casefold() == account_key
        ]
        with top_row[0]:
            with st.container(border=True):
                st.subheader("Sponsorships")
                accepted_offers = [offer for offer in pilot_offers if offer.get("status") == "accepted"]
                if accepted_offers:
                    for offer in accepted_offers:
                        render_sponsorship_card(offer)
                else:
                    st.caption("No active sponsorships.")
        with top_row[1]:
            with st.container(border=True):
                st.subheader("Offers & Deals")
                pending_offers = [offer for offer in pilot_offers if offer.get("status") == "pending"]
                if pending_offers:
                    for offer in pending_offers:
                        render_sponsorship_card(offer, pending=True)
                else:
                    st.caption("No pending offers.")
                rejected_offers = [offer for offer in pilot_offers if offer.get("status") == "rejected"]
                if rejected_offers:
                    with st.expander("Declined offers"):
                        for offer in rejected_offers:
                            st.write(f"{offer.get('company', 'Unknown company')} · {offer.get('length', 'Unspecified')}")

        middle_row = st.columns(2)
        with middle_row[0]:
            with st.container(border=True):
                st.subheader("Arenas")
                assigned_ids = {
                    str(arena_id)
                    for arena_id in st.session_state.arena_assignments.get(account_key, [])
                }
                assigned_ids.update(
                    get_pilot_sponsorship_arena_ids(account_key, pilot_team)
                )
                assigned_arenas = [
                    arena for arena in st.session_state.maps
                    if str(arena.get("id", "")) in assigned_ids
                ]
                if assigned_arenas:
                    for arena in assigned_arenas:
                        with st.expander(f"{arena.get('name', 'Unnamed arena')} · View arena details"):
                            render_arena_details(arena)
                else:
                    st.caption("No arenas assigned.")
        with middle_row[1]:
            with st.container(border=True):
                render_social_media_following(current_account, "pilot")

        bottom_row = st.columns(2)
        with bottom_row[0]:
            with st.container(border=True):
                st.subheader("Season Record")
                wins = int(pilot_team.get("wins", 0))
                draws = int(pilot_team.get("draws", 0))
                losses = int(pilot_team.get("losses", 0))
                st.write(f"**{wins} W · {draws} D · {losses} L**")
                team_matches = get_team_matches(pilot_team["name"])
                if team_matches:
                    st.dataframe(build_match_history_df(team_matches), use_container_width=True, hide_index=True)
                else:
                    st.caption("No resolved matches this season.")

                st.markdown("**Upcoming Matches**")
                for leg in season_state.get("legs", []):
                    leg_number = int(leg.get("number", 0))
                    active_matches = [
                        item for item in leg.get("suvara_matches", [])
                        if not item.get("waived")
                    ]
                    opponents = [item.get("opponent") for item in active_matches if item.get("opponent")]
                    with st.expander(f"Leg {leg_number} · Opponents"):
                        if opponents:
                            for opponent in opponents:
                                st.write(opponent)
                        else:
                            st.caption("This leg has not been planned yet.")

                    for sprint in (1, 2):
                        sprint_slots = [
                            item for item in active_matches if int(item.get("sprint", 0)) == sprint
                        ]
                        if not sprint_slots:
                            continue
                        with st.expander(f"Leg {leg_number} · Sprint {sprint} schedule"):
                            sprint_table = pd.DataFrame([{
                                "Match": item["number"],
                                "Opponent": item.get("opponent") or "Not planned",
                                "Arena": get_arena_name(item.get("arena_id")) if item.get("arena_id") else "Not assigned",
                                "Status": "Resolved" if item.get("resolved") else "Upcoming"
                            } for item in sprint_slots])
                            st.dataframe(sprint_table, use_container_width=True, hide_index=True)
                            for item in sprint_slots:
                                if not item.get("opponent"):
                                    continue
                                title = f"Match {item['number']} vs {item['opponent']}"
                                with st.expander(title):
                                    match_arena = next(
                                        (arena for arena in st.session_state.maps if arena.get("id") == item.get("arena_id")),
                                        None
                                    )
                                    st.write(f"**Arena:** {match_arena.get('name') if match_arena else 'Not assigned'}")
                                    if match_arena:
                                        render_arena_details(match_arena)
                                    enemy = get_team_by_name(item["opponent"])
                                    if enemy:
                                        st.markdown("**Enemy Fighters**")
                                        for enemy_pilot in enemy.get("players", []):
                                            enemy_callsign = get_player_call_sign(enemy, enemy_pilot)
                                            enemy_mech = get_player_mech(enemy, enemy_pilot) or "Mech unassigned"
                                            enemy_mech_name = get_player_mech_name(enemy, enemy_pilot)
                                            suffix = f" · {enemy_callsign}" if enemy_callsign else ""
                                            mech_detail = f"{enemy_mech_name} ({enemy_mech})" if enemy_mech_name else enemy_mech
                                            st.write(f"{enemy_pilot}{suffix} — {mech_detail}")

        with bottom_row[1]:
            with st.container(border=True):
                st.subheader("Security Work History")
                dashboard_security = [
                    entry for entry in st.session_state.security_work
                    if pilot_team["name"] in entry.get("teams", [])
                    or team_roster_name in entry.get("pilots", [])
                    or pilot_name in entry.get("pilots", [])
                ]
                dashboard_security.sort(key=lambda entry: entry.get("date", ""), reverse=True)
                if dashboard_security:
                    for entry in dashboard_security:
                        mission = entry.get("mission", "Untitled operation")
                        date = entry.get("date", "")
                        with st.expander(f"{mission} · {date[:10] if date else 'Undated'}"):
                            if entry.get("description"):
                                st.write(entry["description"])
                            if entry.get("work"):
                                st.write(entry["work"])
                            st.caption(
                                f"Team points: {entry.get('team_points', 0)} · "
                                f"Pilot points: {entry.get('pilot_points', 0)}"
                            )
                            adjustment = entry.get("season_adjustment")
                            if adjustment:
                                st.caption(
                                    f"Season capacity removed: {adjustment['matches_removed']} matches, "
                                    f"{adjustment['sprints_removed']} sprints, "
                                    f"{adjustment['legs_removed']} legs · "
                                    f"+{adjustment['points_awarded']} points"
                                )
                else:
                    st.caption("No security work recorded.")


def render_team_challenge_actions(challenge, accounts, *, team=None, admin=False):
    challenge_id = str(challenge.get("id", ""))
    action_prefix = "admin" if admin else f"player_{team.get('id', '')}"
    if challenge.get("status") == "accepted" and (
        admin or (team and team.get("name") == challenge.get("to_team_name"))
    ):
        st.markdown("**Choose the match slot**")
        available_slots = get_available_team_match_slots(
            challenge,
            st.session_state.season_state,
            st.session_state.matches,
            st.session_state.team_challenges
        )
        if not available_slots:
            st.info("There are no shared free match slots left for these teams.")
        else:
            slot_by_key = {
                f"{slot['leg']}:{slot['sprint']}:{slot['match']}": slot
                for slot in available_slots
            }
            with st.form(f"{action_prefix}_challenge_slot_{challenge_id}"):
                selected_slot_key = st.selectbox(
                    "Leg · Sprint · Match",
                    list(slot_by_key),
                    format_func=lambda key: (
                        f"Leg {slot_by_key[key]['leg']} · "
                        f"Sprint {slot_by_key[key]['sprint']} · "
                        f"Match {slot_by_key[key]['match']}"
                    )
                )
                assign_slot = st.form_submit_button("Reserve match slot")
            if assign_slot:
                success, message = assign_team_challenge_slot(
                    challenge_id,
                    slot_by_key[selected_slot_key],
                    challenge["to_team_name"]
                )
                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)
    elif challenge.get("status") == "awaiting_toss" and (
        admin or (
            team
            and team.get("name") == challenge.get("coin_caller_team_name")
        )
    ):
        caller = challenge.get("coin_caller_team_name", "")
        st.markdown(f"**{caller} calls the coin toss**")
        call = st.radio(
            "Call",
            ["Heads", "Tails"],
            horizontal=True,
            key=f"{action_prefix}_coin_call_{challenge_id}"
        )
        if st.button(
            "Flip coin",
            key=f"{action_prefix}_flip_coin_{challenge_id}"
        ):
            success, message = flip_team_challenge_coin(challenge_id, caller, call)
            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)
    elif challenge.get("status") == "arena_selection" and (
        admin or (
            team
            and team.get("name") == challenge.get("arena_picker_team_name")
        )
    ):
        st.caption(
            f"The coin landed {challenge.get('coin_result', 'unknown')}; "
            f"{challenge.get('arena_picker_team_name', 'The winner')} chooses the arena."
        )
        accessible_ids = get_team_challenge_accessible_arena_ids(
            challenge,
            accounts
        )
        accessible_arenas = [
            arena for arena in st.session_state.maps
            if str(arena.get("id", "")) in accessible_ids and arena.get("name")
        ]
        st.markdown(
            f"**{challenge.get('arena_picker_team_name', 'The winning team')} chooses the arena**"
        )
        if not accessible_arenas:
            st.error("Neither team has an arena available for this match.")
        else:
            arena_by_id = {str(arena["id"]): arena for arena in accessible_arenas}
            with st.form(f"{action_prefix}_challenge_arena_{challenge_id}"):
                selected_arena_id = st.selectbox(
                    "Available arenas",
                    list(arena_by_id),
                    format_func=lambda arena_id: arena_by_id[arena_id]["name"]
                )
                choose_arena = st.form_submit_button("Set match arena")
            if choose_arena:
                success, message = select_team_challenge_arena(
                    challenge_id,
                    selected_arena_id,
                    accounts
                )
                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)
    elif challenge.get("status") == "arena_selection":
        st.caption(
            f"The coin landed {challenge.get('coin_result', 'unknown')}; "
            f"{challenge.get('arena_picker_team_name', 'The winner')} chooses the arena."
        )
    elif challenge.get("status") == "scheduled":
        st.caption(
            f"Leg {challenge.get('leg')} · Sprint {challenge.get('sprint')} · "
            f"Match {challenge.get('match')} · {challenge.get('arena_name', 'Arena not set')}"
        )


def render_team_challenge_vote_buttons(challenge, username, accounts, key_prefix):
    vote_summary = get_team_challenge_vote_summary(challenge, accounts)
    if username not in vote_summary["eligible"]:
        st.info("Only the designated player accounts can vote on this request.")
        return

    vote_columns = st.columns(2)
    for column, vote, label in (
        (vote_columns[0], "accept", "Vote yes"),
        (vote_columns[1], "reject", "Vote no")
    ):
        if column.button(
            label,
            key=f"{key_prefix}_{vote}_{challenge['id']}_{username}"
        ):
            success, message = cast_team_challenge_vote(
                challenge["id"],
                username,
                vote,
                accounts
            )
            if success:
                st.rerun()
            else:
                st.error(message)
    current_vote = challenge.get("votes", {}).get(username)
    if current_vote in {"accept", "reject"}:
        st.caption(f"Your current vote: {current_vote.title()}")


def render_team_profile(current_account, accounts):
    team_name = str(current_account.get("team", "")).strip()
    team = next(
        (
            item for item in st.session_state.teams
            if item.get("name", "").casefold() == team_name.casefold()
        ),
        None
    )
    st.header("Team")
    render_sutra_tab_divider("my-stats")
    if not team:
        st.error(f"Could not find team '{team_name}' in the team roster.")
        return

    logo_url = html.escape(get_avatar_url_for_team(team), quote=True)
    st.markdown(
        '<section class="pilot-hero">'
        '<div class="pilot-portrait-stack">'
        f'<div class="pilot-portrait-frame"><img src="{logo_url}" alt="{html.escape(team["name"], quote=True)} logo"></div>'
        '</div><div class="pilot-hero-identity">'
        '<p class="pilot-hero-intro">Team dossier</p>'
        f'<h1 class="pilot-hero-mech">{html.escape(team["name"])}</h1>'
        '<div class="pilot-hero-meta">'
        f'<span><strong>League</strong>{html.escape(str(team.get("tier", "Unranked")))}</span>'
        f'<span><strong>Home Arena</strong>{html.escape(get_arena_name(team.get("home_arena_id")) if team.get("home_arena_id") else "Not assigned")}</span>'
        '</div></div></section>',
        unsafe_allow_html=True
    )
    if team.get("is_trending"):
        rank = team.get("trending_rank")
        st.success(f"Trending #{int(rank)}" if rank else "Trending")

    season_state = ensure_season_state(st.session_state.teams)
    remaining = season_state.get("remaining", {}).get(str(team.get("id", "")), {})
    stat_columns = st.columns(6)
    stat_columns[0].metric("Points", f"{int(team.get('points', 0)):,}")
    stat_columns[1].metric("Wins", int(team.get("wins", 0)))
    stat_columns[2].metric("Draws", int(team.get("draws", 0)))
    stat_columns[3].metric("Losses", int(team.get("losses", 0)))
    stat_columns[4].metric(
        "Matches left",
        int(remaining.get("matches", MATCHES_PER_SEASON))
    )
    stat_columns[5].metric(
        "Sprints / legs left",
        f"{int(remaining.get('sprints', SEASON_LEGS * SPRINTS_PER_LEG))} / "
        f"{int(remaining.get('legs', SEASON_LEGS))}"
    )

    st.subheader("Team Social Media")
    social_totals = get_team_social_totals(
        team,
        accounts,
        st.session_state.social_media
    )
    social_columns = st.columns(len(SOCIAL_MEDIA_SERVICES))
    for column, service in zip(social_columns, SOCIAL_MEDIA_SERVICES):
        column.metric(service, f"{social_totals[service]:,}")

    st.subheader("Team Sponsorships")
    team_sponsorships = sorted(
        get_team_sponsorships(team, st.session_state.sponsorship_offers),
        key=lambda offer: offer.get("sent_at", ""),
        reverse=True
    )
    if team_sponsorships:
        for offer in team_sponsorships:
            with st.container(border=True):
                st.markdown(f"**{html.escape(str(offer.get('company', 'Sponsor')))}**")
                st.caption(str(offer.get("status", "pending")).replace("_", " ").title())
                st.write(offer.get("benefit", ""))
                st.caption(
                    f"Length: {offer.get('length', 'Unspecified')} · "
                    f"Expires: {sponsorship_expiration_label(offer)}"
                )
                if offer.get("arena_id"):
                    st.caption(f"Arena access: {get_arena_name(offer['arena_id'])}")
    else:
        st.caption("No team sponsorships yet.")

    st.subheader("Match Invites / Challenges")
    same_league_teams = sorted(
        [
            item["name"] for item in st.session_state.teams
            if item.get("tier") == team.get("tier")
            and str(item.get("id", "")) != str(team.get("id", ""))
        ],
        key=str.casefold
    )
    if same_league_teams:
        with st.form(f"send_team_challenge_{team['id']}"):
            target_name = st.selectbox(
                "Challenge a team in your league",
                same_league_teams
            )
            send_request = st.form_submit_button("Send match request")
        if send_request:
            target = next(item for item in st.session_state.teams if item["name"] == target_name)
            challenge, error = create_team_challenge(
                team,
                target,
                current_account.get("username", "")
            )
            if error:
                st.error(error)
            else:
                challenges = [*st.session_state.team_challenges, challenge]
                if not save_team_challenges(challenges):
                    st.error("The match request could not be saved.")
                else:
                    st.session_state.team_challenges = challenges
                    posted, message = send_team_challenge_notification(challenge)
                    st.session_state["team_challenge_notice"] = (
                        ("success", "Match request sent.")
                        if posted else ("warning", f"Match request saved. {message}")
                    )
                    st.rerun()
    else:
        st.info("There are no other teams in your league yet.")

    incoming = [
        item for item in st.session_state.team_challenges
        if str(item.get("to_team_id", "")) == str(team.get("id", ""))
        and item.get("status") == "pending"
    ]
    account_key = str(current_account.get("username", "")).strip().casefold()
    st.markdown("**Incoming requests · cast your team vote**")
    if not incoming:
        st.caption("No pending requests from other teams.")
    else:
        for challenge in sorted(incoming, key=lambda item: item.get("created_at", "")):
            with st.container(border=True):
                st.markdown(
                    f"**{html.escape(challenge.get('from_team_name', 'Unknown team'))}** "
                    f"wants to fight your team"
                )
                vote_summary = get_team_challenge_vote_summary(challenge, accounts)
                if vote_summary["required"]:
                    st.caption(
                        f"Votes · Yes: {vote_summary['accept']} · "
                        f"No: {vote_summary['reject']} · "
                        f"Ballots: {vote_summary['submitted']}/{vote_summary['required']}"
                    )
                else:
                    st.caption("No player ballots are configured for this team.")
                render_team_challenge_vote_buttons(
                    challenge,
                    account_key,
                    accounts,
                    "incoming_vote"
                )

    team_challenges = [
        item for item in st.session_state.team_challenges
        if str(item.get("from_team_id", "")) == str(team.get("id", ""))
        or str(item.get("to_team_id", "")) == str(team.get("id", ""))
    ]
    st.markdown("**Requests sent**")
    sent_requests = [
        item for item in team_challenges
        if str(item.get("from_team_id", "")) == str(team.get("id", ""))
    ]
    if sent_requests:
        for challenge in sorted(sent_requests, key=lambda item: item.get("created_at", ""), reverse=True):
            with st.container(border=True):
                st.write(
                    f"{challenge.get('to_team_name', 'Unknown team')} · "
                    f"{challenge.get('status', 'pending').replace('_', ' ').title()}"
                )
                if challenge.get("status") == "pending":
                    vote_summary = get_team_challenge_vote_summary(
                        challenge,
                        accounts
                    )
                    if vote_summary["required"]:
                        st.caption(
                            f"Votes · Yes: {vote_summary['accept']} · "
                            f"No: {vote_summary['reject']} · "
                            f"Ballots: {vote_summary['submitted']}/{vote_summary['required']}"
                        )
                    else:
                        st.caption("Awaiting the challenged team's response.")
                    if account_key in vote_summary["eligible"]:
                        render_team_challenge_vote_buttons(
                            challenge,
                            account_key,
                            accounts,
                            "sent_vote"
                        )
    else:
        st.caption("You have not sent any match requests.")

    active_challenges = [
        item for item in team_challenges
        if item.get("status") in {
            "accepted", "awaiting_toss", "arena_selection", "scheduled"
        }
    ]
    if active_challenges:
        st.markdown("**Accepted and scheduled matches**")
        for challenge in sorted(active_challenges, key=lambda item: item.get("created_at", "")):
            with st.container(border=True):
                st.markdown(
                    f"**{html.escape(challenge['from_team_name'])} vs "
                    f"{html.escape(challenge['to_team_name'])}**"
                )
                st.caption(challenge["status"].replace("_", " ").title())
                render_team_challenge_actions(
                    challenge,
                    accounts,
                    team=team
                )

    if notice := st.session_state.pop("team_challenge_notice", None):
        level, message = notice
        if level == "success":
            st.success(message)
        else:
            st.warning(message)


def render_team_management(accounts):
    st.header("Team Management")
    st.caption(
        "Manage team profiles, sponsorships, challenge requests, arenas, and match results."
    )
    if DEFAULT_MATCH_REQUESTS_WEBHOOK:
        st.caption(
            "New match requests notify Discord through MATCH_REQUESTS_WEBHOOK as Sister "
            "with the Sister avatar."
        )
    else:
        st.warning("Set MATCH_REQUESTS_WEBHOOK in Streamlit secrets to notify the match-request channel.")

    teams = st.session_state.teams
    if not teams:
        st.info("There are no teams to manage yet.")
        return
    team_by_name = {team["name"]: team for team in teams}
    st.subheader("Trending Status")
    selected_trend_team = st.selectbox(
        "Team",
        list(team_by_name),
        key="team_trending_selection"
    )
    selected_team = team_by_name[selected_trend_team]
    with st.form(f"team_trending_form_{selected_team['id']}"):
        is_trending = st.checkbox(
            "Show this team as trending",
            value=bool(selected_team.get("is_trending", False))
        )
        trending_rank = st.number_input(
            "Trending rank",
            min_value=1,
            value=max(1, int(selected_team.get("trending_rank", 1) or 1)),
            step=1,
            disabled=not is_trending
        )
        save_trending = st.form_submit_button("Save trending status")
    if save_trending:
        updated_teams = copy.deepcopy(teams)
        updated_team = next(item for item in updated_teams if item["id"] == selected_team["id"])
        updated_team["is_trending"] = bool(is_trending)
        updated_team["trending_rank"] = int(trending_rank) if is_trending else 0
        if save_teams_to_disk(updated_teams):
            st.session_state.teams = updated_teams
            show_save_confirmation(f"Saved trending status for {selected_team['name']}.")
            st.rerun()
        else:
            st.error("Trending status could not be saved.")

    st.markdown("---")
    st.subheader("Team Sponsorships")
    st.caption("Team-wide offers apply to the whole roster, including NPC teams.")
    with st.form("create_team_sponsorship"):
        sponsor_team_name = st.selectbox("Team receiving the sponsorship", list(team_by_name))
        sponsor_company = st.text_input("Sponsor")
        sponsor_benefit = st.text_area("Benefit")
        sponsor_length = st.text_input("Length")
        sponsor_expires_on = st.date_input(
            "Expires on",
            value=datetime.now().date() + timedelta(days=30),
            min_value=datetime.now().date(),
            key="team_sponsorship_expiration"
        )
        team_sponsorship_arenas = {
            "No arena access": "",
            **{
                str(arena.get("name", f"Unnamed arena {index + 1}")): str(arena.get("id", ""))
                for index, arena in enumerate(st.session_state.maps)
                if arena.get("id") and arena.get("name")
            }
        }
        sponsor_arena_name = st.selectbox(
            "Arena included (optional)",
            list(team_sponsorship_arenas),
            key="team_sponsorship_arena"
        )
        create_sponsorship = st.form_submit_button("Create team sponsorship")
    if create_sponsorship:
        if not sponsor_company.strip() or not sponsor_benefit.strip() or not sponsor_length.strip():
            st.error("Sponsor, benefit, and length are required.")
        else:
            sponsor_team = team_by_name[sponsor_team_name]
            new_offer = {
                "id": f"team_sponsorship_{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                "recipient_type": "team",
                "team_id": str(sponsor_team["id"]),
                "team_name": sponsor_team["name"],
                "company": sponsor_company.strip(),
                "benefit": sponsor_benefit.strip(),
                "length": sponsor_length.strip(),
                "expires_on": sponsor_expires_on.isoformat(),
                "arena_id": team_sponsorship_arenas[sponsor_arena_name],
                "status": "pending",
                "sent_at": datetime.now().isoformat()
            }
            updated_offers = [*st.session_state.sponsorship_offers, new_offer]
            if save_management_data(SPONSORSHIPS_FILE, updated_offers, "team sponsorships"):
                st.session_state.sponsorship_offers = updated_offers
                st.success(f"Created a team sponsorship for {sponsor_team_name}.")
                st.rerun()

    team_sponsorships = [
        offer for offer in st.session_state.sponsorship_offers
        if offer.get("recipient_type") == "team"
    ]
    if team_sponsorships:
        sponsorship_by_id = {
            str(offer.get("id", "")): offer
            for offer in team_sponsorships
            if offer.get("id")
        }
        selected_sponsorship_id = st.selectbox(
            "Team sponsorship to update",
            list(sponsorship_by_id),
            format_func=lambda offer_id: (
                f"{sponsorship_by_id[offer_id].get('team_name', 'Team')} · "
                f"{sponsorship_by_id[offer_id].get('company', 'Sponsor')} · "
                f"{sponsorship_by_id[offer_id].get('status', 'pending').title()}"
            ),
            key="team_sponsorship_status_selection"
        )
        selected_sponsorship = sponsorship_by_id[selected_sponsorship_id]
        sponsorship_status = st.selectbox(
            "Set team sponsorship status",
            ["pending", "accepted", "rejected"],
            index=["pending", "accepted", "rejected"].index(
                selected_sponsorship.get("status", "pending")
                if selected_sponsorship.get("status") in {"pending", "accepted", "rejected"}
                else "pending"
            ),
            key=f"team_sponsorship_status_{selected_sponsorship_id}"
        )
        if st.button(
            "Save team sponsorship status",
            key=f"save_team_sponsorship_status_{selected_sponsorship_id}"
        ):
            updated_offers = copy.deepcopy(st.session_state.sponsorship_offers)
            offer = next(
                item for item in updated_offers
                if str(item.get("id", "")) == selected_sponsorship_id
            )
            previous_status = offer.get("status")
            offer["status"] = sponsorship_status
            offer["responded_at"] = datetime.now().isoformat()
            if save_management_data(SPONSORSHIPS_FILE, updated_offers, "team sponsorships"):
                st.session_state.sponsorship_offers = updated_offers
                show_save_confirmation("Saved team sponsorship status.")
                if sponsorship_status == "accepted" and previous_status != "accepted":
                    record_sponsorship_acceptance_notice(offer)
                st.rerun()
            else:
                st.error("Team sponsorship status could not be saved.")

    st.markdown("---")
    st.subheader("Create Match Request")
    challenge_from_name = st.selectbox(
        "Requesting team",
        list(team_by_name),
        key="admin_challenge_from_team"
    )
    challenge_from_team = team_by_name[challenge_from_name]
    same_league_targets = [
        team["name"] for team in teams
        if team.get("tier") == challenge_from_team.get("tier")
        and str(team.get("id", "")) != str(challenge_from_team.get("id", ""))
    ]
    if same_league_targets:
        with st.form("admin_create_team_challenge"):
            challenge_to_name = st.selectbox("Challenged team", same_league_targets)
            create_request = st.form_submit_button("Send match request")
        if create_request:
            challenge, error = create_team_challenge(
                challenge_from_team,
                team_by_name[challenge_to_name],
                st.session_state.current_account.get("username", "admin")
            )
            if error:
                st.error(error)
            else:
                updated_challenges = [*st.session_state.team_challenges, challenge]
                if save_team_challenges(updated_challenges):
                    st.session_state.team_challenges = updated_challenges
                    posted, message = send_team_challenge_notification(challenge)
                    st.success(f"Request sent from {challenge_from_name} to {challenge_to_name}.")
                    if not posted:
                        st.warning(message)
                    st.rerun()
                else:
                    st.error("The match request could not be saved.")
    else:
        st.info("The selected team has no other teams in its league.")

    st.markdown("---")
    st.subheader("Review Match Requests")
    challenges = sorted(
        st.session_state.team_challenges,
        key=lambda item: item.get("created_at", ""),
        reverse=True
    )
    if not challenges:
        st.caption("No team match requests yet.")
    for challenge in challenges:
        with st.container(border=True):
            st.markdown(
                f"**{html.escape(challenge.get('from_team_name', 'Unknown team'))} vs "
                f"{html.escape(challenge.get('to_team_name', 'Unknown team'))}**"
            )
            st.caption(
                f"{challenge.get('league', 'Unranked')} · "
                f"{challenge.get('status', 'pending').replace('_', ' ').title()}"
            )
            if challenge.get("status") == "pending":
                vote_summary = get_team_challenge_vote_summary(challenge, accounts)
                if vote_summary["required"]:
                    st.write(
                        f"Votes: {vote_summary['accept']} yes · "
                        f"{vote_summary['reject']} no · "
                        f"{vote_summary['submitted']}/{vote_summary['required']} ballots"
                    )
                else:
                    st.write("No player ballots are configured for this challenged team.")
                voting_team = get_team_challenge_voting_team(challenge)
                if (
                    voting_team
                    and str(voting_team.get("name", "")).casefold() == "suvara six"
                    and len(vote_summary["eligible"]) != 6
                ):
                    st.warning(
                        f"Only {len(vote_summary['eligible'])} of 6 Suvara Six player "
                        "logins are configured for this vote."
                    )
                st.caption(
                    "Close vote applies the current majority (ties reject). "
                    "Admin accept/reject can override the player vote."
                )
                action_columns = st.columns(3)
                actions = (
                    ("End vote", "votes"),
                    ("Admin accept", "accept"),
                    ("Admin reject", "reject")
                )
                for column, (label, decision) in zip(action_columns, actions):
                    if column.button(label, key=f"admin_{decision}_{challenge['id']}"):
                        success, message = close_team_challenge_vote(
                            challenge["id"],
                            decision,
                            st.session_state.current_account.get("username", "admin"),
                            accounts
                        )
                        if success:
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)
                delete_confirmation_id = st.session_state.get(
                    "pending_team_challenge_delete"
                )
                if delete_confirmation_id == challenge["id"]:
                    st.warning("Delete this pending request permanently?")
                    confirm_col, cancel_col = st.columns(2)
                    if confirm_col.button(
                        "Confirm delete",
                        key=f"confirm_delete_challenge_{challenge['id']}"
                    ):
                        success, message = delete_team_challenge(challenge["id"])
                        if success:
                            st.session_state.pop("pending_team_challenge_delete", None)
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)
                    if cancel_col.button(
                        "Keep request",
                        key=f"cancel_delete_challenge_{challenge['id']}"
                    ):
                        st.session_state.pop("pending_team_challenge_delete", None)
                        st.rerun()
                elif st.button(
                    "Delete request",
                    key=f"delete_challenge_{challenge['id']}"
                ):
                    st.session_state["pending_team_challenge_delete"] = challenge["id"]
                    st.rerun()
            elif challenge.get("status") in {
                "accepted", "awaiting_toss", "arena_selection", "scheduled"
            }:
                render_team_challenge_actions(challenge, accounts, admin=True)
                if challenge.get("status") == "scheduled":
                    if challenge.get("suvara_slot_id"):
                        st.info(
                            "This challenge is in Suvara Six's match lineup. "
                            "Resolve it from Season Management → Resolve Suvara Six Matches."
                        )
                    else:
                        result_options = [challenge["from_team_name"], challenge["to_team_name"], "Draw"]
                        result_key = f"challenge_result_{challenge['id']}"
                        selected_winner = st.selectbox(
                            "Match result",
                            result_options,
                            key=result_key
                        )
                        if st.button(
                            "Record challenge result",
                            key=f"record_challenge_result_{challenge['id']}"
                        ):
                            success, message, record = resolve_team_challenge(
                                challenge["id"],
                                selected_winner
                            )
                            if success:
                                st.success(message)
                                st.rerun()
                            else:
                                st.error(message)
            elif challenge.get("status") == "completed":
                st.caption(
                    f"Result recorded: {challenge.get('winner', 'Unknown')} · "
                    f"{challenge.get('arena_name', 'Arena not recorded')}"
                )


def render_league_highlights(leg_number, season_state):
    highlight_records = [
        match for match in st.session_state.matches
        if match.get("season_number") == season_state.get("season_number")
        and int(match.get("leg", 0)) == int(leg_number)
        and not match.get("suvara_match")
        and not match.get("highlight_posted")
    ]
    if not highlight_records:
        st.caption("All league match highlights have been posted.")
        return

    labels = {
        match["id"]: (
            f"Round {match['match_number']}: {' vs '.join(match['participants'])} "
            f"· {match['winner']}"
        )
        for match in highlight_records
    }
    selected_highlights = st.multiselect(
        "Choose league matches to post as highlights",
        list(labels),
        format_func=lambda match_id: labels[match_id],
        key=f"league_highlights_{leg_number}"
    )
    post_col, random_col = st.columns(2)
    post_selected = post_col.button(
        "Post selected highlights",
        key=f"post_selected_highlights_{leg_number}",
        disabled=not selected_highlights
    )
    post_random = random_col.button(
        "Randomize highlights",
        key=f"post_random_highlights_{leg_number}",
        disabled=not highlight_records
    )
    if post_selected:
        records_to_post = [match for match in highlight_records if match["id"] in selected_highlights]
    elif post_random:
        records_to_post = random.sample(
            highlight_records,
            random.randint(1, min(3, len(highlight_records)))
        )
    else:
        return

    webhook = DEFAULT_MATCH_RESULTS_WEBHOOK
    for record in records_to_post:
        posted, message = post_scheduled_match(record, webhook)
        record["highlight_posted"] = posted
        record["highlight_status"] = message
        if not posted:
            st.error(f"Could not post highlight: {message}")
            break
        st.success(f"Posted highlight: {' vs '.join(record['participants'])}")
    if save_matches_to_disk(st.session_state.matches):
        st.rerun()


def render_league_round_discord_posts(round_data, season_number, tier):
    slots = round_data.get("matches", [])
    if round_data.get("byes"):
        st.caption(f"Bye: {', '.join(round_data['byes'])}")
    if not slots:
        st.caption("No matches were scheduled in this set.")
        return

    webhook = DEFAULT_MATCH_RESULTS_WEBHOOK
    if not webhook:
        st.caption("Configure the match-results webhook in admin settings before sending.")
    selected_records = []
    for slot in slots:
        record_id = f"season_{season_number}_{slot['id']}"
        record = next(
            (item for item in st.session_state.matches if item.get("id") == record_id),
            None
        )
        if not record:
            st.warning(f"Could not find the saved result for {' vs '.join((slot['team_a'], slot['team_b']))}.")
            continue
        if not isinstance(record.get("discord_messages"), list) or not record["discord_messages"]:
            record["discord_messages"] = build_scheduled_match_messages(record)
            record["discord_messages_sent"] = 0
            if not save_matches_to_disk(st.session_state.matches):
                st.error("Could not save the Discord post preview.")
        messages = record["discord_messages"]
        sent_count = min(
            max(int(record.get("discord_messages_sent", 0)), 0),
            len(messages)
        )
        selection_key = f"select_league_discord_{season_number}_{slot['id']}"
        already_sent = record.get("discord_posted") or sent_count >= len(messages)
        if not already_sent:
            st.checkbox(
                f"Select result post: {slot['team_a']} vs {slot['team_b']}",
                key=selection_key
            )
            if st.session_state.get(selection_key):
                selected_records.append(record)
        with st.expander(
            f"{tier} · Round {round_data['number']} · {slot['team_a']} vs {slot['team_b']}",
            expanded=False
        ):
            st.code("\n\n---\n\n".join(messages))
            st.caption(f"{sent_count} of {len(messages)} Discord posts sent.")
            if record.get("discord_posted"):
                st.success(record.get("discord_status", "Match and chat posts sent."))
            else:
                if record.get("discord_status"):
                    st.error(record["discord_status"])
                action = "Send remaining" if sent_count else "Send"
                if st.button(
                    f"{action} result and hype for {slot['team_a']} vs {slot['team_b']}",
                    key=f"send_league_match_{slot['id']}",
                    disabled=not webhook
                ):
                    posted, message = post_scheduled_match(record, webhook)
                    record["discord_posted"] = posted
                    record["discord_status"] = message
                    if not save_matches_to_disk(st.session_state.matches):
                        st.error("Discord delivery status could not be saved.")
                    elif posted:
                        st.success(message)
                    else:
                        st.error(message)
                    st.rerun()

    if selected_records:
        st.caption(
            f"{len(selected_records)} result post(s) selected. Each sends the finalized result "
            "followed by post-match hype/salt messages."
        )
    if st.button(
        f"Send {len(selected_records)} selected match result(s) to Discord",
        key=f"send_selected_league_pairings_{season_number}_{slots[0]['id']}",
        disabled=not selected_records or not webhook
    ):
        delivery_saved = True
        for record in selected_records:
            posted, message = post_scheduled_match(record, webhook)
            record["discord_posted"] = posted
            record["discord_status"] = message
            if not save_matches_to_disk(st.session_state.matches):
                st.error("Discord delivery status could not be saved.")
                delivery_saved = False
                break
            if not posted:
                break
        if delivery_saved:
            st.rerun()


def render_league_pairing_round_editor(
    leg_number,
    season_number,
    leg,
    tier,
    rounds,
    eligible_teams,
    arena_names,
    arena_ids_by_name,
    arena_ids_by_team,
    *,
    suvara_opponents=None,
    suvara_results_locked=False
):
    round_numbers = [int(item["number"]) for item in rounds]
    if not round_numbers:
        st.info(f"No match sets have been generated for {tier}.")
        return

    tier_slug = re.sub(r"[^a-z0-9]+", "_", tier.casefold()).strip("_")
    round_number = st.selectbox(
        f"{tier} match set",
        round_numbers,
        key=f"league_round_editor_{leg_number}_{tier_slug}"
    )
    round_data = next(item for item in rounds if int(item["number"]) == round_number)
    if round_data.get("finalized"):
        st.success(f"{tier} match set {round_number} has been finalized.")
        undo_key = f"undo_league_set_{leg_number}_{tier_slug}_{round_number}"
        record_ids = {
            f"season_{season_number}_{slot.get('id', '')}"
            for slot in round_data.get("matches", [])
        }
        round_records = [
            record for record in st.session_state.matches
            if str(record.get("id", "")) in record_ids
        ]
        has_discord_posts = any(
            record.get("discord_posted")
            or int(record.get("discord_messages_sent", 0) or 0) > 0
            or record.get("highlight_posted")
            for record in round_records
        ) or has_pairing_announcement_activity([round_data])
        if st.button("Undo finalized match set", key=f"start_{undo_key}"):
            st.session_state[undo_key] = True
            st.rerun()
        if st.session_state.get(undo_key):
            st.warning(
                "Undoing removes these results and reverses team, season, and social-media updates. "
                + (
                    "Discord posts already sent cannot be retracted."
                    if has_discord_posts
                    else "This action removes the results from match history."
                )
            )
            confirm_col, cancel_col = st.columns(2)
            if confirm_col.button("Confirm undo", key=f"confirm_{undo_key}"):
                success, message = undo_finalized_league_match_set(
                    leg_number,
                    round_number,
                    tier
                )
                if success:
                    st.session_state.pop(undo_key, None)
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)
            if cancel_col.button("Cancel", key=f"cancel_{undo_key}"):
                st.session_state.pop(undo_key, None)
                st.rerun()
        if not st.session_state.get(undo_key):
            render_league_round_discord_posts(round_data, season_number, tier)
        return

    suvara_opponent = (suvara_opponents or {}).get(round_number, "")
    if suvara_opponent:
        st.caption(
            f"Suvara Six faces {suvara_opponent}; that team is excluded from this set's other matches."
        )
    elif round_data.get("byes"):
        st.caption(f"Bye: {', '.join(round_data['byes'])}")

    round_key = f"league_round_{leg_number}_{tier_slug}_{round_number}"
    existing_pairs = {
        tuple(sorted((slot.get("team_a", ""), slot.get("team_b", "")), key=str.casefold))
        for other_round in rounds
        if int(other_round["number"]) != round_number
        for slot in other_round.get("matches", [])
        if slot.get("team_a") and slot.get("team_b")
    }
    prior_pairs = set(existing_pairs)
    used_teams = set()
    round_edits = []
    can_edit_round = not suvara_results_locked and not any(
        item.get("resolved") for item in round_data.get("matches", [])
    )
    pairing_announcement_started = has_pairing_announcement_activity([round_data])
    can_edit_pairings = can_edit_round and not pairing_announcement_started
    if pairing_announcement_started:
        st.info(
            "Pairings are locked because a Discord announcement has started or been sent. "
            "You can still set or update winners before finalizing."
        )
    for index, slot in enumerate(round_data.get("matches", []), start=1):
        team_a_key = f"{round_key}_team_a_{index}"
        team_b_key = f"{round_key}_team_b_{index}"
        arena_key = f"{round_key}_arena_{index}"
        winner_key = f"{round_key}_winner_{index}"
        available_team_names = [
            name for name in eligible_teams
            if name != suvara_opponent and name not in used_teams
        ]
        for key, stored in ((team_a_key, slot.get("team_a", "")), (team_b_key, slot.get("team_b", ""))):
            if key not in st.session_state:
                st.session_state[key] = stored if stored else "Choose team"
            if st.session_state[key] not in available_team_names and st.session_state[key] != "Choose team":
                st.session_state[key] = "Choose team"

        match_cols = st.columns([1, 2, 2, 2, 2])
        with match_cols[0]:
            st.caption(f"Match {index}")
        with match_cols[1]:
            team_a = st.selectbox(
                "Team A",
                ["Choose team"] + available_team_names,
                key=team_a_key,
                label_visibility="collapsed",
                disabled=not can_edit_pairings
            )
        if team_a != "Choose team":
            used_teams.add(team_a)
        available_team_b = [
            name for name in eligible_teams
            if name != suvara_opponent and name not in used_teams
            and tuple(sorted((team_a, name), key=str.casefold)) not in prior_pairs
        ] if team_a != "Choose team" else []
        if st.session_state[team_b_key] not in available_team_b and st.session_state[team_b_key] != "Choose team":
            st.session_state[team_b_key] = "Choose team"
        with match_cols[2]:
            team_b = st.selectbox(
                "Team B",
                ["Choose team"] + available_team_b,
                key=team_b_key,
                label_visibility="collapsed",
                disabled=not can_edit_pairings or team_a == "Choose team"
            )
        if team_b != "Choose team":
            used_teams.add(team_b)
            prior_pairs.add(tuple(sorted((team_a, team_b), key=str.casefold)))

        stored_arena = get_arena_name(slot.get("arena_id")) if slot.get("arena_id") else "Choose arena"
        match_arena_names = get_arenas_available_to_teams(
            (team_a, team_b),
            arena_names,
            arena_ids_by_name,
            arena_ids_by_team
        )
        if arena_key not in st.session_state:
            st.session_state[arena_key] = (
                stored_arena
                if stored_arena in match_arena_names else RANDOM_MATCH_ARENA_LABEL
            )
        arena_options = [RANDOM_MATCH_ARENA_LABEL, *match_arena_names]
        if st.session_state[arena_key] not in arena_options:
            st.session_state[arena_key] = RANDOM_MATCH_ARENA_LABEL
        with match_cols[3]:
            selected_arena = st.selectbox(
                "Arena",
                arena_options,
                key=arena_key,
                label_visibility="collapsed",
                disabled=not can_edit_pairings
            )

        winner_key = f"{round_key}_winner_{index}"
        winner_options = ["Random at finalization", "Draw"]
        if team_a != "Choose team" and team_b != "Choose team":
            winner_options.extend([team_a, team_b])
        if winner_key not in st.session_state:
            st.session_state[winner_key] = slot.get("winner") or "Random at finalization"
        if st.session_state[winner_key] not in winner_options:
            st.session_state[winner_key] = "Random at finalization"
        with match_cols[4]:
            selected_winner = st.selectbox(
                "Winner",
                winner_options,
                key=winner_key,
                label_visibility="collapsed",
                disabled=not can_edit_round
            )
        round_edits.append((slot, team_a, team_b, selected_arena, selected_winner))

    if st.button(
        f"Save {tier} match set {round_number}",
        key=f"save_{round_key}",
        disabled=not can_edit_round
    ):
        picks = [(team_a, team_b, arena) for _, team_a, team_b, arena, _ in round_edits]
        pairs = [
            tuple(sorted((team_a, team_b), key=str.casefold))
            for team_a, team_b, _ in picks
            if team_a != "Choose team" and team_b != "Choose team"
        ]
        if any(
            team_a == "Choose team" or team_b == "Choose team"
            or team_a == team_b
            for team_a, team_b, arena in picks
        ):
            st.error("Every match needs two distinct teams.")
        elif len(set(team for pair in pairs for team in pair)) != len(pairs) * 2:
            st.error("A team can only appear once in a match set.")
        elif len(set(pairs)) != len(pairs) or any(pair in existing_pairs for pair in pairs):
            st.error("A team matchup cannot be repeated during the same leg.")
        elif any(
            arena != RANDOM_MATCH_ARENA_LABEL
            and arena not in get_arenas_available_to_teams(
                (team_a, team_b),
                arena_names,
                arena_ids_by_name,
                arena_ids_by_team
            )
            for team_a, team_b, arena in picks
        ):
            st.error("Every match needs an arena available to at least one of its teams.")
        else:
            for slot, team_a, team_b, arena, selected_winner in round_edits:
                slot["team_a"] = team_a
                slot["team_b"] = team_b
                slot["arena_id"] = (
                    ""
                    if arena == RANDOM_MATCH_ARENA_LABEL
                    else arena_ids_by_name[arena]
                )
                slot["winner"] = "" if selected_winner == "Random at finalization" else selected_winner
            if save_season_state():
                show_save_confirmation(f"Saved {tier}, match set {round_number}.")
                st.rerun()
            else:
                st.error(f"Could not save {tier}, match set {round_number}.")

    pairings_saved = bool(round_edits) and all(
        team_a != "Choose team"
        and team_b != "Choose team"
        and slot.get("team_a") == team_a
        and slot.get("team_b") == team_b
        and str(slot.get("arena_id") or "") == (
            ""
            if arena == RANDOM_MATCH_ARENA_LABEL
            else str(arena_ids_by_name.get(arena, ""))
        )
        for slot, team_a, team_b, arena, _ in round_edits
    )
    st.subheader("Announce Upcoming Pairings")
    selected_announcement_slots = []
    if not pairings_saved:
        st.caption("Save a complete pairing set before announcing it.")
    else:
        st.caption(
            "Select any upcoming matchups to post a New Season Update and crowd-hype messages. "
            "This does not publish winners or points."
        )
        if not DEFAULT_MATCH_RESULTS_WEBHOOK:
            st.caption("Configure MATCH_RESULTS_WEBHOOK in Streamlit secrets to send announcements.")
        for slot, team_a, team_b, _, _ in round_edits:
            already_announced = bool(slot.get("pairing_announcement_sent"))
            selection_key = (
                f"announce_upcoming_{season_number}_{slot['id']}_{team_a}_{team_b}"
            )
            st.checkbox(
                f"Announce {team_a} vs {team_b}",
                key=selection_key,
                disabled=not can_edit_round or already_announced
            )
            if slot.get("pairing_announcement_status"):
                if already_announced:
                    st.success(slot["pairing_announcement_status"])
                else:
                    st.warning(slot["pairing_announcement_status"])
            if (
                not already_announced
                and can_edit_round
                and st.session_state.get(selection_key)
            ):
                selected_announcement_slots.append(slot)

    if st.button(
        f"Send {len(selected_announcement_slots)} selected upcoming pairing(s)",
        key=f"send_upcoming_pairings_{round_key}",
        disabled=(
            not selected_announcement_slots
            or not can_edit_round
            or not DEFAULT_MATCH_RESULTS_WEBHOOK
        )
    ):
        progress_saved = True
        for slot in selected_announcement_slots:
            sent, status, saved = send_upcoming_pairing_announcement(
                slot,
                DEFAULT_MATCH_RESULTS_WEBHOOK,
                season_number,
                leg_number,
                tier,
                round_number
            )
            if sent:
                st.success(f"{slot['team_a']} vs {slot['team_b']}: {status}")
            else:
                st.error(f"{slot['team_a']} vs {slot['team_b']}: {status}")
            if not saved:
                progress_saved = False
                break
            if not sent:
                break
        if progress_saved:
            st.rerun()

    round_ready = all(
        slot.get("team_a") and slot.get("team_b")
        for slot in round_data.get("matches", [])
    )
    if st.button(
        f"Finalize {tier} match set {round_number}",
        key=f"finalize_{round_key}",
        disabled=not round_ready or not can_edit_round
    ):
        success, message, _ = finalize_league_matches(leg_number, round_number, tier)
        if success:
            st.success(message)
            st.rerun()
        else:
            st.error(message)


def render_season_management():
    st.header("Season Management")
    season_state = ensure_season_state(st.session_state.teams)
    suvara = next(
        (team for team in st.session_state.teams if team.get("name", "").casefold() == "suvara six"),
        None
    )
    if not suvara:
        st.error("Suvara Six is missing from teams.json.")
        return

    all_opponents = [
        team["name"] for team in st.session_state.teams
        if team.get("tier") == suvara.get("tier") and team["name"] != suvara["name"]
    ]
    all_opponents.sort(key=str.casefold)
    all_other_teams = sorted(
        [
            team["name"] for team in st.session_state.teams
            if team["name"] != suvara["name"]
        ],
        key=str.casefold
    )
    arena_names = [arena.get("name", "") for arena in st.session_state.maps if arena.get("name")]
    arena_ids_by_name = {
        arena.get("name"): arena.get("id")
        for arena in st.session_state.maps
        if arena.get("name") and arena.get("id")
    }
    arena_ids_by_team = {
        team["name"]: get_team_accessible_arena_ids(
            team,
            st.session_state.arena_assignments,
            accounts
        )
        for team in st.session_state.teams
    }

    season_col, rules_col = st.columns([1, 3])
    with season_col:
        st.metric("Current Season", season_state.get("season_number", 1))
    with rules_col:
        st.caption(
            f"{SEASON_LEGS} legs · {SPRINTS_PER_LEG} sprints per leg · "
            f"{MATCHES_PER_SPRINT} fights per sprint · {MATCHES_PER_SEASON} matches per season"
        )

    leg_number = st.selectbox(
        "Leg to plan",
        list(range(1, SEASON_LEGS + 1)),
        key="season_management_leg"
    )
    leg = get_season_leg(season_state, leg_number)
    if not leg:
        st.error("The selected leg could not be loaded.")
        return

    suvara_results_locked = any(
        slot.get("resolved") for slot in leg["suvara_matches"]
    )
    current_rounds_finalized = any(
        round_data.get("finalized")
        for round_data in leg.get("league_rounds", [])
    )
    other_rounds_finalized = any(
        round_data.get("finalized")
        for rounds in leg.get("league_rounds_by_tier", {}).values()
        for round_data in rounds
    )
    current_pairing_announcements = has_pairing_announcement_activity(
        leg.get("league_rounds", [])
    )
    other_pairing_announcements = any(
        has_pairing_announcement_activity(rounds)
        for rounds in leg.get("league_rounds_by_tier", {}).values()
    )
    plan_locked = (
        leg.get("league_matches_finalized")
        or suvara_results_locked
        or current_rounds_finalized
        or other_rounds_finalized
        or current_pairing_announcements
        or other_pairing_announcements
    )
    suvara_plan_locked = (
        suvara_results_locked
        or current_rounds_finalized
        or leg.get("league_matches_finalized")
        or current_pairing_announcements
    )
    if plan_locked:
        st.info("Leg exclusions are locked because pairings were announced or results were recorded.")

    exclusion_key = f"league_excluded_teams_leg_{leg_number}"
    saved_exclusions = [
        name for name in leg.get("league_excluded_teams", [])
        if name in all_other_teams
    ]
    if exclusion_key not in st.session_state:
        st.session_state[exclusion_key] = saved_exclusions
    st.multiselect(
        "Exclude teams from this leg (their players are excluded too)",
        all_other_teams,
        key=exclusion_key,
        disabled=plan_locked,
        help="Excluded teams will not be scheduled against Suvara Six or in the other league pairings."
    )
    suvara_exclusion_key = f"suvara_excluded_leg_pairings_{leg_number}"
    if suvara_exclusion_key not in st.session_state:
        st.session_state[suvara_exclusion_key] = bool(
            leg.get("suvara_excluded_from_leg_pairings", False)
        )
    st.checkbox(
        "Exclude Suvara Six from this leg and pair the rest of the league",
        key=suvara_exclusion_key,
        disabled=plan_locked,
        help="Skips Suvara Six's leg schedule and pairs all other eligible teams against each other."
    )
    if st.button(
        "Apply leg pairing exclusions",
        key=f"apply_leg_exclusions_{leg_number}",
        disabled=plan_locked
    ):
        selected_exclusions = sorted(
            set(st.session_state[exclusion_key]),
            key=str.casefold
        )
        current_exclusions = sorted(
            set(leg.get("league_excluded_teams", [])),
            key=str.casefold
        )
        selected_suvara_excluded = bool(st.session_state[suvara_exclusion_key])
        current_suvara_excluded = bool(leg.get("suvara_excluded_from_leg_pairings", False))
        if (
            selected_exclusions != current_exclusions
            or selected_suvara_excluded != current_suvara_excluded
        ):
            excluded_set = set(selected_exclusions)
            invalidated_suvara_plan = selected_suvara_excluded != current_suvara_excluded
            for slot in leg["suvara_matches"]:
                if selected_suvara_excluded or slot.get("opponent") in excluded_set:
                    slot["opponent"] = ""
                    slot["arena_id"] = ""
                    slot["outcome"] = ""
                    invalidated_suvara_plan = True
                    st.session_state.pop(
                        f"suvara_opponent_leg{leg_number}_match{slot['number']}",
                        None
                    )
                    st.session_state.pop(
                        f"suvara_arena_leg{leg_number}_match{slot['number']}",
                        None
                    )
            if invalidated_suvara_plan:
                leg["suvara_plan_saved"] = False
            leg["league_excluded_teams"] = selected_exclusions
            leg["suvara_excluded_from_leg_pairings"] = selected_suvara_excluded
            leg["league_rounds"] = []
            leg["league_rounds_by_tier"] = {}
            leg["league_pairing_generated"] = False
            leg["league_matches_finalized"] = False
            if save_season_state():
                st.success("Applied leg pairing exclusions. Generate pairings again for the updated team pool.")
                st.rerun()

    excluded_teams = set(leg.get("league_excluded_teams", []))
    suvara_excluded = bool(leg.get("suvara_excluded_from_leg_pairings", False))
    opponents = [name for name in all_opponents if name not in excluded_teams]
    if not suvara_excluded and len(opponents) < MATCHES_PER_LEG:
        st.warning(
            f"Suvara Six needs {MATCHES_PER_LEG} distinct opponents from "
            f"{suvara.get('tier')} to plan a leg. Only {len(opponents)} are currently available "
            f"after exclusions."
        )

    st.subheader(
        f"Suvara Six excluded · Leg {leg_number}"
        if suvara_excluded else f"Plan Suvara Six · Leg {leg_number}"
    )
    if suvara_excluded:
        st.caption("No Suvara Six matches will be scheduled for this leg.")
    else:
        st.caption("Choose a unique current-league opponent and arena for each remaining Suvara Six match.")
    used_opponents = {
        slot.get("opponent")
        for slot in leg["suvara_matches"]
        if slot.get("challenge_id") and slot.get("opponent") and not slot.get("waived")
    }
    for sprint in (() if suvara_excluded else (1, 2)):
        with st.expander(f"Sprint {sprint} · {MATCHES_PER_SPRINT} matches", expanded=True):
            sprint_slots = [
                slot for slot in leg["suvara_matches"] if int(slot["sprint"]) == sprint
            ]
            for slot in sprint_slots:
                match_number = int(slot["number"])
                if slot.get("waived"):
                    st.caption(f"Match {match_number} · Removed through security work.")
                    continue
                match_key = f"suvara_opponent_leg{leg_number}_match{match_number}"
                arena_key = f"suvara_arena_leg{leg_number}_match{match_number}"
                stored_arena = get_arena_name(slot.get("arena_id")) if slot.get("arena_id") else ""
                if match_key not in st.session_state:
                    st.session_state[match_key] = slot.get("opponent") or "Choose opponent"
                if arena_key not in st.session_state:
                    st.session_state[arena_key] = stored_arena if stored_arena in arena_names else "Choose arena"

                challenge_reserved = bool(slot.get("challenge_id"))
                current_opponent = st.session_state[match_key]
                if challenge_reserved and slot.get("opponent") in opponents:
                    current_opponent = slot["opponent"]
                    st.session_state[match_key] = current_opponent
                    if stored_arena in arena_names:
                        st.session_state[arena_key] = stored_arena
                if not challenge_reserved and (
                    current_opponent in used_opponents or current_opponent not in opponents
                ):
                    current_opponent = "Choose opponent"
                    st.session_state[match_key] = current_opponent
                match_arena_names = get_arenas_available_to_teams(
                    (suvara["name"], current_opponent),
                    arena_names,
                    arena_ids_by_name,
                    arena_ids_by_team
                )
                opponent_options = ["Choose opponent"] + [
                    name for name in opponents
                    if name not in used_opponents or name == current_opponent
                ]
                cols = st.columns([1, 3, 2])
                with cols[0]:
                    st.caption(f"Match {match_number}")
                with cols[1]:
                    selected_opponent = st.selectbox(
                        f"Opponent · Match {match_number}",
                        opponent_options,
                        key=match_key,
                        label_visibility="collapsed",
                        disabled=suvara_plan_locked or suvara_excluded or challenge_reserved
                    )
                with cols[2]:
                    arena_display_names = ["Choose arena"] + match_arena_names
                    if st.session_state[arena_key] not in arena_display_names:
                        st.session_state[arena_key] = "Choose arena"
                    st.selectbox(
                        f"Arena · Match {match_number}",
                        arena_display_names,
                        key=arena_key,
                        label_visibility="collapsed",
                        disabled=suvara_plan_locked or suvara_excluded or challenge_reserved
                    )
                if selected_opponent != "Choose opponent":
                    used_opponents.add(selected_opponent)

    if st.button(
        "Save Suvara Six Leg Plan",
        key=f"save_suvara_leg_{leg_number}",
        disabled=suvara_plan_locked or suvara_excluded
    ):
        active_slots = [slot for slot in leg["suvara_matches"] if not slot.get("waived")]
        selected_opponents = [
            st.session_state.get(f"suvara_opponent_leg{leg_number}_match{slot['number']}", "Choose opponent")
            for slot in active_slots
        ]
        selected_arenas = [
            st.session_state.get(f"suvara_arena_leg{leg_number}_match{slot['number']}", "Choose arena")
            for slot in active_slots
        ]
        if len(opponents) < len(active_slots):
            st.error("Add more teams to Suvara Six's current league before saving this leg.")
        elif any(
            name == "Choose opponent" and not slot.get("challenge_id")
            for name, slot in zip(selected_opponents, active_slots)
        ):
            st.error("Choose an opponent for every remaining match.")
        elif len(set(selected_opponents)) != len(active_slots):
            st.error("An opponent can only appear once in a Suvara Six leg.")
        elif any(
            arena == "Choose arena" and not slot.get("challenge_id")
            for arena, slot in zip(selected_arenas, active_slots)
        ):
            st.error("Assign an arena to every remaining Suvara Six match.")
        elif any(
            arena not in get_arenas_available_to_teams(
                (suvara["name"], opponent),
                arena_names,
                arena_ids_by_name,
                arena_ids_by_team
            )
            for opponent, arena, slot in zip(selected_opponents, selected_arenas, active_slots)
            if not slot.get("challenge_id")
        ):
            st.error("Choose an arena available to Suvara Six and each opponent.")
        else:
            previous_opponents = [slot.get("opponent") for slot in active_slots]
            for slot, selected_opponent, selected_arena in zip(active_slots, selected_opponents, selected_arenas):
                if slot.get("challenge_id"):
                    continue
                slot["opponent"] = selected_opponent
                slot["arena_id"] = arena_ids_by_name[selected_arena]
            leg["suvara_plan_saved"] = True
            if previous_opponents != selected_opponents:
                leg["league_rounds"] = []
                leg["league_pairing_generated"] = False
                leg["league_matches_finalized"] = False
            if save_season_state():
                show_save_confirmation(f"Saved Suvara Six's Leg {leg_number} schedule.")
                st.rerun()
            else:
                st.error(f"Could not save Suvara Six's Leg {leg_number} schedule.")

    suvara_plan_ready = suvara_excluded or (
        bool(leg.get("suvara_plan_saved")) and all(
            slot.get("waived") or (slot.get("opponent") in opponents and slot.get("arena_id"))
            for slot in leg["suvara_matches"]
        )
    )
    if st.button(
        (
            f"Pair all other eligible league teams for Leg {leg_number}"
            if suvara_excluded else f"Pair everyone else in the league for Leg {leg_number}"
        ),
        key=f"pair_league_leg_{leg_number}",
        disabled=(
            not suvara_plan_ready
            or leg.get("league_matches_finalized")
            or current_rounds_finalized
            or current_pairing_announcements
        )
    ):
        leg["league_rounds"] = generate_league_rounds(
            opponents,
            (
                ["" for _ in leg["suvara_matches"]]
                if suvara_excluded
                else [
                    slot["opponent"] if not slot.get("waived") else ""
                    for slot in leg["suvara_matches"]
                ]
            ),
            leg_number
        )
        leg["league_pairing_generated"] = True
        leg["league_matches_finalized"] = False
        if save_season_state():
            st.success("Generated non-repeating league pairings for all eight match rounds.")
            st.rerun()

    st.markdown("---")
    st.subheader(
        f"Resolve Suvara Six Matches · Leg {leg_number}"
    )
    if suvara_excluded:
        st.info("Suvara Six is excluded from this leg, so there are no Suvara matches to resolve.")
    for sprint in (() if suvara_excluded else (1, 2)):
        with st.expander(f"Sprint {sprint}", expanded=False):
            for slot in leg["suvara_matches"]:
                if int(slot["sprint"]) != sprint:
                    continue
                match_number = int(slot["number"])
                label = f"Match {match_number} · vs {slot.get('opponent') or 'Not planned'}"
                if slot.get("waived"):
                    st.caption(f"{label} · Removed through security work.")
                    continue
                if slot.get("resolved"):
                    st.success(f"{label} · {slot.get('winner', 'Resolved')}")
                    record_id = f"season_{season_state['season_number']}_{slot['id']}"
                    record = next((item for item in st.session_state.matches if item.get("id") == record_id), None)
                    challenge_id = slot.get("challenge_id")
                    if challenge_id:
                        challenge = next(
                            (
                                item for item in st.session_state.team_challenges
                                if str(item.get("id", "")) == str(challenge_id)
                            ),
                            None
                        )
                        if challenge and challenge.get("status") == "scheduled":
                            sync_key = f"suvara_challenge_sync_{challenge_id}"
                            st.warning(
                                st.session_state.get(
                                    sync_key,
                                    "The match result is saved, but the challenge request still needs updating."
                                )
                            )
                            if record and st.button(
                                "Retry challenge status update",
                                key=f"retry_suvara_challenge_sync_{slot['id']}"
                            ):
                                synced, sync_message = complete_team_challenge_result(
                                    challenge_id,
                                    record.get("winner", slot.get("winner")),
                                    record
                                )
                                if synced:
                                    st.session_state.pop(sync_key, None)
                                    st.success(sync_message)
                                    st.rerun()
                                else:
                                    st.session_state[sync_key] = sync_message
                                    st.error(sync_message)
                        elif not challenge:
                            st.error("This resolved match refers to a missing challenge request.")
                    if record and not record.get("discord_posted"):
                        if st.button("Retry Miyo and chat posts", key=f"retry_suvara_discord_{slot['id']}"):
                            webhook = DEFAULT_MATCH_RESULTS_WEBHOOK
                            posted, message = post_scheduled_match(record, webhook)
                            record["discord_posted"] = posted
                            record["discord_status"] = message
                            save_matches_to_disk(st.session_state.matches)
                            if posted:
                                st.success(message)
                            else:
                                st.error(message)
                    continue

                challenge_id = slot.get("challenge_id")
                if challenge_id:
                    challenge = next(
                        (
                            item for item in st.session_state.team_challenges
                            if str(item.get("id", "")) == str(challenge_id)
                        ),
                        None
                    )
                    if not challenge:
                        st.error(f"{label} · The linked match request could not be found.")
                        continue
                    if challenge.get("status") != "scheduled":
                        st.info(
                            f"{label} · The linked request is {challenge.get('status', 'not scheduled')}; "
                            "finish its coin toss and arena selection first."
                        )
                        continue
                    if not slot.get("opponent") or not slot.get("arena_id"):
                        st.error(f"{label} · The scheduled request is missing its opponent or arena.")
                        continue

                if not suvara_plan_ready and not challenge_id:
                    st.caption(f"{label} · Save a complete schedule before resolving matches.")
                    continue
                outcome_key = f"suvara_outcome_leg{leg_number}_match{match_number}"
                outcome_options = ["Choose outcome", "Suvara Six win", "Draw", "Suvara Six loss"]
                if outcome_key not in st.session_state:
                    st.session_state[outcome_key] = slot.get("outcome") or "Choose outcome"
                if st.session_state[outcome_key] not in outcome_options:
                    st.session_state[outcome_key] = "Choose outcome"
                cols = st.columns([3, 2])
                with cols[0]:
                    outcome = st.selectbox(
                        label,
                        outcome_options,
                        key=outcome_key,
                        label_visibility="collapsed"
                    )
                with cols[1]:
                    resolve_match = st.button(
                        "Resolve match",
                        key=f"resolve_suvara_{slot['id']}",
                        disabled=outcome == "Choose outcome"
                    )
                if outcome != slot.get("outcome"):
                    slot["outcome"] = outcome
                    save_season_state()
                if resolve_match:
                    winner = (
                        "Draw" if outcome == "Draw"
                        else suvara["name"] if outcome == "Suvara Six win"
                        else slot["opponent"]
                    )
                    success, message, record = commit_scheduled_match(
                        leg_number,
                        slot,
                        [suvara["name"], slot["opponent"]],
                        winner,
                        match_number,
                        True
                    )
                    if not success:
                        st.error(message)
                    else:
                        if challenge_id:
                            sync_key = f"suvara_challenge_sync_{challenge_id}"
                            synced, sync_message = complete_team_challenge_result(
                                challenge_id,
                                winner,
                                record
                            )
                            if synced:
                                st.session_state.pop(sync_key, None)
                            else:
                                st.session_state[sync_key] = sync_message
                        webhook = DEFAULT_MATCH_RESULTS_WEBHOOK
                        posted, post_message = post_scheduled_match(record, webhook)
                        record["discord_posted"] = posted
                        record["discord_status"] = post_message
                        if not save_matches_to_disk(st.session_state.matches):
                            st.error("Result saved, but its Discord delivery status could not be saved.")
                        if posted:
                            st.success(f"{message} {post_message}")
                        else:
                            st.error(f"{message} Discord delivery failed: {post_message}")
                        st.rerun()

    st.markdown("---")
    st.subheader(f"Pair League Matches · Leg {leg_number}")
    if not leg.get("league_pairing_generated"):
        if suvara_excluded:
            st.info("Generate pairings for the other eligible teams in Suvara Six's rank.")
        else:
            st.info("Save Suvara Six's leg plan, then generate the pairings for its rank.")
    else:
        if leg.get("league_matches_finalized"):
            st.success(f"All match sets in {suvara.get('tier')} have been finalized.")
        st.caption(
            "Save pairings to announce upcoming matchups with crowd hype before finalizing. "
            "After finalization, send their results and post-match hype separately."
        )
        suvara_opponents_by_round = {}
        if not suvara_excluded:
            suvara_opponents_by_round = {
                int(round_data["number"]): leg["suvara_matches"][int(round_data["number"]) - 1].get("opponent", "")
                for round_data in leg["league_rounds"]
            }
        render_league_pairing_round_editor(
            leg_number,
            season_state["season_number"],
            leg,
            suvara["tier"],
            leg["league_rounds"],
            opponents,
            arena_names,
            arena_ids_by_name,
            arena_ids_by_team,
            suvara_opponents=suvara_opponents_by_round,
            suvara_results_locked=suvara_results_locked
        )

    st.markdown("---")
    st.subheader(f"Set Up Other League Ranks · Leg {leg_number}")
    other_rank_tiers = [
        tier for tier in DISPLAY_RANK_ORDER
        if tier != suvara.get("tier")
        and any(team.get("tier") == tier for team in st.session_state.teams)
    ]
    other_schedule_locked = any(
        round_data.get("finalized")
        for rounds in leg.get("league_rounds_by_tier", {}).values()
        for round_data in rounds
    ) or other_pairing_announcements
    if not other_rank_tiers:
        st.info("There are no teams in ranks outside Suvara Six's rank.")
    else:
        st.caption(
            "Generate a full leg of non-repeating pairings for every other rank, then edit and "
            "finalize each rank's match sets separately."
        )
        if st.button(
            f"Set up all ranks Suvara Six isn't in for Leg {leg_number}",
            key=f"setup_other_ranks_leg_{leg_number}",
            disabled=other_schedule_locked
        ):
            leg["league_rounds_by_tier"] = {
                tier: generate_league_rounds(
                    [
                        team["name"] for team in st.session_state.teams
                        if team.get("tier") == tier and team["name"] not in excluded_teams
                    ],
                    ["" for _ in range(MATCHES_PER_LEG)],
                    leg_number,
                    pairing_group=tier
                )
                for tier in other_rank_tiers
            }
            if save_season_state():
                st.success("Set up pairings for every rank outside Suvara Six's rank.")
                st.rerun()
        if other_schedule_locked:
            st.info(
                "Other-rank setups are locked because a match set was announced or finalized."
            )

        for tier in other_rank_tiers:
            tier_rounds = leg.get("league_rounds_by_tier", {}).get(tier, [])
            if not tier_rounds:
                continue
            finalized_sets = sum(bool(round_data.get("finalized")) for round_data in tier_rounds)
            with st.expander(f"{tier} · {finalized_sets}/{len(tier_rounds)} match sets finalized"):
                if finalized_sets == len(tier_rounds):
                    st.success(f"All {tier} match sets for this leg are finalized.")
                render_league_pairing_round_editor(
                    leg_number,
                    season_state["season_number"],
                    leg,
                    tier,
                    tier_rounds,
                    [
                        team["name"] for team in st.session_state.teams
                        if team.get("tier") == tier and team["name"] not in excluded_teams
                    ],
                    arena_names,
                    arena_ids_by_name,
                    arena_ids_by_team
                )

    if leg.get("league_matches_finalized"):
        st.markdown("---")
        st.subheader(f"League Highlights · Leg {leg_number}")
        render_league_highlights(leg_number, season_state)

# Main app
accounts = st.secrets.get("accounts", {})
remembered_login_secret = str(st.secrets.get("auth_cookie_secret", "")).strip()
remembered_login_cookie_name = "mara_rank_remembered_login"
cookie_manager = stx.CookieManager(key="auth_cookie_manager") if stx else None
remembered_login_cookie = (
    cookie_manager.get(remembered_login_cookie_name)
    if cookie_manager else None
)
current_account = st.session_state.get("current_account")
if not current_account and remembered_login_cookie and cookie_manager:
    current_account = account_from_remembered_login(
        accounts,
        remembered_login_cookie,
        remembered_login_secret
    )
    if current_account:
        st.session_state["current_account"] = current_account
    else:
        cookie_manager.delete(
            remembered_login_cookie_name,
            key="delete_invalid_remembered_login"
        )
is_admin = bool(current_account and current_account.get("role") == "admin")
is_pilot = bool(current_account and current_account.get("role") == "pilot")

if save_confirmation := st.session_state.pop("save_confirmation", None):
    st.success(save_confirmation)
if acceptance_notice := st.session_state.pop("sponsorship_acceptance_notice", None):
    st.success(acceptance_notice["message"])
    if acceptance_notice["notification_error"]:
        st.warning(
            "The sponsorship was accepted, but Sister could not send the Discord "
            f"confirmation: {acceptance_notice['notification_error']}"
        )

spacer_col, auth_col = st.columns([8, 2])
with auth_col:
    if current_account:
        st.caption(f"Signed in: **{current_account['pilot'] or current_account['username']}**")
        if auth_notice := st.session_state.pop("auth_notice", None):
            st.warning(auth_notice)
        if st.button("Sign out", key="sign_out"):
            st.session_state.pop("current_account", None)
            st.session_state.pop("login_error", None)
            st.session_state.pop("auth_notice", None)
            if remembered_login_cookie and cookie_manager:
                cookie_manager.delete(
                    remembered_login_cookie_name,
                    key="delete_remembered_login"
                )
            st.rerun()
    else:
        if st.button("Sign in", key="open_sign_in", use_container_width=True):
            render_sign_in_dialog(
                accounts,
                cookie_manager,
                remembered_login_cookie,
                remembered_login_cookie_name,
                remembered_login_secret
            )

tab_labels = ["Leaderboard"]
if is_pilot:
    tab_labels.extend(["My Stats", "Team"])
tab_labels.extend(["Match History", "Rank Info"])
if is_admin:
    tab_labels.extend([
        "Match Results", "Teams", "Pilot Stats", "Arenas", "Security Work",
        "Management", "Brand Management", "Season Management", "Social Media",
        "Team Management"
    ])

tab_map = dict(zip(tab_labels, st.tabs(tab_labels, on_change="rerun")))
tab1 = tab_map["Leaderboard"]
tab2 = tab_map["Match History"]
tab4 = tab_map["Rank Info"]
tab3 = tab_map.get("Match Results")
tab5 = tab_map.get("Teams")
tab_pilot_stats = tab_map.get("Pilot Stats")
tab6 = tab_map.get("Arenas")
tab7 = tab_map.get("Security Work")
tab8 = tab_map.get("Management")
tab10 = tab_map.get("Brand Management")
tab9 = tab_map.get("Season Management")
tab_social = tab_map.get("Social Media")
tab_my_stats = tab_map.get("My Stats")
tab_team = tab_map.get("Team")
tab_team_management = tab_map.get("Team Management")

if tab1.open:
    with tab1:
        st.header("League Leaderboard")
        render_sutra_tab_divider("leaderboard")
        st.caption("Team ranks change only through end-of-season promotion matches.")

        teams = get_leaderboard_teams(
            st.session_state.teams if "teams" in st.session_state else DEFAULT_TEAMS,
            st.session_state.matches
        )

        for league in DISPLAY_RANK_ORDER:
            league_teams = [team for team in teams if team.get("tier") == league]
            league_teams.sort(key=lambda team: (-int(team.get("points", 0)), team["name"].lower()))

            rank_info = RANKS[league]
            st.markdown(
                f'<div class="league-header"><span class="league-name">{rank_info["icon"]} {league}</span>'
                f'<span class="league-count">{len(league_teams)} team{"s" if len(league_teams) != 1 else ""}</span></div>',
                unsafe_allow_html=True
            )

            if not league_teams:
                st.caption("No teams currently in this league.")
                continue

            for position, team in enumerate(league_teams[:3], start=1):
                st.markdown(team_leaderboard_details(team, position), unsafe_allow_html=True)

            ranks_4_to_8 = league_teams[3:8]
            if ranks_4_to_8:
                with st.expander(f"Ranks 4–8  ·  {len(ranks_4_to_8)} teams", expanded=False):
                    for position, team in enumerate(ranks_4_to_8, start=4):
                        st.markdown(team_leaderboard_details(team, position), unsafe_allow_html=True)

            ranks_9_plus = league_teams[8:]
            if ranks_9_plus:
                with st.expander(f"Ranks 9+  ·  {len(ranks_9_plus)} teams", expanded=False):
                    for position, team in enumerate(ranks_9_plus, start=9):
                        st.markdown(team_leaderboard_details(team, position), unsafe_allow_html=True)

if tab_my_stats is not None and tab_my_stats.open:
    with tab_my_stats:
        render_pilot_profile(current_account, show_divider=True)

if tab_team is not None and tab_team.open:
    with tab_team:
        render_team_profile(current_account, accounts)

if is_admin and tab_team_management is not None and tab_team_management.open:
    with tab_team_management:
        render_team_management(accounts)

if False:
    if is_pilot and tab_my_stats is not None:
        with tab_my_stats:
            pilot_name = current_account.get("pilot", "")
            roster_name = current_account.get("roster_name", pilot_name)
            team_name = current_account.get("team", "")
            pilot_team = next(
                (team for team in st.session_state.teams
                 if team.get("name", "").casefold() == team_name.casefold()),
                None
            )
            team_roster_name = next(
                (name for name in pilot_team.get("players", [])
                 if name.casefold() == roster_name.casefold()),
                None
            ) if pilot_team else None

            st.header("Pilot Dossier")
            if not pilot_team:
                st.error(f"Could not find team '{team_name}' in the team roster.")
            elif not team_roster_name:
                st.error(f"Could not find pilot '{roster_name}' on {pilot_team['name']}'s roster.")
            else:
                portrait_col, overview_col = st.columns([1, 3])
                with portrait_col:
                    st.image(get_avatar_url_for_player(team_roster_name), width=210)
                    st.caption(get_player_call_sign(pilot_team, team_roster_name) or pilot_name)
                with overview_col:
                    st.subheader(pilot_name)
                    st.write(f"**Team:** {pilot_team['name']}  ·  **League:** {pilot_team.get('tier', 'Unranked')}")
                    stats_cols = st.columns(4)
                    stats_cols[0].metric("Team Points", f"{int(pilot_team.get('points', 0)):,}")
                    stats_cols[1].metric("Season Wins", int(pilot_team.get("wins", 0)))
                    stats_cols[2].metric("Season Losses", int(pilot_team.get("losses", 0)))
                    mech = get_player_mech(pilot_team, team_roster_name) or "Unassigned"
                    stats_cols[3].metric("Assigned Mech", mech)

                team_matches = get_team_matches(pilot_team["name"])
                dashboard_security = [
                    entry for entry in st.session_state.security_work
                    if pilot_team["name"] in entry.get("teams", [])
                    or team_roster_name in entry.get("pilots", [])
                    or pilot_name in entry.get("pilots", [])
                ]
                dashboard_security.sort(key=lambda entry: entry.get("date", ""), reverse=True)
                account_key = current_account["username"].casefold()
                pilot_offers = [
                    offer for offer in st.session_state.sponsorship_offers
                    if str(offer.get("recipient", "")).casefold() == account_key
                ]
                assigned_arena_ids = set(st.session_state.arena_assignments.get(account_key, []))

                arena_col, sponsor_col, deals_col = st.columns(3)
                with arena_col:
                    st.subheader("Arena Access")
                    accessible_maps = [
                        arena for arena in st.session_state.maps
                        if arena.get("id") in assigned_arena_ids
                    ]
                    if accessible_maps:
                        for arena in accessible_maps:
                            st.markdown(f"**{arena.get('name', 'Unnamed arena')}**")
                            if arena.get("environment"):
                                st.caption(arena["environment"])
                    else:
                        st.caption("No arenas have been assigned to you yet.")
                with sponsor_col:
                    st.subheader("Sponsorships")
                    accepted_offers = [offer for offer in pilot_offers if offer.get("status") == "accepted"]
                    if accepted_offers:
                        for offer in accepted_offers:
                            st.markdown(f"**{offer.get('company', 'Unknown company')}**")
                            st.write(offer.get("benefit", ""))
                            st.caption(f"Length: {offer.get('length', 'Unspecified')}")
                    else:
                        st.caption("No active sponsorships.")
                with deals_col:
                    st.subheader("Offers & Deals")
                    pending_offers = [offer for offer in pilot_offers if offer.get("status") == "pending"]
                    if pending_offers:
                        for offer in pending_offers:
                            st.markdown(f"**{offer.get('company', 'Unknown company')}** · Pending")
                            st.write(offer.get("benefit", ""))
                            st.caption(f"Length: {offer.get('length', 'Unspecified')}")
                            accept_col, reject_col = st.columns(2)
                            if accept_col.button("Accept", key=f"accept_sponsorship_{offer['id']}"):
                                if set_sponsorship_status(offer["id"], "accepted"):
                                    st.rerun()
                            if reject_col.button("Reject", key=f"reject_sponsorship_{offer['id']}"):
                                if set_sponsorship_status(offer["id"], "rejected"):
                                    st.rerun()
                    else:
                        st.caption("No pending offers.")
                    rejected_offers = [offer for offer in pilot_offers if offer.get("status") == "rejected"]
                    if rejected_offers:
                        with st.expander("Declined offers"):
                            for offer in rejected_offers:
                                st.write(f"{offer.get('company', 'Unknown company')} · {offer.get('length', 'Unspecified')}")

                st.subheader("Upcoming Matches")

                st.subheader("Team Security Work")
                if dashboard_security:
                    for entry in dashboard_security:
                        mission = entry.get("mission", "Untitled operation")
                        date = entry.get("date", "")
                        with st.expander(f"{mission}  ·  {date[:10] if date else 'Undated'}"):
                            if entry.get("description"):
                                st.write(entry["description"])
                            if entry.get("work"):
                                st.write(entry["work"])
                            st.caption(
                                f"Team points: {entry.get('team_points', 0)}  ·  "
                                f"Pilot points: {entry.get('pilot_points', 0)}"
                            )
                else:
                    st.caption("No security work has been recorded for this team yet.")

                st.subheader("Current Season Record")
                if team_matches:
                    st.dataframe(build_match_history_df(team_matches), use_container_width=True, hide_index=True)
                else:
                    st.caption("No matches have been recorded this season.")

if False:
    with tab2:
        st.header(" योध Fighter View")

    teams = st.session_state.teams if "teams" in st.session_state else DEFAULT_TEAMS
    pilot_entries = get_all_pilots()
    team_names = [team["name"] for team in teams]

    profile_type = st.radio("Profile Type:", ["Pilot", "Team"], horizontal=True, key="profile_type")

    if profile_type == "Pilot":
        selected_pilot = st.selectbox("Select Pilot:", [p["Username"] for p in pilot_entries], key="profile_pilot")
        selected_team = next((p["Team"] for p in pilot_entries if p["Username"] == selected_pilot), "Free Agent")
        selected_team_data = next((t for t in teams if t["name"] == selected_team), None)
        profile = generate_player_profile(selected_pilot, team=selected_team, points=selected_team_data["points"] if selected_team_data else 0)
        history = get_team_matches(selected_team)

        top_col, metrics_col = st.columns([1, 3])
        with top_col:
            st.image(get_avatar_url_for_player(selected_pilot), width=170)
            new_avatar = st.text_input("Pilot image URL", value=st.session_state.player_images.get(selected_pilot, ""), key=f"profile_player_avatar_{selected_pilot}")
            if st.button("Save Pilot Picture", key=f"save_profile_player_avatar_{selected_pilot}"):
                st.session_state.player_images[selected_pilot] = new_avatar.strip()
                save_player_images_to_disk(st.session_state.player_images)
                st.success(f"{selected_pilot} picture updated.")
                st.rerun()
        with metrics_col:
            st.subheader(selected_pilot)
            st.write(f"**Team:** {selected_team}")
            st.write(f"**Tier:** {selected_team_data['tier'] if selected_team_data else 'Free Agent'}")
            st.metric("Rating", profile["Rating"], delta="+12")
            st.metric("Rank", f"{RANKS[profile['Rank']]['icon']} {profile['Rank']}")
            st.metric("Win Rate", profile["Winrate"], "±0")

        st.markdown("---")
        stats_col1, stats_col2, stats_col3, stats_col4 = st.columns(4)
        with stats_col1:
            st.metric("Wins", profile["Wins"])
        with stats_col2:
            st.metric("Losses", profile["Losses"])
        with stats_col3:
            st.metric("Main Mech", profile["Main Mech"])
        with stats_col4:
            st.metric("Last Played", profile["Last Played"])

        st.markdown("---")
        row1, row2 = st.columns([2, 1])
        with row1:
            st.subheader("Match History")
            history_df = build_match_history_df(history)
            if not history_df.empty:
                st.dataframe(history_df, use_container_width=True, hide_index=True)
            else:
                st.info("No recorded matches exist for this pilot's team yet.")
        with row2:
            st.subheader("Team Roster")
            if selected_team_data:
                roster_profiles = [generate_player_profile(name, team=selected_team_data["name"], points=selected_team_data["points"]) for name in selected_team_data["players"]]
                roster_df = pd.DataFrame([{
                    "Pilot": p["Username"],
                    "Rank": p["Rank"],
                    "Rating": p["Rating"],
                    "Winrate": p["Winrate"]
                } for p in roster_profiles])
                st.dataframe(roster_df, use_container_width=True, hide_index=True)
            else:
                st.info("Free agent pilots do not currently belong to a roster.")

    else:
        selected_team = st.selectbox("Select Team:", team_names, key="profile_team")
        team_data = next((t for t in teams if t["name"] == selected_team), None)
        team_summary = get_team_summary(team_data)
        history = get_team_matches(selected_team)

        top_col, metrics_col = st.columns([1, 3])
        with top_col:
            st.image(get_avatar_url_for_team(team_data), width=170)
            new_team_avatar = st.text_input("Team image URL", value=team_data.get("avatar_url", ""), key=f"profile_team_avatar_{team_data['id']}")
            if st.button("Save Team Picture", key=f"save_profile_team_avatar_{team_data['id']}"):
                team_data["avatar_url"] = new_team_avatar.strip()
                save_teams_to_disk(st.session_state.teams)
                st.success(f"{selected_team} picture updated.")
                st.rerun()
        with metrics_col:
            st.subheader(selected_team)
            st.write(f"**Tier:** {team_data['tier']}")
            home_arena_id = team_data.get("home_arena_id")
            st.write(
                f"**Home Arena:** {get_arena_name(home_arena_id) if home_arena_id else 'Not assigned'}"
            )
            st.metric("Points", team_data["points"], delta="+10")
            st.metric("Wins", team_data["wins"])
            st.metric("Losses", team_data["losses"])
            st.metric("Roster Size", f"{len(team_data['players'])}/6")

        st.markdown("---")
        stat_row1, stat_row2, stat_row3 = st.columns(3)
        with stat_row1:
            st.metric("Avg Rating", team_summary["avg_rating"])
        with stat_row2:
            st.metric("Avg Winrate", team_summary["avg_winrate"])
        with stat_row3:
            st.metric("Total Matches", team_summary["total_wins"] + team_summary["total_losses"])

        st.markdown("---")
        st.subheader("Team Roster")
        st.dataframe(team_summary["roster_table"], use_container_width=True, hide_index=True)

        st.markdown("---")
        st.subheader("Recent Team Matches")
        history_df = build_match_history_df(history)
        if not history_df.empty:
            st.dataframe(history_df, use_container_width=True, hide_index=True)
        else:
            st.info("No recorded matches exist for this team yet.")

if False:
    with tab3:
        st.header("Statistics & Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Mech Performance")
        # Collect mechs assigned to teams (including NPC mechs)
        teams = st.session_state.teams if "teams" in st.session_state else DEFAULT_TEAMS
        mech_map = {}
        for t in teams:
            for mech in t.get("player_mechs", {}).values():
                if mech:
                    mech_map.setdefault(mech, set()).add(t["name"])
            for npc in t.get("npc_mechs", []) or []:
                if isinstance(npc, dict):
                    m = npc.get("mech") or ""
                    if m:
                        mech_map.setdefault(m, set()).add(t["name"])
                elif isinstance(npc, str) and npc:
                    mech_map.setdefault(npc, set()).add(t["name"])

        mech_rows = []
        for mech, teams_using in sorted(mech_map.items()):
            mech_rows.append({
                "Mech": mech,
                "Assigned Count": len(teams_using),
                "Teams": ", ".join(sorted(teams_using))
            })
        if mech_rows:
            mech_stats = pd.DataFrame(mech_rows)
            st.dataframe(mech_stats, use_container_width=True, hide_index=True)
        else:
            st.info("No mechs assigned to teams yet.")
    
    with col2:
        st.subheader("Arena Performance")
        maps_list = st.session_state.maps if "maps" in st.session_state else []
        matches = st.session_state.matches if "matches" in st.session_state else []
        map_rows = []
        for m in maps_list:
            name = m.get("name")
            match_count = sum(1 for mm in matches if mm.get("map") == name)
            mission_counts = {}
            for mm in matches:
                if mm.get("map") == name:
                    ms = mm.get("mission") or "Unknown"
                    mission_counts[ms] = mission_counts.get(ms, 0) + 1
            top_missions = ", ".join([f"{k}({v})" for k, v in sorted(mission_counts.items(), key=lambda x: -x[1])]) if mission_counts else ""
            map_rows.append({"Arena": name, "Matches": match_count, "Top Missions": top_missions})
        if map_rows:
            map_stats = pd.DataFrame(map_rows)
            st.dataframe(map_stats, use_container_width=True, hide_index=True)
        else:
            st.info("No arenas defined or no matches recorded yet.")
    
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Rating Over Time")
        rating_data = pd.DataFrame({
            "Days Ago": list(range(30, 0, -1)),
            "Rating": sorted([1800 + random.randint(-100, 400) for _ in range(30)])
        })
        st.line_chart(rating_data.set_index("Days Ago"))
    
    with col2:
        st.subheader("Win/Loss Distribution")
        wl_data = pd.DataFrame({
            "Result": ["Wins", "Losses"],
            "Count": [156, 96]
        })
        st.bar_chart(wl_data.set_index("Result"))

if tab2.open:
    with tab2:
        st.header("Match History")
        render_sutra_tab_divider("match-history")
    
        teams = st.session_state.teams if "teams" in st.session_state else DEFAULT_TEAMS
        team_names = [team["name"] for team in teams]

        col1, col2, col3 = st.columns(3)
        with col1:
            result_filter = st.selectbox("Result:", ["All", "Win", "Loss"], key="result_filter")
        with col2:
            team_filter = st.selectbox("Team:", ["All"] + team_names, key="match_history_team_filter")
        with col3:
            limit = st.selectbox("Show:", [5, 10, 20, 50], key="match_limit")

        matches = sorted(st.session_state.matches, key=lambda x: x.get("date", ""), reverse=True)
        if team_filter != "All":
            matches = [m for m in matches if team_filter in m.get("participants", [])]
            if result_filter == "Win":
                matches = [m for m in matches if m.get("winner") == team_filter]
            elif result_filter == "Loss":
                matches = [m for m in matches if team_filter in m.get("participants", []) and m.get("winner") != team_filter]
        elif result_filter != "All":
            st.warning("Select a specific team to filter by Win/Loss results.")
        matches = matches[:limit]

        st.markdown("---")
        if matches:
            match_df = build_match_history_df(matches)
            st.dataframe(match_df, use_container_width=True, hide_index=True)
        else:
            st.info("No recorded matches to display with the current filters.")

if is_admin and tab3.open:
    if is_admin:
        with tab3:
            st.header("Match Results Entry")
            teams = st.session_state.teams if "teams" in st.session_state else DEFAULT_TEAMS
            team_names = [team["name"] for team in teams]

            with st.expander("Miyo Discord Match Results Settings", expanded=True):
                if DEFAULT_MATCH_RESULTS_WEBHOOK:
                    st.caption("Match results and related posts use MATCH_RESULTS_WEBHOOK from Streamlit secrets.")
                else:
                    st.warning("Set MATCH_RESULTS_WEBHOOK in Streamlit secrets to enable match-result posts.")
                match_results_avatar = st.text_input(
                    "Miyo Avatar URL (optional)",
                    value=st.session_state.get("match_results_avatar", ""),
                    key="match_results_avatar"
                )

            pending_promotion_results = st.session_state.season_state.get(
                "pending_promotion_results"
            )
            if pending_promotion_results:
                if pending_promotion_results.get("discord_result_sent"):
                    st.info("Promotion results were sent; finish publishing the updated standings.")
                else:
                    st.warning(
                        "Promotion standings remain unchanged on the leaderboard until the grouped "
                        "Discord results post succeeds."
                    )
                if st.button(
                    (
                        "Complete promotion leaderboard release"
                        if pending_promotion_results.get("discord_result_sent")
                        else "Retry pending promotion results"
                    ),
                    key="retry_pending_promotion_results",
                    disabled=not DEFAULT_MATCH_RESULTS_WEBHOOK
                ):
                    posted, status = publish_pending_promotion_results(
                        DEFAULT_MATCH_RESULTS_WEBHOOK
                    )
                    if posted:
                        st.success(status)
                        st.rerun()
                    else:
                        st.error(status)

            pending_match_results = any(
                not match.get("leaderboard_released", True)
                for match in st.session_state.matches
            )
            pending_leaderboard_results = bool(
                pending_promotion_results or pending_match_results
            )
            st.markdown("---")
            st.subheader("Season Controls")
            with st.expander("New season and end-of-season flow", expanded=True):
                cs1, cs2 = st.columns(2)
                with cs1:
                    if pending_leaderboard_results:
                        st.caption("Send pending match results before starting another season.")
                    if st.button(
                        "Start New Season",
                        key="start_new_season",
                        disabled=pending_leaderboard_results
                    ):
                        reset_season()
                        st.success("New season started: wins/losses reset, ranks preserved.")
                        new_season_message = (
                            "Hey there fighters, Watchers, Fan, Investors and support teams. "
                            "The new Mara season is live, support your favorate teams and lets all cheer them to victory.\n\n"
                            + random.choice(HYPE_SALT_MESSAGES)
                        )
                        webhook_to_use = DEFAULT_MATCH_RESULTS_WEBHOOK
                        if webhook_to_use:
                            post_to_discord(
                                webhook_to_use,
                                new_season_message,
                                username="Miyo",
                                avatar_url=st.session_state.get("match_results_avatar")
                            )
                        st.rerun()
                with cs2:
                    if st.button(
                        "Prepare End of Season Pairings",
                        key="prepare_end_of_season",
                        disabled=pending_leaderboard_results
                    ):
                        st.session_state.promotion_pairings = get_promotion_pairings(st.session_state.teams)
                        if st.session_state.promotion_pairings:
                            st.success("End-of-season promotion pairings prepared.")
                            webhook_to_use = DEFAULT_MATCH_RESULTS_WEBHOOK
                            if webhook_to_use:
                                pairing_message = format_end_of_season_pairings_message(st.session_state.promotion_pairings)
                                post_to_discord(
                                    webhook_to_use,
                                    pairing_message,
                                    username="Miyo",
                                    avatar_url=st.session_state.get("match_results_avatar")
                                )
                        else:
                            st.warning("Not enough teams in adjacent ranks to prepare promotion pairings.")
                        st.rerun()

            if len(team_names) < 2:
                st.warning("Create at least two teams before recording match results.")
            else:
                participants = st.multiselect("Participating Teams", team_names, key="match_participants")
                if len(participants) >= 2:
                    winner = st.selectbox("Winning Team", participants, key="match_winner")
                    col1, col2 = st.columns(2)
                    with col1:
                        win_points = st.number_input("Winner Points Gain", value=20, step=1, key="match_win_points")
                    with col2:
                        loss_points = st.number_input("Loser Points Loss", value=-10, step=1, key="match_loss_points")
                    notes = st.text_area("Match Notes", key="match_notes")
                    # Select an arena for the match.
                    available_maps = [m.get("name") for m in st.session_state.maps] if st.session_state.get("maps") else []
                    map_choice = st.selectbox("Arena", ["None"] + available_maps, key="match_map_select")
                    # Mission selection based on the chosen arena.
                    if map_choice and map_choice != "None":
                        map_obj = get_map_by_name(map_choice)
                        objectives = map_obj.get("objectives", []) if map_obj else []
                        mission_choice = st.selectbox("Mission Type", ["None"] + objectives, key="match_mission_select")
                    else:
                        mission_choice = st.selectbox("Mission Type", ["None"], key="match_mission_select")

                    if st.button("Record Match Result", key="record_match_result"):
                        selected_map = "" if map_choice == "None" else map_choice
                        selected_mission = "" if not mission_choice or mission_choice == "None" else mission_choice
                        success, message = apply_match_result(participants, winner, win_points, loss_points, notes, map_name=selected_map, mission_name=selected_mission)
                        if success:
                            st.success(message)
                            webhook_to_use = DEFAULT_MATCH_RESULTS_WEBHOOK
                            match_record = st.session_state.matches[-1]
                            discord_success, discord_msg = post_individual_match_result(
                                match_record,
                                webhook_to_use
                            )
                            if not save_matches_to_disk(st.session_state.matches):
                                st.error("Match result was recorded, but its Discord delivery status could not be saved.")
                            if discord_success:
                                st.success("Miyo posted the match to the Discord #match-results channel.")
                            elif webhook_to_use:
                                st.error(f"Miyo failed to post to Discord: {discord_msg}")
                            else:
                                st.info(discord_msg)
                            if webhook_to_use and discord_success:
                                hype_success, hype_msg = send_hype_or_salt_messages(
                                    webhook_to_use,
                                    match_record,
                                    avatar_url=match_results_avatar
                                )
                                if hype_success:
                                    st.success(hype_msg)
                                else:
                                    st.warning(hype_msg)
                        else:
                            st.error(message)
                else:
                    st.info("Select two or more participating teams to record a match.")

            if st.session_state.get("promotion_pairings"):
                st.markdown("---")
                st.subheader("End of Season Promotion Matches")
                promotion_form = st.form("promotion_results_form")
                winner_choices = {}
                for pair in st.session_state.promotion_pairings:
                    promotion_form.write(f"**{pair['lower_team']}** ({pair['lower_rank']}) vs **{pair['higher_team']}** ({pair['higher_rank']})")
                    winner_choices[pair["pair_id"]] = promotion_form.radio(
                        "Winner", [pair["lower_team"], pair["higher_team"]], key=f"winner_{pair['pair_id']}")
                    promotion_form.markdown("---")
                apply_results = promotion_form.form_submit_button("Apply End of Season Results")
                if apply_results:
                    season_pairings = list(st.session_state.promotion_pairings)
                    summary = apply_end_of_season_results(season_pairings, winner_choices)
                    if summary:
                        for item in summary:
                            st.success(item)
                        posted, post_status = publish_pending_promotion_results(
                            DEFAULT_MATCH_RESULTS_WEBHOOK
                        )
                        if posted:
                            st.success(post_status)
                            if DEFAULT_MATCH_RESULTS_WEBHOOK:
                                hype_success, hype_msg = send_season_hype_or_salt_messages(
                                    DEFAULT_MATCH_RESULTS_WEBHOOK,
                                    season_pairings,
                                    winner_choices,
                                    st.session_state.teams
                                )
                                if hype_success:
                                    st.success(hype_msg)
                                else:
                                    st.warning(hype_msg)
                        else:
                            st.error(f"Promotion results were not released: {post_status}")
                    else:
                        st.warning("No promotion results were applied.")
                    st.rerun()

            st.markdown("---")
            st.subheader("Promotion Candidates")
            promotion_candidates = get_promotion_candidates(teams)
            promo_df = pd.DataFrame([{
                "Team": t["name"],
                "Tier": t["tier"],
                "Points": t["points"],
                "Wins": t.get("wins", 0),
                "Losses": t.get("losses", 0)
            } for t in promotion_candidates])
            st.dataframe(promo_df, use_container_width=True, hide_index=True)
            st.write(f"The top {SEASON_PROMOTION_SPOTS} teams are in line for season promotion or top-tier placement.")

            st.markdown("---")
            st.subheader("Season Match Results")
            if st.session_state.matches:
                matches_df = pd.DataFrame([{
                    "Date": m["date"],
                    "Winner": m["winner"],
                    "Participants": ", ".join(m["participants"]),
                    "Win Points": m["win_points"],
                    "Loss Points": m["loss_points"],
                    "Leaderboard": (
                        "Published" if m.get("leaderboard_released", True)
                        else "Waiting for Discord"
                    ),
                    "Notes": m.get("notes", "")
                } for m in reversed(st.session_state.matches)])
                st.dataframe(matches_df, use_container_width=True, hide_index=True)
                pending_result_posts = [
                    match for match in st.session_state.matches
                    if not match.get("leaderboard_released", True)
                    and match.get("discord_result_message")
                ]
                if pending_result_posts:
                    with st.expander("Match results awaiting Discord delivery"):
                        if not DEFAULT_MATCH_RESULTS_WEBHOOK:
                            st.caption("Configure MATCH_RESULTS_WEBHOOK in Streamlit secrets to retry these results.")
                        for match in pending_result_posts:
                            participants_text = " vs ".join(match.get("participants", []))
                            if st.button(
                                f"Retry result post · {participants_text}",
                                key=f"retry_manual_match_result_{match['id']}",
                                disabled=not DEFAULT_MATCH_RESULTS_WEBHOOK
                            ):
                                posted, status = post_individual_match_result(
                                    match,
                                    DEFAULT_MATCH_RESULTS_WEBHOOK
                                )
                                if not save_matches_to_disk(st.session_state.matches):
                                    st.error("Discord delivery status could not be saved.")
                                if posted:
                                    st.success(status)
                                    st.rerun()
                                else:
                                    st.error(status)
            else:
                st.info("No season match results recorded yet.")

if tab4.open:
    with tab4:
        st.header("Rank Information")
        render_sutra_tab_divider("rank-info")
        for rank_index, rank_name in enumerate(DISPLAY_RANK_ORDER):
            rank_info = RANKS[rank_name]
            ranked_teams = sorted(
                (team for team in st.session_state.teams if team.get("tier") == rank_name),
                key=lambda team: (-int(team.get("points", 0)), team.get("name", "").casefold())
            )
            promotion_teams = ranked_teams[:SEASON_PROMOTION_SPOTS] if rank_index > 0 else []
            demotion_teams = ranked_teams[-SEASON_PROMOTION_SPOTS:] if rank_index < len(DISPLAY_RANK_ORDER) - 1 else []
            demotion_teams.sort(key=lambda team: (int(team.get("points", 0)), team.get("name", "").casefold()))

            with st.container(border=True):
                header_col, promotion_col, demotion_col = st.columns([1, 2, 2])
                with header_col:
                    st.markdown(
                        f"<div style='font-size: 34px'>{rank_info['icon']}</div>"
                        f"<strong style='color:{rank_info['color']}'>{rank_name}</strong>",
                        unsafe_allow_html=True
                    )
                with promotion_col:
                    st.markdown("**Currently up for promotion**")
                    if promotion_teams:
                        for team in promotion_teams:
                            st.write(f"{team['name']} · {int(team.get('points', 0)):,} pts")
                    else:
                        st.caption("No promotion from the top league.")
                with demotion_col:
                    st.markdown("**Currently up for demotion**")
                    if demotion_teams:
                        for team in demotion_teams:
                            st.write(f"{team['name']} · {int(team.get('points', 0)):,} pts")
                    else:
                        st.caption("No demotion from the bottom league.")

        st.caption("Promotion and demotion candidates are based on current league points; final rank changes happen only through end-of-season matches.")

if is_admin and tab5.open:
    if is_admin:
        with tab5:
            st.header("Teams")

            # Initialize session teams storage (load from disk if present)
            if "teams" not in st.session_state:
                disk_teams = load_teams_from_disk()
                if disk_teams:
                    st.session_state.teams = disk_teams
                else:
                    st.session_state.teams = [dict(t) for t in DEFAULT_TEAMS]
            if "player_images" not in st.session_state:
                st.session_state.player_images = load_images_from_disk().get("players", {})

            st.subheader("Create New")
            with st.expander("Create a new team"):
                with st.form("create_team_form"):
                    team_name = st.text_input("Team Name")
                    starting_league = st.selectbox("Starting League", list(RANKS.keys()), index=0)
                    cols = st.columns([2, 1, 1, 1])
                    players_inputs = []
                    player_callsigns = []
                    mech_inputs = []
                    mech_name_inputs = []
                    for i in range(6):
                        with cols[0]:
                            players_inputs.append(st.text_input(f"Player {i+1}", key=f"player_input_{i}"))
                        with cols[1]:
                            player_callsigns.append(st.text_input(f"Call Sign {i+1}", key=f"player_call_sign_{i}"))
                        with cols[2]:
                            mech_inputs.append(st.selectbox(f"Mech {i+1}", MECHS, index=0, key=f"player_mech_{i}"))
                        with cols[3]:
                            mech_name_inputs.append(st.text_input(f"Mech Name {i+1}", key=f"player_mech_name_{i}"))
                    npc_mechs_text = st.text_area("NPC Mechs (one per line: Name:Type)", key="new_team_npc_mechs", height=80)
                    init_points = st.number_input("Starting Points", value=0, step=1)
                    team_logo_upload = st.file_uploader(
                        "Team logo (optional)",
                        type=["png", "jpg", "jpeg", "webp"],
                        max_upload_size=15,
                        key="new_team_logo_upload"
                    )
                    submitted = st.form_submit_button("Create Team")
                    if submitted:
                        try:
                            team_logo = uploaded_image_to_data_uri(team_logo_upload)
                        except ValueError as err:
                            st.error(str(err))
                        else:
                            tier_choice = starting_league
                            npc_mechs = []
                            for line in (npc_mechs_text or "").splitlines():
                                if not line.strip():
                                    continue
                                parts = line.split(":", 1)
                                name = parts[0].strip()
                                mech_type = parts[1].strip() if len(parts) > 1 else ""
                                npc_mechs.append({"name": name, "mech": mech_type})
                            ok = add_team(
                                team_name, tier_choice, players_inputs, mech_inputs, init_points,
                                player_callsigns, npc_mechs=npc_mechs,
                                player_mech_names=mech_name_inputs
                            )
                            if ok:
                                created_team = get_team_by_name(team_name.strip())
                                if created_team and team_logo:
                                    created_team["avatar_url"] = team_logo
                                    save_teams_to_disk(st.session_state.teams)
                                st.success(f"Team '{team_name}' created and placed in tier: {tier_choice}.")
                                st.rerun()

            st.markdown("---")
            if st.session_state.teams:
                st.subheader("Manage Teams")
                cols = st.columns([2, 1, 1])
                with cols[0]:
                    team_names = sorted(
                        (team["name"] for team in st.session_state.teams),
                        key=str.casefold
                    )
                    stored_team = st.session_state.get("manage_team_selection", team_names[0])
                    if stored_team not in team_names:
                        stored_team = team_names[0]
                    with st.popover("Find team to edit", use_container_width=True):
                        league_filter = st.selectbox(
                            "Filter by league",
                            ["All leagues", *DISPLAY_RANK_ORDER],
                            key="manage_team_league_filter"
                        )
                        team_search = st.text_input("Search team name", key="manage_team_search").strip().casefold()
                        filtered_team_names = [
                            team["name"] for team in st.session_state.teams
                            if (league_filter == "All leagues" or team.get("tier") == league_filter)
                            and team_search in team["name"].casefold()
                        ]
                        filtered_team_names.sort(key=str.casefold)
                        if filtered_team_names:
                            if st.session_state.get("manage_team_result") not in filtered_team_names:
                                st.session_state["manage_team_result"] = (
                                    stored_team if stored_team in filtered_team_names else filtered_team_names[0]
                                )
                            team_select = st.selectbox(
                                "Matching teams",
                                filtered_team_names,
                                key="manage_team_result"
                            )
                            st.session_state["manage_team_selection"] = team_select
                        else:
                            st.info("No teams match the current search and league filter.")
                            team_select = stored_team
                    team_select = st.session_state.get("manage_team_selection", team_select)
                with cols[1]:
                    pts_delta = st.number_input("Add / Remove Points", value=0, step=1, key="points_delta")
                with cols[2]:
                    apply_pts = st.button("Apply Points", key="apply_points")

                if team_select:
                    selected = get_team_by_name(team_select)
                    if selected:
                        st.markdown(f"**{selected['name']}** — Tier: {selected['tier']} — Points: {selected['points']}")
                        roster_display = ", ".join([
                            f"{name} ({get_player_mech_name(selected, name) or 'Unnamed mech'} · {get_player_mech(selected, name)})"
                            for name in selected["players"]
                        ])
                        st.write(f"Players ({len(selected['players'])}/6): {roster_display}")
                        st.write(f"Wins: {selected['wins']}  Losses: {selected['losses']}")

                        st.markdown("---")
                        st.subheader("Edit Team")
                        st.caption("League changes are locked and occur only through end-of-season promotion matches.")

                        available_team_arenas = {
                            str(arena["id"]): arena
                            for arena in st.session_state.maps
                            if arena.get("id") and arena.get("name")
                        }
                        home_arena_options = ["", *available_team_arenas]
                        home_arena_widget_key = f"edit_team_home_arena_{selected['id']}"
                        if (
                            home_arena_widget_key not in st.session_state
                            or st.session_state[home_arena_widget_key] not in home_arena_options
                        ):
                            saved_home_arena_id = str(selected.get("home_arena_id", ""))
                            st.session_state[home_arena_widget_key] = (
                                saved_home_arena_id
                                if saved_home_arena_id in available_team_arenas else ""
                            )

                        with st.form(f"edit_team_form_{selected['id']}"):
                            st.caption("Press Enter while editing to save team changes.")
                            edit_name = st.text_input("Team Name", selected["name"], key=f"edit_team_name_{selected['id']}")
                            edit_points = st.number_input("Team Points", value=selected["points"], step=1, key=f"edit_team_points_{selected['id']}")
                            if available_team_arenas:
                                st.selectbox(
                                    "Home Arena",
                                    home_arena_options,
                                    key=home_arena_widget_key,
                                    format_func=lambda arena_id: (
                                        "Not assigned"
                                        if not arena_id else available_team_arenas[arena_id]["name"]
                                    )
                                )
                            else:
                                st.caption("Create an arena in the Arenas tab to assign a home arena.")
                            player_cols = st.columns([2, 1, 1, 1])
                            edited_players = []
                            edited_mechs = {}
                            edited_mech_names = {}
                            edited_callsigns = {}
                            for i in range(6):
                                current_player = selected["players"][i] if i < len(selected["players"]) else ""
                                current_mech = get_player_mech(selected, current_player) or MECHS[0]
                                current_mech_name = get_player_mech_name(selected, current_player) if current_player else ""
                                current_callsign = selected.get("player_callsigns", {}).get(current_player, "") if current_player else ""
                                with player_cols[0]:
                                    player_name = st.text_input(f"Player {i+1}", value=current_player, key=f"edit_player_name_{selected['id']}_{i}")
                                with player_cols[1]:
                                    player_callsign = st.text_input(f"Call Sign {i+1}", value=current_callsign, key=f"edit_player_call_sign_{selected['id']}_{i}")
                                with player_cols[2]:
                                    player_mech = st.selectbox(f"Mech {i+1}", MECHS, index=MECHS.index(current_mech) if current_mech in MECHS else 0, key=f"edit_player_mech_{selected['id']}_{i}")
                                with player_cols[3]:
                                    player_mech_name = st.text_input(
                                        f"Mech Name {i+1}",
                                        value=current_mech_name,
                                        key=f"edit_player_mech_name_{selected['id']}_{i}"
                                    )
                                if player_name.strip():
                                    edited_players.append(player_name.strip())
                                    edited_mechs[player_name.strip()] = player_mech
                                    edited_mech_names[player_name.strip()] = player_mech_name.strip()
                                    edited_callsigns[player_name.strip()] = player_callsign.strip()

                            existing_npc_lines = []
                            for npc in selected.get("npc_mechs", []):
                                if isinstance(npc, dict):
                                    existing_npc_lines.append(f"{npc.get('name','')}: {npc.get('mech','')}")
                                else:
                                    existing_npc_lines.append(str(npc))
                            npc_mechs_text = st.text_area("NPC Mechs (one per line: Name:Type)", value="\n".join(existing_npc_lines), key=f"edit_npc_mechs_{selected['id']}")

                            save_team_changes = st.form_submit_button("Save Team Changes")

                        if save_team_changes:
                            if not edit_name.strip():
                                st.error("Team name cannot be empty.")
                            elif any(t["name"].lower() == edit_name.strip().lower() and t["id"] != selected["id"] for t in st.session_state.teams):
                                st.error("Another team already uses that name.")
                            else:
                                npc_mechs_list = []
                                for line in (npc_mechs_text or "").splitlines():
                                    if not line.strip():
                                        continue
                                    parts = line.split(":", 1)
                                    n = parts[0].strip()
                                    m = parts[1].strip() if len(parts) > 1 else ""
                                    npc_mechs_list.append({"name": n, "mech": m})
                                team_updated = update_team(
                                    selected["id"],
                                    name=edit_name.strip(),
                                    points=edit_points,
                                    players=edited_players,
                                    player_mechs=edited_mechs,
                                    player_mech_names=edited_mech_names,
                                    player_callsigns=edited_callsigns,
                                    npc_mechs=npc_mechs_list,
                                    home_arena_id=(
                                        st.session_state[home_arena_widget_key]
                                        if available_team_arenas else None
                                    )
                                )
                                if team_updated:
                                    show_save_confirmation("Team changes saved successfully.")
                                    st.rerun()
                                else:
                                    st.error("Team changes could not be saved.")

                        st.markdown("---")
                        st.subheader("NPC Team Sponsorships")
                        npc_pilot_options = {}
                        if selected["name"].casefold() != "suvara six":
                            npc_pilot_names = [
                                str(name).strip()
                                for name in selected.get("players", [])
                                if str(name).strip()
                            ]
                            npc_pilot_names.extend(
                                str(npc.get("name", "")).strip()
                                for npc in selected.get("npc_mechs", []) or []
                                if isinstance(npc, dict) and str(npc.get("name", "")).strip()
                            )
                            for npc_name in npc_pilot_names:
                                npc_pilot_options[
                                    f"npc:{selected.get('id', '')}:{npc_name.casefold()}"
                                ] = npc_name

                        if selected["name"].casefold() == "suvara six":
                            st.caption("NPC sponsorships are available for teams other than Suvara Six.")
                        elif not npc_pilot_options:
                            st.caption("Add pilot names to this team's roster in Edit Team to assign sponsorships.")
                        else:
                            npc_pilot_widget_key = f"npc_sponsorship_pilot_{selected['id']}"
                            if (
                                npc_pilot_widget_key not in st.session_state
                                or st.session_state[npc_pilot_widget_key] not in npc_pilot_options
                            ):
                                st.session_state[npc_pilot_widget_key] = next(iter(npc_pilot_options))
                            npc_pilot_labels = {
                                recipient: pilot_name
                                for recipient, pilot_name in npc_pilot_options.items()
                            }
                            selected_npc_recipient = st.selectbox(
                                "NPC pilot",
                                list(npc_pilot_options),
                                format_func=lambda recipient: npc_pilot_labels[recipient],
                                key=npc_pilot_widget_key
                            )
                            selected_npc_name = npc_pilot_options[selected_npc_recipient]
                            configured_npc_brands = {
                                str(brand.get("name", "")): brand
                                for brand in st.session_state.brands
                                if brand.get("name")
                            }
                            npc_brand_choice = st.selectbox(
                                "Sponsoring brand",
                                ["Choose a brand", *configured_npc_brands, "Custom brand"],
                                key=f"npc_sponsorship_brand_{selected['id']}"
                            )
                            selected_npc_brand = configured_npc_brands.get(npc_brand_choice)
                            with st.form(f"add_npc_sponsorship_{selected['id']}"):
                                if selected_npc_brand:
                                    npc_company = selected_npc_brand["name"]
                                    st.caption(f"Sponsorship from {npc_company}")
                                elif npc_brand_choice == "Custom brand":
                                    npc_company = st.text_input(
                                        "Company",
                                        key=f"npc_sponsorship_company_{selected['id']}"
                                    )
                                else:
                                    npc_company = ""
                                    st.caption("Choose a brand or select Custom brand.")
                                npc_benefit = st.text_area(
                                    "Sponsorship benefit",
                                    key=f"npc_sponsorship_benefit_{selected['id']}"
                                )
                                npc_sponsorship_length = st.text_input(
                                    "Length",
                                    placeholder="For example: 3 months or one season",
                                    key=f"npc_sponsorship_length_{selected['id']}"
                                )
                                npc_expires_on = st.date_input(
                                    "Expires on",
                                    value=datetime.now().date() + timedelta(days=30),
                                    min_value=datetime.now().date(),
                                    key=f"npc_sponsorship_expiration_{selected['id']}"
                                )
                                npc_sponsorship_arenas = {
                                    "No arena access": "",
                                    **{
                                        str(arena.get("name", f"Unnamed arena {index + 1}")):
                                        str(arena.get("id", ""))
                                        for index, arena in enumerate(st.session_state.maps)
                                        if arena.get("id") and arena.get("name")
                                    }
                                }
                                npc_arena_name = st.selectbox(
                                    "Arena included (optional)",
                                    list(npc_sponsorship_arenas),
                                    key=f"npc_sponsorship_arena_{selected['id']}"
                                )
                                add_npc_sponsorship = st.form_submit_button("Add Sponsorship")

                            if add_npc_sponsorship:
                                if npc_brand_choice == "Choose a brand":
                                    st.error("Choose a brand for this sponsorship.")
                                elif not npc_company.strip() or not npc_benefit.strip() or not npc_sponsorship_length.strip():
                                    st.error("Company, benefit, and length are all required.")
                                else:
                                    sent_at = datetime.now().isoformat()
                                    npc_offer = {
                                        "id": f"sponsorship_{datetime.now().strftime('%Y%m%d%H%M%S%f')}_npc",
                                        "recipient": selected_npc_recipient,
                                        "pilot": selected_npc_name,
                                        "team": selected["name"],
                                        "npc_team_id": str(selected.get("id", "")),
                                        "company": npc_company.strip(),
                                        "brand_id": str(selected_npc_brand.get("id", "")) if selected_npc_brand else "",
                                        "benefit": npc_benefit.strip(),
                                        "length": npc_sponsorship_length.strip(),
                                        "expires_on": npc_expires_on.isoformat(),
                                        "arena_id": npc_sponsorship_arenas[npc_arena_name],
                                        "status": "accepted",
                                        "sent_at": sent_at,
                                        "responded_at": sent_at
                                    }
                                    st.session_state.sponsorship_offers.append(npc_offer)
                                    if save_management_data(
                                        SPONSORSHIPS_FILE,
                                        st.session_state.sponsorship_offers,
                                        "sponsorship offers"
                                    ):
                                        st.success(f"Added sponsorship for {selected_npc_name}.")
                                        record_sponsorship_acceptance_notice(npc_offer)
                                        st.rerun()
                                    else:
                                        st.session_state.sponsorship_offers.pop()

                            npc_sponsorships = [
                                offer for offer in st.session_state.sponsorship_offers
                                if offer.get("recipient") == selected_npc_recipient
                            ]
                            st.markdown(f"**Active sponsorships for {selected_npc_name}**")
                            if npc_sponsorships:
                                for offer in npc_sponsorships:
                                    render_sponsorship_card(offer)
                            else:
                                st.caption("No sponsorships assigned.")

                        st.markdown("---")
                        st.subheader("Team Picture")
                        selected_team_avatar = get_avatar_url_for_team(selected)
                        st.image(selected_team_avatar, width=120)
                        new_team_avatar = st.file_uploader(
                            "Upload a replacement team logo",
                            type=["png", "jpg", "jpeg", "webp"],
                            max_upload_size=15,
                            key=f"team_avatar_{selected['id']}"
                        )
                        if st.button("Save Team Picture", key=f"save_team_avatar_{selected['id']}"):
                            try:
                                team_avatar_uri = uploaded_image_to_data_uri(new_team_avatar)
                            except ValueError as err:
                                st.error(str(err))
                            else:
                                if not team_avatar_uri:
                                    st.warning("Choose an image to upload first.")
                                else:
                                    selected["avatar_url"] = team_avatar_uri
                                    if save_teams_to_disk(st.session_state.teams):
                                        show_save_confirmation("Team picture saved.")
                                        st.rerun()
                                    else:
                                        st.error("Team picture could not be saved.")

                        st.markdown("---")
                        st.subheader("Player Avatars")
                        for player in selected["players"]:
                            mech_choice = get_player_mech(selected, player) or MECHS[0]
                            mech_name = get_player_mech_name(selected, player)
                            player_avatar = get_avatar_url_for_player(player)
                            mech_label = f"{mech_name} · {mech_choice}" if mech_name else mech_choice
                            st.write(f"**{player}** — {mech_label}")
                            st.image(player_avatar, width=90)
                            new_player_avatar = st.file_uploader(
                                "Upload a player portrait",
                                type=["png", "jpg", "jpeg", "webp"],
                                max_upload_size=15,
                                key=f"player_avatar_{player}_{selected['id']}"
                            )
                            new_player_mech = st.selectbox("Select Mech", MECHS, index=MECHS.index(mech_choice) if mech_choice in MECHS else 0, key=f"player_mech_select_{player}_{selected['id']}")
                            if st.button(f"Save {player} Settings", key=f"save_player_settings_{player}_{selected['id']}"):
                                try:
                                    player_avatar_uri = uploaded_image_to_data_uri(new_player_avatar)
                                except ValueError as err:
                                    st.error(str(err))
                                else:
                                    if player_avatar_uri:
                                        st.session_state.player_images[player] = player_avatar_uri
                                    selected.setdefault("player_mechs", {})[player] = new_player_mech
                                    images_saved = save_player_images_to_disk(st.session_state.player_images)
                                    teams_saved = save_teams_to_disk(st.session_state.teams)
                                    if images_saved and teams_saved:
                                        show_save_confirmation(f"Saved {player} settings.")
                                        st.rerun()
                                    else:
                                        st.error(f"{player} picture and mech could not both be saved.")

                        col1, col2, col3 = st.columns(3)
                        with col1:
                            add_pts = st.button("+ Points", key=f"add_{selected['id']}")
                        with col2:
                            sub_pts = st.button("- Points", key=f"sub_{selected['id']}")
                        with col3:
                            remove_team = st.button("Delete Team", key=f"del_{selected['id']}")

                        if apply_pts and pts_delta != 0:
                            update_team_points(selected["id"], pts_delta)
                            st.rerun()

                        if add_pts:
                            delta = st.number_input("Points to add", value=1, min_value=1, step=1, key=f"add_val_{selected['id']}")
                            update_team_points(selected["id"], delta)
                            st.rerun()

                        if sub_pts:
                            delta = st.number_input("Points to remove", value=1, min_value=1, step=1, key=f"sub_val_{selected['id']}")
                            update_team_points(selected["id"], -delta)
                            st.rerun()

                        if remove_team:
                            delete_team(selected["id"])
                            st.success(f"Team {selected['name']} deleted.")
                            st.rerun()

                st.markdown("---")
                st.subheader("Transfer Pilots")
                team_names = [t["name"] for t in st.session_state.teams]
                source_team_name = st.selectbox("Source Team", team_names, key="source_team")
                source_team = get_team_by_name(source_team_name)
                transfer_success = False

                if source_team:
                    target_names = [name for name in team_names if name != source_team_name]
                    if target_names:
                        pilot_to_move = st.selectbox("Pilot to move", source_team["players"], key="pilot_to_move")
                        target_team_name = st.selectbox("Destination Team", target_names, key="target_team")
                        if st.button("Move Pilot", key="move_pilot"):
                            if move_pilot(pilot_to_move, source_team_name, target_team_name):
                                st.success(f"Moved {pilot_to_move} from {source_team_name} to {target_team_name}.")
                                st.rerun()
                            else:
                                st.error("Unable to move pilot. Ensure the destination team has fewer than 6 pilots.")
                    else:
                        st.info("Add a second team to enable pilot transfers.")

                st.markdown("---")
                st.subheader("Team Cleanup")
                st.caption("Bulk remove teams permanently without editing JSON files.")
                team_cleanup_ids = []
                team_cleanup_labels = [f"{t['name']} ({t.get('id', '')})" for t in st.session_state.teams]
                selected_cleanup_labels = st.multiselect(
                    "Select teams to permanently delete",
                    team_cleanup_labels,
                    key="team_cleanup_selection",
                )
                for label in selected_cleanup_labels:
                    if "(" in label and label.endswith(")"):
                        team_cleanup_ids.append(label.rsplit("(", 1)[-1].rstrip(")").strip())
                if st.button("Delete Selected Teams Permanently", key="team_cleanup_delete_btn"):
                    if not team_cleanup_ids:
                        st.warning("Select at least one team to delete.")
                    else:
                        deleted = load_deleted_teams_from_disk()
                        id_set = set(team_cleanup_ids)
                        removed = 0
                        remaining = []
                        for team in st.session_state.teams:
                            team_id = str(team.get("id", "")).strip()
                            if team_id in id_set:
                                removed += 1
                                team_name = str(team.get("name", "")).strip().lower()
                                if team_name and team_name not in deleted.get("names", []):
                                    deleted.setdefault("names", []).append(team_name)
                                if team_id and team_id not in deleted.get("ids", []):
                                    deleted.setdefault("ids", []).append(team_id)
                            else:
                                remaining.append(team)

                        if removed > 0:
                            save_deleted_teams_to_disk(deleted)
                            st.session_state.teams = remaining
                            save_teams_to_disk(st.session_state.teams)
                            st.success(f"Deleted {removed} team(s) permanently.")
                            st.rerun()
                        else:
                            st.info("No teams were deleted.")

                st.markdown("---")
                st.subheader("Download / Upload JSONs")
                backup_col1, backup_col2 = st.columns(2)
                with backup_col1:
                    st.caption("Export and restore player roster data (teams and player images).")
                    players_backup_payload = {
                        "exported_at": datetime.now().isoformat(),
                        "teams": st.session_state.teams,
                        "player_images": st.session_state.player_images,
                    }
                    st.download_button(
                        "Download Players Backup (JSON)",
                        data=json.dumps(players_backup_payload, ensure_ascii=False, indent=2),
                        file_name=f"players_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json",
                        key="download_players_backup",
                    )
                    players_backup_upload = st.file_uploader(
                        "Upload Players Backup JSON",
                        type=["json"],
                        key="upload_players_backup",
                    )
                    if st.button("Restore Players Backup", key="restore_players_backup"):
                        if not players_backup_upload:
                            st.error("Choose a players backup JSON file first.")
                        else:
                            payload, parse_error = parse_uploaded_json_file(players_backup_upload)
                            if parse_error:
                                st.error(f"Could not read that players backup file as valid JSON. {parse_error}")
                            else:
                                restored, restore_msg = restore_players_backup(payload)
                                if restored:
                                    st.success(restore_msg)
                                    st.rerun()
                                else:
                                    st.error(restore_msg)

                with backup_col2:
                    st.caption("Export and restore match history data.")
                    matches_backup_payload = {
                        "exported_at": datetime.now().isoformat(),
                        "matches": st.session_state.matches,
                    }
                    st.download_button(
                        "Download Matches Backup (JSON)",
                        data=json.dumps(matches_backup_payload, ensure_ascii=False, indent=2),
                        file_name=f"matches_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json",
                        key="download_matches_backup",
                    )
                    matches_backup_upload = st.file_uploader(
                        "Upload Matches Backup JSON",
                        type=["json"],
                        key="upload_matches_backup",
                    )
                    if st.button("Restore Matches Backup", key="restore_matches_backup"):
                        if not matches_backup_upload:
                            st.error("Choose a matches backup JSON file first.")
                        else:
                            payload, parse_error = parse_uploaded_json_file(matches_backup_upload)
                            if parse_error:
                                st.error(f"Could not read that matches backup file as valid JSON. {parse_error}")
                            else:
                                restored, restore_msg = restore_matches_backup(payload)
                                if restored:
                                    st.success(restore_msg)
                                    st.rerun()
                                else:
                                    st.error(restore_msg)

                st.markdown("---")
                st.subheader("Import Lancer / Obsidian")
                uploaded_files = st.file_uploader(
                    "Upload team/pilot JSON or Obsidian markdown files",
                    type=["json", "md", "markdown", "txt"],
                    accept_multiple_files=True,
                    key="import_files",
                )
                if uploaded_files:
                    st.caption("Files are staged. Click import once to add them.")
                    if st.button("Import Uploaded Team Files", key="import_uploaded_team_files"):
                        imported_teams = import_teams_from_files(uploaded_files)
                        if imported_teams:
                            existing_names = [t["name"] for t in st.session_state.teams]
                            deleted_name_set = get_deleted_team_name_set()
                            added = 0
                            skipped_deleted = 0
                            for imported_team in imported_teams:
                                imported_name = str(imported_team.get("name", "")).strip().lower()
                                if imported_name and imported_name in deleted_name_set:
                                    skipped_deleted += 1
                                    continue
                                padded_groups = pad_or_split_team(imported_team)
                                for group in padded_groups:
                                    group_name_base = str(group.get("name", "")).strip().lower()
                                    if group_name_base and group_name_base in deleted_name_set:
                                        skipped_deleted += 1
                                        continue
                                    group_name = normalize_import_team_name(group["name"], existing_names)
                                    existing_names.append(group_name)
                                    team = {
                                        "id": generate_team_id(st.session_state.teams),
                                        "name": group_name,
                                        "tier": get_rank(group.get("points", 0) or 0),
                                        "points": int(group.get("points", 0) or 0),
                                        "wins": 0,
                                        "losses": 0,
                                        "created": datetime.now().isoformat(),
                                        "players": group["players"],
                                        "player_mechs": group.get("player_mechs", {}),
                                        "player_mech_names": group.get("player_mech_names", {}),
                                        "avatar_url": "",
                                    }
                                    st.session_state.teams.append(team)
                                    added += 1
                            save_teams_to_disk(st.session_state.teams)
                            if skipped_deleted:
                                st.warning(f"Skipped {skipped_deleted} deleted team(s) from import.")
                            st.success(f"Imported {added} team(s) from uploaded files.")
                        else:
                            st.warning("No valid teams found in the uploaded files.")

                st.markdown("---")
                st.subheader("Pilot Stats")
                all_pilots = sorted([player for t in st.session_state.teams for player in t["players"]])
                if all_pilots:
                    selected_pilot = st.selectbox("Select Pilot", all_pilots, key="selected_pilot")
                    pilot_team = next((t for t in st.session_state.teams if selected_pilot in t["players"]), None)
                    profile = generate_player_profile(
                        selected_pilot,
                        team=pilot_team["name"] if pilot_team else None,
                        points=pilot_team["points"] if pilot_team else 0,
                        mech=get_player_mech(pilot_team, selected_pilot) if pilot_team else None
                    )
                    if profile:
                        pilot_avatar = get_avatar_url_for_player(selected_pilot)
                        with st.expander("Pilot Picture", expanded=True):
                            st.image(pilot_avatar, width=140)
                            new_avatar = st.file_uploader(
                                "Upload player portrait",
                                type=["png", "jpg", "jpeg", "webp"],
                                max_upload_size=15,
                                key=f"profile_player_avatar_{selected_pilot}"
                            )
                            if st.button("Save Pilot Picture", key=f"save_profile_player_avatar_{selected_pilot}"):
                                try:
                                    avatar_uri = uploaded_image_to_data_uri(new_avatar)
                                except ValueError as err:
                                    st.error(str(err))
                                else:
                                    if not avatar_uri:
                                        st.warning("Choose an image to upload first.")
                                    else:
                                        st.session_state.player_images[selected_pilot] = avatar_uri
                                        if save_player_images_to_disk(st.session_state.player_images):
                                            show_save_confirmation(f"{selected_pilot} picture saved.")
                                            st.rerun()
                                        else:
                                            st.error(f"{selected_pilot} picture could not be saved.")

                        pcol1, pcol2, pcol3, pcol4 = st.columns(4)
                        with pcol1:
                            st.metric("Rating", profile["Rating"])
                        with pcol2:
                            st.metric("Rank", f"{RANKS[profile['Rank']]['icon']} {profile['Rank']}")
                        with pcol3:
                            st.metric("Wins", profile["Wins"])
                        with pcol4:
                            st.metric("Losses", profile["Losses"])

                        st.write(f"**Team:** {profile['Team']}")
                        if pilot_team:
                            home_arena_id = pilot_team.get("home_arena_id")
                            st.write(
                                f"**Home Arena:** "
                                f"{get_arena_name(home_arena_id) if home_arena_id else 'Not assigned'}"
                            )
                        st.write(f"**Main Mech:** {profile['Main Mech']}")
                        if pilot_team:
                            mech_name = get_player_mech_name(pilot_team, selected_pilot)
                            st.write(f"**Mech Name:** {mech_name or 'Not assigned'}")
                        st.write(f"**Win Rate:** {profile['Winrate']}")
                        st.write(f"**Last Played:** {profile['Last Played']}")

                        st.markdown("---")
                        st.subheader("Recent Team Matches")
                        history = get_team_matches(pilot_team["name"]) if pilot_team else []
                        history_df = build_match_history_df(history)
                        if not history_df.empty:
                            st.dataframe(history_df, use_container_width=True, hide_index=True)
                        else:
                            st.info("No recorded matches exist for this pilot's team yet.")
                else:
                    st.info("No pilots have been assigned to teams yet.")
            else:
                st.info("No teams to manage yet. Create one using the form above.")

if is_admin and tab_pilot_stats and tab_pilot_stats.open:
    with tab_pilot_stats:
        st.header("Pilot Stats")
        pilot_accounts = account_pilot_options(accounts)
        if not pilot_accounts:
            st.info("No pilot accounts are configured.")
        else:
            pilot_accounts_by_username = {
                username: account for username, account in pilot_accounts
            }
            selected_username = st.selectbox(
                "Select a pilot",
                list(pilot_accounts_by_username),
                format_func=lambda username: (
                    f"{pilot_accounts_by_username[username].get('pilot') or username} · {username}"
                ),
                key="admin_pilot_stats_selection"
            )
            selected_account = dict(pilot_accounts_by_username[selected_username])
            selected_account.setdefault("pilot", selected_username)
            selected_account.setdefault("roster_name", selected_account.get("pilot", selected_username))
            selected_account["username"] = selected_username
            render_pilot_profile(selected_account)

if is_admin and tab6.open:
    if is_admin:
        with tab6:
            st.header("Arena Creator & Library")
            maps = st.session_state.maps if "maps" in st.session_state else []
            map_names = [m["name"] for m in maps]
            col1, col2 = st.columns([1, 2])
            with col1:
                st.subheader("Create / Import Arenas")
                with st.form("create_map_form"):
                    map_name = st.text_input("Arena Name", key="new_map_name")
                    map_description = st.text_area("Description", key="new_map_description", height=120)
                    objective_1 = st.text_input("Mission Objective 1", key="new_map_obj_1")
                    objective_2 = st.text_input("Mission Objective 2", key="new_map_obj_2")
                    objective_3 = st.text_input("Mission Objective 3", key="new_map_obj_3")
                    map_image_upload = st.file_uploader(
                        "Arena image (optional)",
                        type=["png", "jpg", "jpeg", "webp"],
                        max_upload_size=15,
                        key="new_map_image_upload"
                    )
                    deployment_image_upload = st.file_uploader(
                        "Deployment plan image (optional)",
                        type=["png", "jpg", "jpeg", "webp"],
                        max_upload_size=15,
                        key="new_map_deployment_upload"
                    )
                    special_reaction = st.text_input("Special Reaction", key="new_map_special_reaction")
                    environment = st.text_input("Environment", key="new_map_environment")
                    create_map = st.form_submit_button("Create Arena")
                    if create_map:
                        objectives = [objective_1, objective_2, objective_3]
                        try:
                            map_image_uri = uploaded_image_to_data_uri(map_image_upload) or ""
                            deployment_image_uri = uploaded_image_to_data_uri(deployment_image_upload) or ""
                        except ValueError as err:
                            st.error(str(err))
                        else:
                            success = add_map(
                                map_name, map_description, objectives, map_image_uri,
                                deployment_image_uri, special_reaction, environment
                            )
                            if success:
                                st.success(f"Arena '{map_name}' saved.")
                                st.rerun()
                            else:
                                st.error("Arena name is required and must be unique.")

                st.markdown("---")
                st.subheader("Import Arena JSON")
                uploaded_map_files = st.file_uploader(
                    "Upload Comp Com or arena JSON files",
                    type=["json"],
                    accept_multiple_files=True,
                    key="import_map_files"
                )
                if uploaded_map_files:
                    imported_maps = import_maps_from_files(uploaded_map_files)
                    imported_count = 0
                    for imported_map in imported_maps:
                        if imported_map["name"] and not any(m["name"].lower() == imported_map["name"].lower() for m in st.session_state.maps):
                            st.session_state.maps.append({
                                "id": f"map_{len(st.session_state.maps) + 1}",
                                **imported_map
                            })
                            imported_count += 1
                    if imported_count > 0:
                        save_maps_to_disk(st.session_state.maps)
                        st.success(f"Imported {imported_count} arena(s) from JSON.")
                        st.experimental_rerun()
                    else:
                        st.warning("No valid new arenas were found in uploaded files.")

            with col2:
                st.subheader("Arena Library")
                if maps:
                    selected_arena_name = st.selectbox("Select Arena", ["New Arena"] + map_names, key="selected_arena_name")
                    if selected_arena_name and selected_arena_name != "New Arena":
                        selected_map = get_map_by_name(selected_arena_name)
                        if selected_map:
                            st.markdown(f"### {selected_map['name']}")
                            if selected_map.get("image_url"):
                                st.image(selected_map["image_url"], caption="Arena Image", use_column_width=True)
                            if selected_map.get("deployment_image_url"):
                                st.image(selected_map["deployment_image_url"], caption="Deployment Plan", use_column_width=True)
                            st.markdown("**Description**")
                            st.write(selected_map.get("description", "No description provided."))
                            st.markdown("**Mission Objectives**")
                            if selected_map.get("objectives"):
                                for idx, objective in enumerate(selected_map["objectives"], 1):
                                    st.write(f"{idx}. {objective}")
                            else:
                                st.write("No objectives set.")
                            st.markdown("**Special Reaction**")
                            st.write(selected_map.get("special_reaction", "None"))
                            st.markdown("**Environment**")
                            st.write(selected_map.get("environment", "Unknown"))
                            with st.form(f"edit_map_form_{selected_map['id']}"):
                                edited_map_name = st.text_input(
                                    "Arena name",
                                    value=selected_map.get("name", ""),
                                    key=f"edit_map_name_{selected_map['id']}"
                                )
                                edited_map_description = st.text_area(
                                    "Description",
                                    value=selected_map.get("description", ""),
                                    key=f"edit_map_description_{selected_map['id']}"
                                )
                                edited_map_objectives = st.text_area(
                                    "Mission objectives (one per line)",
                                    value="\n".join(selected_map.get("objectives", [])),
                                    key=f"edit_map_objectives_{selected_map['id']}"
                                )
                                edited_map_special_reaction = st.text_input(
                                    "Special reaction",
                                    value=selected_map.get("special_reaction", ""),
                                    key=f"edit_map_special_reaction_{selected_map['id']}"
                                )
                                edited_map_environment = st.text_input(
                                    "Environment",
                                    value=selected_map.get("environment", ""),
                                    key=f"edit_map_environment_{selected_map['id']}"
                                )
                                replacement_map_image = st.file_uploader(
                                    "Replace arena image (optional)",
                                    type=["png", "jpg", "jpeg", "webp"],
                                    max_upload_size=15,
                                    key=f"replace_map_image_{selected_map['id']}"
                                )
                                replacement_deployment_image = st.file_uploader(
                                    "Replace deployment image (optional)",
                                    type=["png", "jpg", "jpeg", "webp"],
                                    max_upload_size=15,
                                    key=f"replace_deployment_image_{selected_map['id']}"
                                )
                                save_map_changes = st.form_submit_button("Save Arena Details")
                            if save_map_changes:
                                if not edited_map_name.strip():
                                    st.error("Arena name cannot be blank.")
                                elif any(
                                    other_map.get("id") != selected_map["id"]
                                    and other_map.get("name", "").casefold() == edited_map_name.strip().casefold()
                                    for other_map in st.session_state.maps
                                ):
                                    st.error("Another arena already uses that name.")
                                else:
                                    try:
                                        replacement_map_uri = uploaded_image_to_data_uri(replacement_map_image)
                                        replacement_deployment_uri = uploaded_image_to_data_uri(replacement_deployment_image)
                                    except ValueError as err:
                                        st.error(str(err))
                                    else:
                                        if update_map(
                                            selected_map["id"],
                                            name=edited_map_name,
                                            description=edited_map_description,
                                            objectives=edited_map_objectives.splitlines(),
                                            image_url=replacement_map_uri,
                                            deployment_image_url=replacement_deployment_uri,
                                            special_reaction=edited_map_special_reaction,
                                            environment=edited_map_environment
                                        ):
                                            show_save_confirmation("Arena details saved.")
                                            st.rerun()
                                        else:
                                            st.error("Arena details could not be saved.")
                            if st.button("Delete Arena", key=f"delete_map_{selected_map['id']}"):
                                if delete_map(selected_map["id"]):
                                    st.success("Arena deleted.")
                                    st.experimental_rerun()
                                else:
                                    st.error("Unable to delete arena.")
                else:
                    st.info("No arenas created yet. Use the form on the left to add one.")

if is_admin and tab7.open:
    if is_admin:
        with tab7:
            st.header("Security Work")
            teams = st.session_state.teams if "teams" in st.session_state else DEFAULT_TEAMS
            team_names = [team["name"] for team in teams]
            pilot_names = [pilot["Username"] for pilot in get_all_pilots()]

            with st.expander("SPC Discord Settings", expanded=True):
                if DEFAULT_SECURITY_WORK_WEBHOOK:
                    st.caption("Security work reports use SECURITY_WORK_WEBHOOK from Streamlit secrets.")
                else:
                    st.warning("Set SECURITY_WORK_WEBHOOK in Streamlit secrets to enable security-work posts.")
                st.image(str(SECURITY_WORK_LOGO_PATH), width=110)
                st.caption("Security work reports post as SPC with this logo.")

            st.subheader("Log Security Mission")
            season_credit_team = next(
                (team for team in teams if team.get("name", "").casefold() == "suvara six"),
                None
            )
            season_credit_options = ["None"]
            if season_credit_team:
                season_credit_options.append(season_credit_team["name"])
            if st.session_state.pop("reset_security_capacity_inputs", False):
                st.session_state["security_season_credit_target"] = "None"
                st.session_state["security_matches_removed"] = 0
                st.session_state["security_sprints_removed"] = 0
                st.session_state["security_legs_removed"] = 0
            with st.form("security_work_form"):
                mission_name = st.text_input("Mission Name", key="security_mission_name")
                mission_description = st.text_area("Mission Description", key="security_mission_description", height=120)
                work_details = st.text_area("Work Completed", key="security_work_details", height=120)
                tupperbox_prefix = st.text_input(
                    "Tupperbox command prefix (optional)",
                    help="This text is placed at the start of the Discord report.",
                    key="security_tupperbox_prefix"
                )
                involved_teams = st.multiselect("Teams Involved", team_names, key="security_involved_teams")
                involved_pilots = st.multiselect("Pilots Involved", pilot_names, key="security_involved_pilots")

                pcol1, pcol2 = st.columns(2)
                with pcol1:
                    team_points = st.number_input("League Points Per Team", value=0, step=1, key="security_team_points")
                with pcol2:
                    pilot_points = st.number_input("League Points Per Pilot", value=0, step=1, key="security_pilot_points")

                st.markdown("**Season capacity adjustment**")
                st.caption(
                    "Removing season capacity awards 10 points per match-equivalent to Suvara Six. "
                    "Capacity is removed from the earliest eligible unplayed slots first."
                )
                season_credit_target = st.selectbox(
                    "Team receiving season credit",
                    season_credit_options,
                    key="security_season_credit_target"
                )
                capacity_cols = st.columns(3)
                season_matches_removed = capacity_cols[0].number_input(
                    "Matches removed",
                    min_value=0,
                    max_value=MATCHES_PER_SEASON,
                    value=0,
                    step=1,
                    key="security_matches_removed"
                )
                season_sprints_removed = capacity_cols[1].number_input(
                    "Sprints removed",
                    min_value=0,
                    max_value=SEASON_LEGS * SPRINTS_PER_LEG,
                    value=0,
                    step=1,
                    key="security_sprints_removed"
                )
                season_legs_removed = capacity_cols[2].number_input(
                    "Legs removed",
                    min_value=0,
                    max_value=SEASON_LEGS,
                    value=0,
                    step=1,
                    key="security_legs_removed"
                )

                submit_security = st.form_submit_button("Submit Mission To Security Work History")
                if submit_security:
                    if not mission_name.strip():
                        st.error("Mission name is required.")
                    elif not mission_description.strip() and not work_details.strip():
                        st.error("Please provide a mission description or work details.")
                    else:
                        matches_removed = int(season_matches_removed)
                        sprints_removed = int(season_sprints_removed)
                        legs_removed = int(season_legs_removed)
                        has_capacity_adjustment = any((matches_removed, sprints_removed, legs_removed))
                        if has_capacity_adjustment and season_credit_target == "None":
                            st.error("Choose Suvara Six as the season-credit team to remove season capacity.")
                        else:
                            working_teams = copy.deepcopy(st.session_state.teams)
                            working_season_state = copy.deepcopy(
                                ensure_season_state(working_teams)
                            )
                            season_adjustment = None
                            adjustment_error = None

                            if has_capacity_adjustment:
                                adjustment_team = next(
                                    (team for team in working_teams if team["name"] == season_credit_target),
                                    None
                                )
                                if not adjustment_team:
                                    adjustment_error = "The selected season-credit team is no longer available."
                                else:
                                    applied, result = consume_season_capacity(
                                        working_season_state,
                                        adjustment_team,
                                        matches_removed,
                                        sprints_removed,
                                        legs_removed
                                    )
                                    if applied:
                                        season_adjustment = result
                                        adjustment_team["points"] = (
                                            int(adjustment_team.get("points", 0))
                                            + result["points_awarded"]
                                        )
                                    else:
                                        adjustment_error = result

                            if adjustment_error:
                                st.error(adjustment_error)
                            else:
                                team_updates = []
                                pilot_updates = []
                                entry_teams = list(involved_teams)

                                if int(team_points) != 0:
                                    for team_name in involved_teams:
                                        team = next(
                                            (item for item in working_teams if item["name"] == team_name),
                                            None
                                        )
                                        if team:
                                            team["points"] = int(team.get("points", 0)) + int(team_points)
                                            team_updates.append({
                                                "team": team_name,
                                                "points": int(team_points),
                                                "new_points": int(team.get("points", 0))
                                            })

                                if int(pilot_points) != 0:
                                    for pilot_name in involved_pilots:
                                        pilot_team = next(
                                            (
                                                team for team in working_teams
                                                if pilot_name in team.get("players", [])
                                            ),
                                            None
                                        )
                                        if pilot_team:
                                            pilot_team["points"] = (
                                                int(pilot_team.get("points", 0)) + int(pilot_points)
                                            )
                                            pilot_updates.append({
                                                "pilot": pilot_name,
                                                "team": pilot_team["name"],
                                                "points": int(pilot_points),
                                                "new_points": int(pilot_team.get("points", 0))
                                            })

                                if season_adjustment:
                                    adjustment_team_name = season_credit_target
                                    if adjustment_team_name not in entry_teams:
                                        entry_teams.append(adjustment_team_name)
                                    adjustment_team = next(
                                        team for team in working_teams
                                        if team["name"] == adjustment_team_name
                                    )
                                    team_updates.append({
                                        "team": adjustment_team_name,
                                        "points": season_adjustment["points_awarded"],
                                        "new_points": int(adjustment_team.get("points", 0)),
                                        "source": "season_capacity"
                                    })

                                teams_saved = True
                                if team_updates or pilot_updates:
                                    teams_saved = save_teams_to_disk(working_teams)
                                season_saved = True
                                if season_adjustment:
                                    season_saved = save_season_state(working_season_state)

                                st.session_state.teams = working_teams
                                st.session_state.season_state = working_season_state
                                security_entry = {
                                    "id": f"security_{len(st.session_state.security_work) + 1}",
                                    "date": datetime.now().isoformat(),
                                    "mission": mission_name.strip(),
                                    "description": mission_description.strip(),
                                    "work": work_details.strip(),
                                    "tupperbox_prefix": tupperbox_prefix.strip(),
                                    "teams": entry_teams,
                                    "pilots": involved_pilots,
                                    "team_points": int(team_points),
                                    "pilot_points": int(pilot_points),
                                    "team_updates": team_updates,
                                    "pilot_updates": pilot_updates,
                                    "season_adjustment": season_adjustment
                                }
                                st.session_state.security_work.append(security_entry)
                                security_saved = save_security_to_disk(st.session_state.security_work)

                                if not teams_saved or not season_saved or not security_saved:
                                    st.error(
                                        "Security work is in memory, but one or more data files could not be saved."
                                    )
                                else:
                                    webhook_to_use = DEFAULT_SECURITY_WORK_WEBHOOK
                                    if webhook_to_use:
                                        content = format_security_work_message(security_entry)
                                        discord_success, discord_msg = post_to_discord(
                                            webhook_to_use,
                                            content,
                                            username="SPC",
                                            avatar_url=SECURITY_WORK_AVATAR_URL
                                        )
                                        if discord_success:
                                            st.success("Security work saved and SPC posted the report to Discord.")
                                        else:
                                            st.warning(f"Security work saved, but Discord post failed: {discord_msg}")
                                    else:
                                        st.success(
                                            "Security work saved. Configure SECURITY_WORK_WEBHOOK in Streamlit secrets to post it."
                                        )

                                st.session_state["reset_security_capacity_inputs"] = True
                                st.rerun()

            st.markdown("---")
            st.subheader("Security Work History")
            entries = sorted(st.session_state.security_work, key=lambda x: x.get("date", ""), reverse=True)
            if entries:
                history_df = pd.DataFrame([{
                    "Date": datetime.fromisoformat(e["date"]).strftime("%Y-%m-%d %H:%M") if e.get("date") else "",
                    "Mission": e.get("mission", ""),
                    "Teams": ", ".join(e.get("teams", [])),
                    "Pilots": ", ".join(e.get("pilots", [])),
                    "Team Pts/Unit": e.get("team_points", 0),
                    "Pilot Pts/Unit": e.get("pilot_points", 0),
                    "Season Capacity": (
                        f"{e['season_adjustment']['matches_removed']} matches · "
                        f"{e['season_adjustment']['sprints_removed']} sprints · "
                        f"{e['season_adjustment']['legs_removed']} legs"
                        if e.get("season_adjustment") else ""
                    ),
                    "Capacity Points": (e.get("season_adjustment") or {}).get("points_awarded", 0)
                } for e in entries])
                st.dataframe(history_df, use_container_width=True, hide_index=True)

                with st.expander("View Full Security Work Notes", expanded=False):
                    for e in entries:
                        st.markdown(f"**{e.get('mission', 'Untitled Mission')}** - {e.get('date', '')[:19]}")
                        st.write(f"Description: {e.get('description', '')}")
                        st.write(f"Work: {e.get('work', '')}")
                        st.write(f"Teams: {', '.join(e.get('teams', [])) if e.get('teams') else 'None'}")
                        st.write(f"Pilots: {', '.join(e.get('pilots', [])) if e.get('pilots') else 'None'}")
                        if e.get("season_adjustment"):
                            adjustment = e["season_adjustment"]
                            st.write(
                                f"Season capacity removed: {adjustment['matches_removed']} matches, "
                                f"{adjustment['sprints_removed']} sprints, "
                                f"{adjustment['legs_removed']} legs; "
                                f"{adjustment['points_awarded']} points awarded."
                            )
                        st.markdown("---")
            else:
                st.info("No security work has been logged yet.")

if is_admin and tab8.open:
    if is_admin:
        with tab8:
            st.header("Management")
            pilot_accounts = account_pilot_options(accounts)
            pilot_usernames = [username for username, _ in pilot_accounts]
            pilot_labels = {
                username: f"{account.get('pilot', username)} · {username}"
                for username, account in pilot_accounts
            }

            st.subheader("Send Sponsorship Offer")
            if not pilot_usernames:
                st.info("No pilot accounts are configured.")
            else:
                configured_brands = {
                    str(brand.get("name", "")): brand
                    for brand in st.session_state.brands
                    if brand.get("name")
                }
                brand_choices = ["Choose a brand", *configured_brands, "Custom brand"]
                selected_brand_name = st.selectbox(
                    "Brand",
                    brand_choices,
                    key="sponsorship_brand_choice"
                )
                selected_brand = configured_brands.get(selected_brand_name)
                with st.form("create_sponsorship_offer"):
                    selected_recipients = st.multiselect(
                        "Players",
                        pilot_usernames,
                        format_func=lambda username: pilot_labels[username],
                        key="sponsorship_recipients"
                    )
                    if selected_brand:
                        company = selected_brand["name"]
                        st.caption(f"Offer from {company}")
                    elif selected_brand_name == "Custom brand":
                        company = st.text_input("Company", key="sponsorship_company")
                    else:
                        company = ""
                        st.caption("Choose a brand or select Custom brand.")
                    benefit = st.text_area("Benefit", key="sponsorship_benefit")
                    offer_message = st.text_area(
                        "Message to the player (optional)",
                        key="sponsorship_message"
                    )
                    sponsorship_length = st.text_input(
                        "Length",
                        placeholder="For example: 3 months or one season",
                        key="sponsorship_length"
                    )
                    sponsorship_expires_on = st.date_input(
                        "Expires on",
                        value=datetime.now().date() + timedelta(days=30),
                        min_value=datetime.now().date(),
                        key="sponsorship_expiration"
                    )
                    sponsorship_arenas = {
                        "No arena access": "",
                        **{
                            str(arena.get("name", f"Unnamed arena {index + 1}")):
                            str(arena.get("id", ""))
                            for index, arena in enumerate(st.session_state.maps)
                            if arena.get("id") and arena.get("name")
                        }
                    }
                    sponsorship_arena_name = st.selectbox(
                        "Arena included (optional)",
                        list(sponsorship_arenas),
                        key="sponsorship_arena"
                    )
                    send_sponsorship = st.form_submit_button("Send Offer")

                if send_sponsorship:
                    if not selected_recipients:
                        st.error("Select at least one player.")
                    elif selected_brand_name == "Choose a brand":
                        st.error("Choose a brand for this sponsorship.")
                    elif not company.strip() or not benefit.strip() or not sponsorship_length.strip():
                        st.error("Company, benefit, and length are all required.")
                    else:
                        sent_at = datetime.now().isoformat()
                        new_offers = [
                            {
                                "id": f"sponsorship_{datetime.now().strftime('%Y%m%d%H%M%S%f')}_{index}",
                                "recipient": username,
                                "pilot": accounts[username].get("pilot", username),
                                "company": company.strip(),
                                "brand_id": str(selected_brand.get("id", "")) if selected_brand else "",
                                "benefit": benefit.strip(),
                                "length": sponsorship_length.strip(),
                                "expires_on": sponsorship_expires_on.isoformat(),
                                "arena_id": sponsorship_arenas[sponsorship_arena_name],
                                "message": offer_message.strip(),
                                "status": "pending",
                                "sent_at": sent_at
                            }
                            for index, username in enumerate(selected_recipients)
                        ]
                        st.session_state.sponsorship_offers.extend(new_offers)
                        if save_management_data(
                            SPONSORSHIPS_FILE,
                            st.session_state.sponsorship_offers,
                            "sponsorship offers"
                        ):
                            st.success(f"Sent {len(new_offers)} sponsorship offer(s).")
                            if not DEFAULT_MATCH_REQUESTS_WEBHOOK:
                                st.warning(
                                    "Offers were saved, but player notifications were not sent. "
                                    "Configure MATCH_REQUESTS_WEBHOOK in Streamlit secrets."
                                )
                            else:
                                for offer in new_offers:
                                    notified, notification_status = send_sponsorship_offer_notification(
                                        offer["pilot"]
                                    )
                                    if notified:
                                        st.success(
                                            f"Sister notified @{offer['pilot']} in the match-challenge channel."
                                        )
                                    else:
                                        st.warning(
                                            f"Offer for {offer['pilot']} was saved, but Sister could not "
                                            f"send the Discord notification: {notification_status}"
                                        )
                        else:
                            del st.session_state.sponsorship_offers[-len(new_offers):]

            st.markdown("---")
            st.subheader("Assign Arena Access")
            if not pilot_usernames:
                st.info("No pilot accounts are configured.")
            elif not st.session_state.maps:
                st.info("Create or import arenas in the Arenas tab before assigning access.")
            else:
                selected_pilot = st.selectbox(
                    "Player",
                    pilot_usernames,
                    format_func=lambda username: pilot_labels[username],
                    key="arena_assignment_pilot"
                )
                selected_pilot_key = selected_pilot.casefold()
                arenas_by_name = {
                    arena.get("name", f"Unnamed arena {index + 1}"): arena
                    for index, arena in enumerate(st.session_state.maps)
                }
                assigned_ids = set(st.session_state.arena_assignments.get(selected_pilot_key, []))
                currently_assigned = [
                    name for name, arena in arenas_by_name.items()
                    if arena.get("id") in assigned_ids
                ]
                with st.form("save_arena_assignment"):
                    selected_arenas = st.multiselect(
                        "Arenas available to this player",
                        list(arenas_by_name),
                        default=currently_assigned,
                        key=f"arena_assignment_{selected_pilot_key}"
                    )
                    save_arena_assignment = st.form_submit_button("Save Arena Access")

                if save_arena_assignment:
                    previous_assignment = st.session_state.arena_assignments.get(selected_pilot_key)
                    st.session_state.arena_assignments[selected_pilot_key] = [
                        arenas_by_name[name]["id"]
                        for name in selected_arenas
                    ]
                    if save_management_data(
                        ARENA_ASSIGNMENTS_FILE,
                        st.session_state.arena_assignments,
                        "arena assignments"
                    ):
                        show_save_confirmation(
                            f"Saved arena access for {pilot_labels[selected_pilot]}."
                        )
                        st.rerun()
                    elif previous_assignment is None:
                        st.session_state.arena_assignments.pop(selected_pilot_key, None)
                    else:
                        st.session_state.arena_assignments[selected_pilot_key] = previous_assignment

            st.markdown("---")
            st.subheader("Sponsorship Offer Status")
            if deleted_offer_message := st.session_state.pop("deleted_sponsorship_offer_message", None):
                st.success(deleted_offer_message)
            if st.session_state.sponsorship_offers:
                sorted_offers = sorted(
                    st.session_state.sponsorship_offers,
                    key=lambda item: item.get("sent_at", ""),
                    reverse=True
                )
                offers_df = pd.DataFrame([{
                    "Player": offer.get("pilot", offer.get("recipient", "")),
                    "Company": offer.get("company", ""),
                    "Benefit": offer.get("benefit", ""),
                    "Length": offer.get("length", ""),
                    "Status": offer.get("status", "pending").title(),
                    "Sent": offer.get("sent_at", "")[:10]
                } for offer in sorted_offers])
                st.dataframe(offers_df, use_container_width=True, hide_index=True)
                st.subheader("Remove a Sponsorship Deal")
                offer_by_id = {
                    str(offer.get("id", "")): offer
                    for offer in sorted_offers
                    if offer.get("id")
                }
                if offer_by_id:
                    selected_offer_id = st.selectbox(
                        "Deal to remove",
                        list(offer_by_id),
                        format_func=lambda offer_id: (
                            f"{offer_by_id[offer_id].get('pilot', offer_by_id[offer_id].get('recipient', 'Unknown player'))}"
                            f" · {offer_by_id[offer_id].get('company', 'Unknown company')}"
                            f" · {offer_by_id[offer_id].get('status', 'pending').title()}"
                            f" · {offer_by_id[offer_id].get('sent_at', '')[:10]}"
                            f" · {offer_id}"
                        ),
                        key="sponsorship_offer_to_delete"
                    )
                    selected_offer = offer_by_id[selected_offer_id]
                    confirm_delete = st.checkbox(
                        f"Confirm deleting {selected_offer.get('company', 'this deal')} "
                        f"for {selected_offer.get('pilot', selected_offer.get('recipient', 'this player'))}",
                        key=f"confirm_delete_sponsorship_{selected_offer_id}"
                    )
                    if st.button(
                        "Delete selected deal",
                        key="delete_selected_sponsorship_offer",
                        disabled=not confirm_delete
                    ):
                        company = selected_offer.get("company", "Sponsorship")
                        if delete_sponsorship_offer(selected_offer_id):
                            st.session_state["deleted_sponsorship_offer_message"] = (
                                f"Deleted the {company} deal."
                            )
                            st.rerun()
                        else:
                            st.error("The deal could not be deleted. It has been restored.")
            else:
                st.caption("No sponsorship offers have been sent.")

if is_admin and tab9.open:
    with tab9:
        render_season_management()

if is_admin and tab10.open:
    with tab10:
        render_brand_management()

if is_admin and tab_social is not None and tab_social.open:
    with tab_social:
        st.header("Social Media Management")
        st.caption("Content rolls 1d100 for each service, adding the roll × 1,000 followers multiplied by the selected boost.")
        pilot_accounts = account_pilot_options(accounts)
        season_number = ensure_season_state(st.session_state.teams).get("season_number", 1)
        if team_flash := st.session_state.pop("social_team_post_flash", None):
            st.success(team_flash["message"])
            st.dataframe(pd.DataFrame(team_flash["results"]), use_container_width=True, hide_index=True)

        if not pilot_accounts:
            st.info("No pilot accounts are configured.")
        else:
            suvara_team = next(
                (team for team in st.session_state.teams if team.get("name", "").casefold() == "suvara six"),
                None
            )
            if not suvara_team:
                st.error("Suvara Six could not be found in the team roster.")
                team_members, missing_members = [], []
            else:
                team_members, missing_members = match_team_social_accounts(
                    suvara_team,
                    pilot_accounts
                )

            with st.container(border=True):
                st.subheader("Full Suvara Six Team Post")
                st.caption(
                    "Posts once for all six pilots. Each pilot receives independent d100 rolls "
                    "for Sutra, Holo Muse, and Starpulse."
                )
                if missing_members:
                    st.warning(
                        "Could not match an account to every roster member: "
                        + ", ".join(missing_members)
                    )
                with st.form("social_suvara_team_content"):
                    team_content = st.text_input(
                        "Team content",
                        placeholder="Describe the content the full team made"
                    )
                    excluded_members = st.multiselect(
                        "Exclude members from this post",
                        [roster_name for _, _, roster_name in team_members],
                        default=[]
                    )
                    team_multiplier = st.radio(
                        "Follower boost",
                        SOCIAL_MEDIA_MULTIPLIERS,
                        format_func=lambda value: f"{value}x",
                        horizontal=True
                    )
                    submit_team_content = st.form_submit_button(
                        "Roll for selected Suvara Six pilots",
                        use_container_width=True,
                        disabled=not suvara_team or bool(missing_members)
                    )
                if submit_team_content:
                    selected_team_members = [
                        member for member in team_members
                        if member[2] not in excluded_members
                    ]
                    if not selected_team_members:
                        st.error("Keep at least one Suvara Six member in the post.")
                    elif not team_content.strip():
                        st.error("Enter a description for the team content.")
                    else:
                        social_data = copy.deepcopy(st.session_state.social_media)
                        team_result = record_social_media_team_content(
                            social_data,
                            suvara_team["name"],
                            selected_team_members,
                            season_number,
                            team_content,
                            team_multiplier
                        )
                        if save_social_media_data(social_data):
                            st.session_state.social_media = social_data
                            st.session_state["social_team_post_flash"] = {
                                "message": (
                                    f"Posted for {len(team_result['members'])} of "
                                    f"{len(team_members)} Suvara Six pilots at {team_multiplier}x. "
                                    f"{', '.join(excluded_members) + ' excluded; ' if excluded_members else ''}"
                                    "each included pilot rolled independently."
                                ),
                                "results": [{
                                    "Pilot": next(
                                        account.get("pilot", username)
                                        for member_username, account, _ in selected_team_members
                                        if member_username == username
                                    ),
                                    **{
                                        service: f"+{member_result['growth'][service]:,}"
                                        for service in SOCIAL_MEDIA_SERVICES
                                    }
                                } for username, member_result in team_result["members"].items()]
                            }
                            st.rerun()
                        else:
                            st.error("Team content was not saved; follower counts were not updated.")

            for index in range(0, len(pilot_accounts), 2):
                player_columns = st.columns(2)
                for column, (username, player_account) in zip(
                    player_columns,
                    pilot_accounts[index:index + 2]
                ):
                    with column:
                        with st.container(border=True):
                            flash_key = f"social_media_flash_{username.casefold()}"
                            if flash_message := st.session_state.pop(flash_key, None):
                                st.success(flash_message)
                            profile = ensure_social_media_profile(
                                st.session_state.social_media,
                                username,
                                player_account.get("pilot", username),
                                season_number
                            )
                            st.subheader(player_account.get("pilot", username))
                            st.caption(username)
                            follower_columns = st.columns(3)
                            for follower_column, service in zip(follower_columns, SOCIAL_MEDIA_SERVICES):
                                with follower_column:
                                    st.metric(service, f"{profile['following'][service]:,}")
                                    st.caption(f"{profile['season_growth'][service]:+,} this season")

                            adjustment_reset = st.session_state.get(
                                f"social_adjustment_reset_{username.casefold()}",
                                0
                            )
                            with st.expander("Manually adjust followers"):
                                st.caption(
                                    "Enter positive or negative changes. Followers cannot be reduced below zero; "
                                    "adjustments also update current-season growth."
                                )
                                with st.form(f"social_adjustments_{username.casefold()}"):
                                    adjustment_columns = st.columns(3)
                                    adjustments = {}
                                    for adjustment_column, service in zip(
                                        adjustment_columns,
                                        SOCIAL_MEDIA_SERVICES
                                    ):
                                        with adjustment_column:
                                            adjustments[service] = st.number_input(
                                                f"{service} change",
                                                value=0,
                                                step=1000,
                                                format="%d",
                                                key=(
                                                    f"social_adjust_{username.casefold()}_"
                                                    f"{adjustment_reset}_{service.casefold().replace(' ', '_')}"
                                                )
                                            )
                                    save_adjustments = st.form_submit_button("Apply follower changes")
                                if save_adjustments:
                                    social_data = copy.deepcopy(st.session_state.social_media)
                                    adjusted = adjust_social_media_followers(
                                        social_data,
                                        username,
                                        player_account.get("pilot", username),
                                        season_number,
                                        adjustments
                                    )
                                    if adjusted is None:
                                        st.error("Follower totals cannot be reduced below zero.")
                                    elif not any(adjusted.values()):
                                        st.info("Enter a nonzero change for at least one service.")
                                    elif save_social_media_data(social_data):
                                        st.session_state.social_media = social_data
                                        reset_key = f"social_adjustment_reset_{username.casefold()}"
                                        st.session_state[reset_key] = adjustment_reset + 1
                                        st.session_state[flash_key] = (
                                            "Follower totals adjusted · " + " · ".join(
                                                f"{service}: {change:+,}"
                                                for service, change in adjusted.items()
                                                if change
                                            )
                                        )
                                        st.rerun()
                                    else:
                                        st.error("Follower changes were not applied because they could not be saved.")

                            with st.form(f"social_content_{username.casefold()}"):
                                content_name = st.text_input(
                                    "Content made",
                                    placeholder="Describe the post, stream, or other content"
                                )
                                content_multiplier = st.radio(
                                    "Follower boost",
                                    SOCIAL_MEDIA_MULTIPLIERS,
                                    format_func=lambda value: f"{value}x",
                                    horizontal=True,
                                    key=f"social_multiplier_{username.casefold()}"
                                )
                                submit_content = st.form_submit_button(
                                    "Roll content growth",
                                    use_container_width=True
                                )
                            if submit_content:
                                if not content_name.strip():
                                    st.error("Enter a description for the content.")
                                else:
                                    social_data = copy.deepcopy(st.session_state.social_media)
                                    result = record_social_media_content(
                                        social_data,
                                        username,
                                        player_account.get("pilot", username),
                                        season_number,
                                        content_name,
                                        content_multiplier
                                    )
                                    if save_social_media_data(social_data):
                                        st.session_state.social_media = social_data
                                        st.session_state[flash_key] = (
                                            f"{result['multiplier']}x boost · Followers added · " + " · ".join(
                                                f"{service}: +{result['growth'][service]:,}"
                                                for service in SOCIAL_MEDIA_SERVICES
                                            )
                                        )
                                        st.rerun()
                                    else:
                                        st.error("Content was not saved; follower counts were not updated.")

                            content_events = [
                                (event_index, event)
                                for event_index, event in enumerate(profile["activity"])
                                if event.get("type") == "content"
                            ]
                            if content_events:
                                with st.expander(
                                    f"Content history · {len(content_events)}",
                                    expanded=False
                                ):
                                    for event_index, event in reversed(content_events):
                                        event_key = event.get("id", f"legacy_{event_index}")
                                        multiplier = int(event.get("multiplier", 1) or 1)
                                        if multiplier not in SOCIAL_MEDIA_MULTIPLIERS:
                                            multiplier = 1
                                        with st.container(border=True):
                                            content_label = event.get("content") or "Untitled content"
                                            if event.get("team_post_id"):
                                                content_label = (
                                                    f"{event.get('team_name', 'Team')} post: {content_label}"
                                                )
                                            st.markdown(
                                                f"**{content_label} · {multiplier}x**"
                                            )
                                            st.caption(
                                                "Rolls: " + " · ".join(
                                                    f"{service}: d100 {int(event.get('rolls', {}).get(service, 0) or 0)} "
                                                    f"→ +{int(event.get('growth', {}).get(service, 0) or 0):,}"
                                                    for service in SOCIAL_MEDIA_SERVICES
                                                )
                                            )
                                            if event.get("team_post_id"):
                                                st.caption(
                                                    "Editing or deleting this entry updates the full team post."
                                                )
                                            with st.form(f"edit_social_content_{username.casefold()}_{event_key}"):
                                                edited_content = st.text_input(
                                                    "Content description",
                                                    value=event.get("content", "")
                                                )
                                                edited_multiplier = st.radio(
                                                    "Follower boost",
                                                    SOCIAL_MEDIA_MULTIPLIERS,
                                                    index=SOCIAL_MEDIA_MULTIPLIERS.index(multiplier),
                                                    format_func=lambda value: f"{value}x",
                                                    horizontal=True
                                                )
                                                save_content_edit = st.form_submit_button("Save changes")
                                            if save_content_edit:
                                                if not edited_content.strip():
                                                    st.error("Content description cannot be empty.")
                                                else:
                                                    social_data = copy.deepcopy(st.session_state.social_media)
                                                    updated = update_social_media_content(
                                                        social_data,
                                                        username,
                                                        event_index,
                                                        season_number,
                                                        edited_content,
                                                        edited_multiplier
                                                    )
                                                    if updated and save_social_media_data(social_data):
                                                        st.session_state.social_media = social_data
                                                        st.session_state[flash_key] = (
                                                            f"Saved content at {updated['multiplier']}x. "
                                                            f"The original rolls were kept for "
                                                            f"{updated['members_updated']} pilot(s)."
                                                        )
                                                        st.rerun()
                                                    elif not updated:
                                                        st.error("That content entry is no longer available.")
                                                    else:
                                                        st.error("Content was not updated because the changes could not be saved.")
                                            if st.button(
                                                "Delete content",
                                                key=f"remove_social_{username.casefold()}_{event_key}"
                                            ):
                                                social_data = copy.deepcopy(st.session_state.social_media)
                                                removed = remove_social_media_content(
                                                    social_data,
                                                    username,
                                                    event_index,
                                                    season_number
                                                )
                                                if removed and save_social_media_data(social_data):
                                                    st.session_state.social_media = social_data
                                                    st.session_state[flash_key] = (
                                                        f"Removed '{removed['content'] or 'untitled content'}' "
                                                        f"and reversed its follower growth for "
                                                        f"{removed['members_removed']} pilot(s)."
                                                    )
                                                    st.rerun()
                                                elif not removed:
                                                    st.error("That content entry is no longer available.")
                                                else:
                                                    st.error("Content was not removed because the update could not be saved.")
