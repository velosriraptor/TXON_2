"""Blue-aesthetic UI styling, compacted HTML mode cards, and Wisp header banner."""

from __future__ import annotations

import base64
import html
from functools import lru_cache
from pathlib import Path

from config import APP_BRAND, ASSETS_DIR, DRAGON_MOODS, DRAGON_NAME, LEARNING_MODES
from utils.dragon_animator import (
    build_living_wisp_svg,
    compact_markup,
    get_dragon_animation_css,
)


@lru_cache(maxsize=16)
def load_svg_data_uri(filename: str) -> str:
    """Read and cache an SVG from ``assets/`` as a base64 data URI."""
    path: Path = ASSETS_DIR / filename
    if not path.exists():
        return ""
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


@lru_cache(maxsize=1)
def get_custom_css() -> str:
    """Return the cached blue-aesthetic stylesheet combined with living dragon keyframes."""
    raw_css = """
<style>
:root {
  --bg-ice: #F3F8FF;
  --bg-ice-deep: #E8F2FE;
  --bg-powder: #EAF3FC;
  --bg-powder-strong: #DCEBFA;
  --surface-white: #FFFFFF;
  --sky-primary: #2E7DD7;
  --sky-soft: #5AA5F5;
  --sky-tint: #D9ECFF;
  --navy-deep: #13294B;
  --navy-muted: #466085;
  --lavender-accent: #E6E7FA;
  --silver-border: #CFDCEB;
  --shadow-blue: 0 8px 24px rgba(19, 41, 75, 0.07);
}
html, body, [class*="css"] {
  font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, 'Inter', sans-serif;
  color: var(--navy-deep);
}
h1, h2, h3, .wisp-heading {
  font-family: 'Segoe UI Rounded', 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif !important;
  color: var(--navy-deep) !important;
  letter-spacing: -0.01em;
}
.stApp {
  background:
    radial-gradient(circle at 12% 6%, rgba(168, 218, 255, 0.28) 0%, transparent 34%),
    radial-gradient(circle at 88% 10%, rgba(217, 221, 248, 0.30) 0%, transparent 34%),
    linear-gradient(180deg, #F5FAFF 0%, #EEF6FF 100%);
}
section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #E8F2FE 0%, #EFF6FF 60%, #F4F7FD 100%);
  border-right: 1px solid var(--silver-border);
}
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
  color: var(--navy-deep) !important;
}
section[data-testid="stSidebar"] .stButton > button,
section[data-testid="stSidebar"] .stDownloadButton > button {
  border-radius: 12px;
  border: 1px solid #BDD4EE;
  background-color: #FFFFFF;
  color: var(--navy-deep);
  font-weight: 600;
  transition: background-color 0.14s ease, border-color 0.14s ease, transform 0.14s ease;
}
section[data-testid="stSidebar"] .stButton > button:hover:not(:disabled),
section[data-testid="stSidebar"] .stDownloadButton > button:hover:not(:disabled) {
  border-color: var(--sky-primary);
  background-color: #E3F1FF;
  color: var(--navy-deep);
  transform: translateY(-1px);
}
.companion-hero {
  position: relative;
  display: flex;
  align-items: center;
  gap: 1.15rem;
  padding: 0.95rem 1.25rem;
  margin-bottom: 0.9rem;
  border-radius: 20px;
  background: linear-gradient(135deg, #FFFFFF 0%, #EAF3FC 58%, #E7EBFA 100%);
  border: 1px solid var(--silver-border);
  box-shadow: var(--shadow-blue);
}
.companion-hero-mascot {
  flex: 0 0 104px;
  width: 104px;
  height: 98px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 18px;
  background: #FFFFFF;
  border: 1px solid #D5E3F2;
  box-shadow: 0 4px 12px rgba(46, 125, 215, 0.10);
  overflow: hidden;
}
.companion-hero-mascot svg {
  width: 96px;
  height: 90px;
}
.companion-hero-body {
  flex: 1;
  min-width: 0;
}
.companion-hero-top {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.35rem;
}
.companion-name {
  font-size: 1.4rem;
  font-weight: 800;
  color: var(--navy-deep);
  margin: 0;
}
.pill-badge {
  display: inline-flex;
  align-items: center;
  padding: 0.2rem 0.65rem;
  border-radius: 999px;
  font-size: 0.76rem;
  font-weight: 700;
  border: 1px solid #C9DAEE;
  color: var(--navy-deep);
}
.companion-whisper {
  margin: 0.25rem 0 0;
  padding: 0.5rem 0.85rem;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.94);
  border: 1px solid #D4E2F1;
  font-size: 0.88rem;
  color: #243E63;
  line-height: 1.45;
}
.memory-note-strip {
  display: inline-block;
  margin-top: 0.4rem;
  font-size: 0.75rem;
  color: var(--navy-muted);
}
.mode-card {
  border-radius: 18px;
  padding: 1.1rem 1.15rem 0.9rem;
  border: 1px solid #C8DAEE;
  box-shadow: 0 6px 18px rgba(19, 41, 75, 0.06);
  transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
  margin-bottom: 0.5rem;
}
.mode-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 12px 26px rgba(46, 125, 215, 0.14);
  border-color: #74B3F5;
}
.mode-card-header {
  display: flex;
  align-items: center;
  gap: 0.65rem;
  margin-bottom: 0.45rem;
}
.mode-icon-badge {
  width: 38px;
  height: 38px;
  border-radius: 11px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: #E4F0FE;
  border: 1px solid #BDD5F0;
  color: #1F5FAD;
  flex-shrink: 0;
}
.mode-card-title {
  font-size: 1.08rem;
  font-weight: 800;
  color: #13294B;
  margin: 0;
}
.mode-card-tagline {
  font-size: 0.82rem;
  font-weight: 600;
  color: #2E64A8;
  margin-bottom: 0.35rem;
}
.mode-card-desc {
  font-size: 0.85rem;
  color: #3A5275;
  line-height: 1.45;
  margin: 0;
}
.sidebar-card-title {
  font-size: 0.88rem;
  font-weight: 700;
  color: var(--navy-deep);
  margin-bottom: 0.35rem;
}
.timer-readout {
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 1.68rem;
  font-weight: 800;
  color: var(--navy-deep);
  text-align: center;
  padding: 0.36rem 0;
  border-radius: 12px;
  background: linear-gradient(135deg, #FFFFFF 0%, #DCEEFF 100%);
  border: 1px solid #C2D7EE;
  margin: 0.35rem 0 0.55rem;
}
div[data-testid="stChatMessage"] {
  border-radius: 16px;
  padding: 0.85rem 1rem;
  margin-bottom: 0.65rem;
  border: 1px solid #D6E4F2;
  background: #FFFFFF;
  box-shadow: 0 4px 14px rgba(19, 41, 75, 0.05);
}
.stMainBlockContainer .stButton > button {
  border-radius: 12px;
  border: 1px solid #C2D7EE;
  background: #FFFFFF;
  color: var(--navy-deep);
  font-weight: 600;
  font-size: 0.84rem;
  padding: 0.42rem 0.78rem;
  box-shadow: 0 2px 6px rgba(19, 41, 75, 0.04);
  transition: background-color 0.14s ease, border-color 0.14s ease, transform 0.14s ease;
}
.stMainBlockContainer .stButton > button[kind="primary"] {
  background: linear-gradient(135deg, #3586E2 0%, #246EC4 100%);
  border-color: #246EC4;
  color: #FFFFFF;
}
.stMainBlockContainer .stButton > button[kind="primary"]:hover:not(:disabled) {
  background: linear-gradient(135deg, #2B78D1 0%, #1E5FB0 100%);
  border-color: #1E5FB0;
  color: #FFFFFF;
}
.stMainBlockContainer .stButton > button:hover:not(:disabled):not([kind="primary"]) {
  border-color: var(--sky-primary);
  background: #E8F3FF;
  color: var(--navy-deep);
  transform: translateY(-1px);
}
.stMainBlockContainer .stButton > button:disabled {
  opacity: 0.52;
  background: #F4F8FD;
}
div[data-testid="stVerticalBlockBorderWrapper"] {
  border-radius: 16px !important;
  border-color: #CFDCEB !important;
  background: #FFFFFF;
  box-shadow: 0 4px 16px rgba(19, 41, 75, 0.05);
}
div[data-testid="stProgress"] > div > div > div > div {
  background: linear-gradient(90deg, #58A6FF 0%, #2E7DD7 60%, #8C92E8 100%);
}
@media (max-width: 768px) {
  .companion-hero {
    flex-direction: column;
    text-align: center;
    padding: 0.9rem 1rem;
  }
  .companion-hero-top {
    justify-content: center;
  }
  .companion-hero-mascot {
    width: 88px;
    height: 82px;
    flex: 0 0 auto;
  }
}
</style>
"""
    return get_dragon_animation_css() + compact_markup(raw_css)


def _mode_svg_icon(icon_name: str) -> str:
    """Return a crisp 20x20 inline SVG icon for each learning space card."""
    icons = {
        "book": (
            '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path>'
            '<path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path></svg>'
        ),
        "code": (
            '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<polyline points="16 18 22 12 16 6"></polyline>'
            '<polyline points="8 6 2 12 8 18"></polyline></svg>'
        ),
        "star": (
            '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon></svg>'
        ),
        "lightbulb": (
            '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M9 18h6"></path><path d="M10 22h4"></path>'
            '<path d="M15.09 14c.18-.98.65-1.74 1.41-2.5A4.65 4.65 0 0 0 18 8 6 6 0 0 0 6 8c0 1 .23 2.23 1.5 3.5A4.61 4.61 0 0 1 8.91 14"></path></svg>'
        ),
    }
    return icons.get(icon_name, icons["book"])


def render_mode_card_html(mode_name: str, msg_count: int) -> str:
    """Render an interactive pastel-blue Learning World card as single-line safe HTML."""
    cfg = LEARNING_MODES[mode_name]
    icon_svg = _mode_svg_icon(cfg.icon)
    status_note = f"Active chat ({msg_count} msgs)" if msg_count > 0 else "Ready to begin"
    raw = f"""
<div class="mode-card" style="background: {cfg.card_gradient};">
  <div class="mode-card-header">
    <span class="mode-icon-badge">{icon_svg}</span>
    <div>
      <div class="mode-card-title">{html.escape(cfg.name)}</div>
      <div class="mode-card-tagline">{html.escape(cfg.tagline)}</div>
    </div>
  </div>
  <p class="mode-card-desc">{html.escape(cfg.description)}</p>
  <div style="margin-top: 0.55rem; font-size: 0.75rem; font-weight: 700; color: #3D5E8C;">
    Status: {html.escape(status_note)}
  </div>
</div>
"""
    return compact_markup(raw)


def get_prop_for_screen(screen: str) -> str:
    """Return Wisp's prop key for the given screen."""
    if screen in LEARNING_MODES:
        return LEARNING_MODES[screen].prop
    return "none"


def render_hero_banner_html(
    *,
    mood: str,
    whisper: str,
    current_screen: str,
    stars: int,
    xp: int,
) -> str:
    """Build compacted single-line HTML for Wisp's animated header stage."""
    mood_info = DRAGON_MOODS.get(mood, DRAGON_MOODS["idle"])
    prop = get_prop_for_screen(current_screen)
    living_svg = build_living_wisp_svg(anim_state=mood, prop=prop, instance_id="hero")

    safe_whisper = html.escape(whisper)
    safe_mood_label = html.escape(mood_info["label"])
    safe_screen = html.escape(current_screen)
    badge_bg = (
        LEARNING_MODES[current_screen].badge_color
        if current_screen in LEARNING_MODES
        else "#DCEEFF"
    )

    raw = f"""
<div class="companion-hero">
  <div class="companion-hero-mascot">{living_svg}</div>
  <div class="companion-hero-body">
    <div class="companion-hero-top">
      <span class="companion-name">{APP_BRAND}</span>
      <span class="pill-badge" style="background: {badge_bg};">Space: {safe_screen}</span>
      <span class="pill-badge" style="background: #E7EBFA;">State: {safe_mood_label}</span>
      <span class="pill-badge" style="background: #E2F0FF;">{stars} Stars &middot; {xp} XP</span>
    </div>
    <p class="companion-whisper">{safe_whisper}</p>
    <span class="memory-note-strip">
      Temporary Session Memory: {DRAGON_NAME} keeps separate active histories per learning space for this session.
    </span>
  </div>
</div>
"""
    return compact_markup(raw)
