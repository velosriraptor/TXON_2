"""Living, roaming, interactive baby sky-blue dragon character & animation controller."""

from __future__ import annotations

import json
import re
from functools import lru_cache

import streamlit as st
import streamlit.components.v1 as components

from config import DRAGON_NAME, WISP_CLICK_MESSAGES

__all__ = [
    "ALL_EXPRESSIONS",
    "build_living_wisp_svg",
    "compact_markup",
    "get_dragon_animation_css",
    "inject_roaming_wisp",
]

ALL_EXPRESSIONS = ("idle", "happy", "curious", "thinking", "sleepy", "excited", "surprised")


def compact_markup(raw: str) -> str:
    """Collapse newlines and indentation so Streamlit Markdown never treats SVG/HTML as code."""
    return re.sub(r"\s*\n\s*", " ", raw).strip()


@lru_cache(maxsize=128)
def build_living_wisp_svg(
    *,
    anim_state: str = "idle",
    prop: str = "none",
    instance_id: str = "roam",
) -> str:
    """Build a compact, reference-inspired baby sky-blue dragon SVG with 7 distinct expressions.

    Design traits inspired by the reference illustrations:
    - Bright sky-blue body & head with deep navy cartoon outlines
    - Cream / light-yellow ribbed belly & matching webbed wings
    - Two small curved golden-cream horns & head tuft
    - Large expressive golden-ringed dark eyes
    - Animated tiny feet, arms, curved tail (with cream stripe), and wings
    """
    uid = instance_id
    state = anim_state if anim_state in ALL_EXPRESSIONS else "idle"

    # Head tilt for Curious
    head_transform = 'transform="rotate(-8 130 104)"' if state == "curious" else ""

    # Eyes by expression
    if state == "sleepy":
        eyes_svg = """
        <g class="wisp-eyes">
          <path d="M97 96 Q108 105 119 96" fill="none" stroke="#122B4C" stroke-width="3.2" stroke-linecap="round"/>
          <path d="M141 96 Q152 105 163 96" fill="none" stroke="#122B4C" stroke-width="3.2" stroke-linecap="round"/>
          <path d="M100 81 Q109 78 117 81" fill="none" stroke="#122B4C" stroke-width="2" stroke-linecap="round"/>
          <path d="M143 81 Q151 78 160 81" fill="none" stroke="#122B4C" stroke-width="2" stroke-linecap="round"/>
        </g>
        """
    elif state == "surprised":
        eyes_svg = """
        <g class="wisp-eyes">
          <ellipse cx="107" cy="94" rx="13" ry="14" fill="#F8E2A8" stroke="#122B4C" stroke-width="2.4"/>
          <g class="wisp-pupil-l">
            <circle cx="107" cy="94" r="6.8" fill="#0F1D33"/>
            <circle cx="104.5" cy="90.5" r="2.6" fill="#FFFFFF"/>
            <circle cx="109.5" cy="97" r="1.3" fill="#FFFFFF"/>
          </g>
          <ellipse cx="153" cy="94" rx="13" ry="14" fill="#F8E2A8" stroke="#122B4C" stroke-width="2.4"/>
          <g class="wisp-pupil-r">
            <circle cx="153" cy="94" r="6.8" fill="#0F1D33"/>
            <circle cx="150.5" cy="90.5" r="2.6" fill="#FFFFFF"/>
            <circle cx="155.5" cy="97" r="1.3" fill="#FFFFFF"/>
          </g>
          <path d="M97 75 Q107 69 117 75" fill="none" stroke="#122B4C" stroke-width="2.2" stroke-linecap="round"/>
          <path d="M143 75 Q153 69 163 75" fill="none" stroke="#122B4C" stroke-width="2.2" stroke-linecap="round"/>
        </g>
        """
    else:
        pupil_dx = "2.2" if state == "curious" else "0"
        pupil_dy = "-3.2" if state == "thinking" else ("-1" if state == "excited" else "0")
        brows = ""
        if state == "curious":
            brows = (
                '<path d="M97 78 Q107 72 117 77" fill="none" stroke="#122B4C" stroke-width="2.2" stroke-linecap="round"/>'
                '<path d="M143 74 Q153 68 163 75" fill="none" stroke="#122B4C" stroke-width="2.2" stroke-linecap="round"/>'
            )
        elif state == "thinking":
            brows = (
                '<path d="M98 78 Q107 75 116 79" fill="none" stroke="#122B4C" stroke-width="2.2" stroke-linecap="round"/>'
                '<path d="M143 76 Q153 71 163 76" fill="none" stroke="#122B4C" stroke-width="2.2" stroke-linecap="round"/>'
            )
        eyes_svg = f"""
        <g class="wisp-eyes">
          {brows}
          <ellipse cx="107" cy="95" rx="11.5" ry="12.5" fill="#E8C276" stroke="#122B4C" stroke-width="2.2"/>
          <g class="wisp-pupil-l">
            <ellipse cx="{107 + float(pupil_dx)}" cy="{95 + float(pupil_dy)}" rx="8.6" ry="9.5" fill="#0F1D33"/>
            <circle cx="{104.2 + float(pupil_dx)}" cy="{91.5 + float(pupil_dy)}" r="3.1" fill="#FFFFFF"/>
            <circle cx="{110 + float(pupil_dx)}" cy="{98 + float(pupil_dy)}" r="1.4" fill="#FFFFFF"/>
          </g>
          <ellipse cx="153" cy="95" rx="11.5" ry="12.5" fill="#E8C276" stroke="#122B4C" stroke-width="2.2"/>
          <g class="wisp-pupil-r">
            <ellipse cx="{153 + float(pupil_dx)}" cy="{95 + float(pupil_dy)}" rx="8.6" ry="9.5" fill="#0F1D33"/>
            <circle cx="{150.2 + float(pupil_dx)}" cy="{91.5 + float(pupil_dy)}" r="3.1" fill="#FFFFFF"/>
            <circle cx="{156 + float(pupil_dx)}" cy="{98 + float(pupil_dy)}" r="1.4" fill="#FFFFFF"/>
          </g>
          <ellipse class="wisp-eyelid" cx="107" cy="95" rx="12" ry="13" fill="#34AEEC"/>
          <ellipse class="wisp-eyelid" cx="153" cy="95" rx="12" ry="13" fill="#34AEEC"/>
        </g>
        """

    # Mouth by expression
    if state in ("happy", "excited"):
        mouth_svg = """
        <path d="M116 111 Q130 116 144 111 Q141 125 130 125 Q119 125 116 111 Z" fill="#631F2C" stroke="#122B4C" stroke-width="2.2" stroke-linejoin="round"/>
        <path d="M122 121 Q130 116 138 121 Q134 125 130 125 Q126 125 122 121 Z" fill="#EE8A88"/>
        """
    elif state == "sleepy":
        mouth_svg = """
        <ellipse cx="130" cy="116" rx="5.5" ry="6.5" fill="#631F2C" stroke="#122B4C" stroke-width="2.1"/>
        <ellipse cx="130" cy="118.5" rx="3.2" ry="2.2" fill="#EE8A88"/>
        """
    elif state == "surprised":
        mouth_svg = """
        <ellipse cx="130" cy="116" rx="5" ry="6" fill="#631F2C" stroke="#122B4C" stroke-width="2.1"/>
        """
    elif state == "thinking":
        mouth_svg = """
        <path d="M123 114 Q130 112 137 115" fill="none" stroke="#122B4C" stroke-width="2.3" stroke-linecap="round"/>
        """
    elif state == "curious":
        mouth_svg = """
        <path d="M122 114 Q132 119 140 113" fill="none" stroke="#122B4C" stroke-width="2.3" stroke-linecap="round"/>
        """
    else:
        mouth_svg = """
        <path d="M119 112 Q130 121 141 112" fill="none" stroke="#122B4C" stroke-width="2.4" stroke-linecap="round"/>
        """

    # Arms pose by expression
    if state == "excited":
        arms_svg = """
        <g class="wisp-arm-l">
          <path d="M98 142 C78 122, 72 100, 82 94 C88 91, 95 97, 94 106 C96 116, 102 128, 106 138 Z" fill="#2CA9E8" stroke="#122B4C" stroke-width="2.4" stroke-linejoin="round"/>
        </g>
        <g class="wisp-arm-r">
          <path d="M162 142 C182 122, 188 100, 178 94 C172 91, 165 97, 166 106 C164 116, 158 128, 154 138 Z" fill="#2CA9E8" stroke="#122B4C" stroke-width="2.4" stroke-linejoin="round"/>
        </g>
        """
    elif state == "happy":
        arms_svg = """
        <g class="wisp-arm-l wisp-wave-arm">
          <path d="M97 146 C77 132, 71 112, 81 106 C88 102, 95 110, 94 120 C97 129, 102 136, 106 142 Z" fill="#2CA9E8" stroke="#122B4C" stroke-width="2.4" stroke-linejoin="round"/>
        </g>
        <g class="wisp-arm-r">
          <path d="M160 144 C172 156, 171 174, 158 178 C151 180, 146 173, 149 164 L152 148 Z" fill="#2CA9E8" stroke="#122B4C" stroke-width="2.4" stroke-linejoin="round"/>
        </g>
        """
    elif state == "thinking":
        arms_svg = """
        <g class="wisp-arm-l">
          <path d="M100 144 C88 156, 89 174, 102 178 C109 180, 114 173, 111 164 L108 148 Z" fill="#2CA9E8" stroke="#122B4C" stroke-width="2.4" stroke-linejoin="round"/>
        </g>
        <g class="wisp-arm-r">
          <path d="M160 145 C172 134, 166 116, 146 116 C140 116, 138 123, 145 127 C154 131, 155 138, 152 146 Z" fill="#2CA9E8" stroke="#122B4C" stroke-width="2.4" stroke-linejoin="round"/>
        </g>
        """
    else:
        arms_svg = """
        <g class="wisp-arm-l">
          <path d="M100 144 C88 156, 89 174, 102 178 C109 180, 114 173, 111 164 L108 148 Z" fill="#2CA9E8" stroke="#122B4C" stroke-width="2.4" stroke-linejoin="round"/>
        </g>
        <g class="wisp-arm-r">
          <path d="M160 144 C172 156, 171 174, 158 178 C151 180, 146 173, 149 164 L152 148 Z" fill="#2CA9E8" stroke="#122B4C" stroke-width="2.4" stroke-linejoin="round"/>
        </g>
        """

    # State-specific floating details
    fx_svg = ""
    if state == "curious":
        fx_svg = '<text class="wisp-fx-float" x="196" y="72" font-family="sans-serif" font-size="28" font-weight="800" fill="#2E7DD7">?</text>'
    elif state == "surprised":
        fx_svg = '<text class="wisp-fx-float" x="196" y="72" font-family="sans-serif" font-size="28" font-weight="800" fill="#F2B84B">!</text>'
    elif state == "thinking":
        fx_svg = (
            '<g class="wisp-fx-float">'
            '<circle cx="192" cy="64" r="5" fill="#FFFFFF" stroke="#7AAAE2" stroke-width="1.8"/>'
            '<circle cx="206" cy="48" r="8.5" fill="#FFFFFF" stroke="#7AAAE2" stroke-width="1.8"/>'
            '<circle cx="206" cy="48" r="2.5" fill="#F2C265"/>'
            "</g>"
        )
    elif state == "excited":
        fx_svg = (
            '<g class="wisp-fx-float">'
            '<path d="M46 56 L50 46 L54 56 L64 60 L54 64 L50 74 L46 64 L36 60 Z" fill="#F6C85F"/>'
            '<path d="M210 52 L213 44 L216 52 L224 55 L216 58 L213 66 L210 58 L202 55 Z" fill="#34AEEC"/>'
            "</g>"
        )
    elif state == "sleepy":
        fx_svg = (
            '<g class="wisp-fx-float">'
            '<text x="188" y="70" font-family="sans-serif" font-size="18" font-weight="800" fill="#4E73A8">z</text>'
            '<text x="204" y="54" font-family="sans-serif" font-size="23" font-weight="800" fill="#4E73A8" opacity="0.8">z</text>'
            "</g>"
        )

    # Mode-specific subtle prop
    prop_svg = ""
    if prop == "book":
        prop_svg = (
            '<g class="wisp-prop" transform="translate(34, 146) rotate(-10)">'
            '<path d="M0 5 Q14 0 21 6 L21 26 Q14 21 0 25 Z" fill="#FFFFFF" stroke="#122B4C" stroke-width="1.9"/>'
            '<path d="M42 5 Q28 0 21 6 L21 26 Q28 21 42 25 Z" fill="#E6F2FF" stroke="#122B4C" stroke-width="1.9"/>'
            '<line x1="5" y1="12" x2="15" y2="11" stroke="#3B8CEB" stroke-width="1.5"/>'
            '<line x1="27" y1="11" x2="37" y2="12" stroke="#3B8CEB" stroke-width="1.5"/>'
            "</g>"
        )
    elif prop == "laptop":
        prop_svg = (
            '<g class="wisp-prop" transform="translate(178, 142)">'
            '<rect x="3" y="0" width="36" height="24" rx="4" fill="#122B4C"/>'
            '<rect x="6" y="3" width="30" height="18" rx="2" fill="#DDF0FF"/>'
            '<text x="11" y="15" font-family="monospace" font-size="10" font-weight="700" fill="#1B64BA">&lt;/&gt;</text>'
            '<path d="M0 24 L42 24 L45 29 L-3 29 Z" fill="#B5D0EE" stroke="#122B4C" stroke-width="1.6"/>'
            "</g>"
        )
    elif prop == "star":
        prop_svg = (
            '<g class="wisp-prop" transform="translate(36, 134)">'
            '<path d="M18 0 L23 11 L35 13 L26 21 L29 33 L18 27 L7 33 L10 21 L1 13 L13 11 Z" '
            'fill="#F7CF65" stroke="#122B4C" stroke-width="1.9" stroke-linejoin="round"/>'
            "</g>"
        )
    elif prop == "lightbulb":
        prop_svg = (
            '<g class="wisp-prop" transform="translate(192, 78)">'
            '<circle cx="14" cy="14" r="13" fill="#FFF3B8" opacity="0.55"/>'
            '<path d="M14 3 C8 3, 4 8, 5 14 C6 18, 9 20, 10 23 L18 23 C19 20, 22 18, 23 14 C24 8, 20 3, 14 3 Z" '
            'fill="#FFE57F" stroke="#122B4C" stroke-width="1.8"/>'
            '<rect x="11" y="23" width="6" height="4" rx="1" fill="#C4D4E6" stroke="#122B4C" stroke-width="1.4"/>'
            "</g>"
        )

    raw_svg = f"""
<svg class="wisp-svg wisp-state-{state}" viewBox="0 0 260 226" width="100%" height="100%" role="img" aria-label="{DRAGON_NAME} baby blue dragon ({state})">
  <defs>
    <linearGradient id="sky_{uid}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#48BEF5"/>
      <stop offset="65%" stop-color="#28A4E6"/>
      <stop offset="100%" stop-color="#1986C9"/>
    </linearGradient>
    <linearGradient id="belly_{uid}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FFF0C2"/>
      <stop offset="100%" stop-color="#F6CE82"/>
    </linearGradient>
    <linearGradient id="horn_{uid}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FFECC0"/>
      <stop offset="100%" stop-color="#E7B866"/>
    </linearGradient>
  </defs>
  <ellipse class="wisp-shadow" cx="130" cy="204" rx="48" ry="10" fill="rgba(19, 43, 76, 0.14)"/>
  {fx_svg}
  <g class="wisp-char-flip">
    <g class="wisp-body-rig">
      <!-- Curved sky-blue tail with cream underside stripe -->
      <g class="wisp-tail">
        <path d="M162 174 C196 178, 218 158, 214 130 C212 119, 200 120, 201 132 C202 146, 188 158, 162 158 Z" fill="url(#sky_{uid})" stroke="#122B4C" stroke-width="2.5" stroke-linejoin="round"/>
        <path d="M166 172 C192 174, 208 160, 209 144 C203 153, 188 165, 164 166 Z" fill="#FADFA1"/>
      </g>
      <!-- Tiny cream & blue bat-like wings -->
      <g class="wisp-wing-l">
        <path d="M88 134 C56 112, 42 126, 46 150 C54 146, 62 152, 68 156 C74 148, 82 148, 90 148 Z" fill="#FADFA1" stroke="#122B4C" stroke-width="2.4" stroke-linejoin="round"/>
        <path d="M88 134 C66 118, 52 122, 46 136" fill="none" stroke="#2CA9E8" stroke-width="3.2" stroke-linecap="round"/>
      </g>
      <g class="wisp-wing-r">
        <path d="M172 134 C204 112, 218 126, 214 150 C206 146, 198 152, 192 156 C186 148, 178 148, 170 148 Z" fill="#FADFA1" stroke="#122B4C" stroke-width="2.4" stroke-linejoin="round"/>
        <path d="M172 134 C194 118, 208 122, 214 136" fill="none" stroke="#2CA9E8" stroke-width="3.2" stroke-linecap="round"/>
      </g>
      <!-- Torso & cream ribbed belly -->
      <g class="wisp-torso">
        <ellipse cx="130" cy="154" rx="40" ry="38" fill="url(#sky_{uid})" stroke="#122B4C" stroke-width="2.6"/>
        <ellipse cx="130" cy="158" rx="25" ry="29" fill="url(#belly_{uid})" stroke="#D9AF5F" stroke-width="1.6"/>
        <path d="M111 143 Q130 148 149 143" fill="none" stroke="#D9AF5F" stroke-width="1.7" stroke-linecap="round"/>
        <path d="M107 154 Q130 160 153 154" fill="none" stroke="#D9AF5F" stroke-width="1.7" stroke-linecap="round"/>
        <path d="M108 166 Q130 172 152 166" fill="none" stroke="#D9AF5F" stroke-width="1.7" stroke-linecap="round"/>
        <path d="M113 177 Q130 182 147 177" fill="none" stroke="#D9AF5F" stroke-width="1.6" stroke-linecap="round"/>
      </g>
      <!-- Walking animated feet -->
      <g class="wisp-foot-l">
        <ellipse cx="106" cy="189" rx="14" ry="9.5" fill="#2CA9E8" stroke="#122B4C" stroke-width="2.4"/>
        <line x1="100" y1="191" x2="100" y2="196" stroke="#122B4C" stroke-width="1.8" stroke-linecap="round"/>
        <line x1="106" y1="192" x2="106" y2="197" stroke="#122B4C" stroke-width="1.8" stroke-linecap="round"/>
      </g>
      <g class="wisp-foot-r">
        <ellipse cx="154" cy="189" rx="14" ry="9.5" fill="#2CA9E8" stroke="#122B4C" stroke-width="2.4"/>
        <line x1="154" y1="192" x2="154" y2="197" stroke="#122B4C" stroke-width="1.8" stroke-linecap="round"/>
        <line x1="160" y1="191" x2="160" y2="196" stroke="#122B4C" stroke-width="1.8" stroke-linecap="round"/>
      </g>
      {arms_svg}
      <!-- Head group with horns, ear-fins, hair tuft, eyes & smile -->
      <g class="wisp-head" {head_transform}>
        <!-- Cheek fins / ears -->
        <path d="M84 82 C62 72, 62 90, 80 96 Z" fill="#2CA9E8" stroke="#122B4C" stroke-width="2.3" stroke-linejoin="round"/>
        <path d="M82 96 C66 96, 67 108, 84 108 Z" fill="#2296D8" stroke="#122B4C" stroke-width="2.1" stroke-linejoin="round"/>
        <path d="M176 82 C198 72, 198 90, 180 96 Z" fill="#2CA9E8" stroke="#122B4C" stroke-width="2.3" stroke-linejoin="round"/>
        <path d="M178 96 C194 96, 193 108, 176 108 Z" fill="#2296D8" stroke="#122B4C" stroke-width="2.1" stroke-linejoin="round"/>
        <!-- Curved golden horns with ridge bands -->
        <path d="M100 66 C90 46, 98 30, 110 34 C107 44, 110 55, 116 64 Z" fill="url(#horn_{uid})" stroke="#122B4C" stroke-width="2.3" stroke-linejoin="round"/>
        <path d="M98 52 Q105 51 111 54" fill="none" stroke="#D1A14E" stroke-width="1.6"/>
        <path d="M99 43 Q105 42 109 45" fill="none" stroke="#D1A14E" stroke-width="1.5"/>
        <path d="M160 66 C170 46, 162 30, 150 34 C153 44, 150 55, 144 64 Z" fill="url(#horn_{uid})" stroke="#122B4C" stroke-width="2.3" stroke-linejoin="round"/>
        <path d="M149 54 Q155 51 162 52" fill="none" stroke="#D1A14E" stroke-width="1.6"/>
        <path d="M151 45 Q155 42 161 43" fill="none" stroke="#D1A14E" stroke-width="1.5"/>
        <!-- Hair tuft -->
        <path d="M120 62 L124 47 L130 56 L136 46 L140 62 Z" fill="#34AEEC" stroke="#122B4C" stroke-width="2.1" stroke-linejoin="round"/>
        <!-- Head silhouette -->
        <ellipse cx="130" cy="96" rx="48" ry="38" fill="url(#sky_{uid})" stroke="#122B4C" stroke-width="2.6"/>
        <ellipse cx="96" cy="108" rx="7.5" ry="4.5" fill="#77CCF7" opacity="0.55"/>
        <ellipse cx="164" cy="108" rx="7.5" ry="4.5" fill="#77CCF7" opacity="0.55"/>
        {eyes_svg}
        <circle cx="125" cy="103" r="1.4" fill="#122B4C"/>
        <circle cx="135" cy="103" r="1.4" fill="#122B4C"/>
        {mouth_svg}
      </g>
      {prop_svg}
    </g>
  </g>
</svg>
"""
    return compact_markup(raw_svg)


@lru_cache(maxsize=1)
def get_dragon_animation_css() -> str:
    """Return lightweight GPU-accelerated CSS animations for Wisp's idle, walk, fly, and mood states."""
    raw_css = """
<style id="wisp-living-css">
@keyframes wispBreathe {
  0%, 100% { transform: scale(1, 1); }
  50% { transform: scale(1.022, 0.98); }
}
@keyframes wispTailSway {
  0%, 100% { transform: rotate(0deg); }
  45% { transform: rotate(7deg); }
  80% { transform: rotate(-5deg); }
}
@keyframes wispBlink {
  0%, 92%, 100% { transform: scaleY(0); opacity: 0; }
  95% { transform: scaleY(1); opacity: 1; }
}
@keyframes wispWingIdleL {
  0%, 76%, 100% { transform: rotate(0deg); }
  84% { transform: rotate(-16deg); }
  92% { transform: rotate(4deg); }
}
@keyframes wispWingIdleR {
  0%, 76%, 100% { transform: rotate(0deg); }
  84% { transform: rotate(16deg); }
  92% { transform: rotate(-4deg); }
}
@keyframes wispWingFlyL {
  0%, 100% { transform: rotate(6deg); }
  50% { transform: rotate(-28deg); }
}
@keyframes wispWingFlyR {
  0%, 100% { transform: rotate(-6deg); }
  50% { transform: rotate(28deg); }
}
@keyframes wispWalkFootL {
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  35% { transform: translateY(-6px) rotate(-10deg); }
  70% { transform: translateY(1px) rotate(4deg); }
}
@keyframes wispWalkFootR {
  0%, 100% { transform: translateY(1px) rotate(4deg); }
  35% { transform: translateY(0px) rotate(0deg); }
  70% { transform: translateY(-6px) rotate(10deg); }
}
@keyframes wispWalkBob {
  0%, 100% { transform: translateY(0px); }
  25% { transform: translateY(-3px); }
  50% { transform: translateY(0px); }
  75% { transform: translateY(-3px); }
}
@keyframes wispFlyBob {
  0%, 100% { transform: translateY(-4px); }
  50% { transform: translateY(-13px); }
}
@keyframes wispWaveArm {
  0%, 100% { transform: rotate(0deg); }
  35% { transform: rotate(-16deg); }
  70% { transform: rotate(8deg); }
}
@keyframes wispExcitedJump {
  0%, 100% { transform: translateY(0px) scale(1); }
  40% { transform: translateY(-13px) scale(1.03); }
  70% { transform: translateY(-3px) scale(0.99); }
}
@keyframes wispThinkTilt {
  0%, 100% { transform: rotate(-2deg); }
  50% { transform: rotate(3deg); }
}
@keyframes wispFxFloat {
  0%, 100% { transform: translateY(0px); opacity: 0.88; }
  50% { transform: translateY(-5px); opacity: 1; }
}

.wisp-svg .wisp-tail { transform-origin: 162px 164px; animation: wispTailSway 3.5s ease-in-out infinite; }
.wisp-svg .wisp-wing-l { transform-origin: 88px 140px; animation: wispWingIdleL 5.5s ease-in-out infinite; }
.wisp-svg .wisp-wing-r { transform-origin: 172px 140px; animation: wispWingIdleR 5.5s ease-in-out infinite; }
.wisp-svg .wisp-eyelid { transform-origin: center; transform-box: fill-box; animation: wispBlink 4.6s ease-in-out infinite; }
.wisp-svg .wisp-torso { transform-origin: 130px 175px; animation: wispBreathe 3.4s ease-in-out infinite; }
.wisp-svg .wisp-fx-float, .wisp-svg .wisp-prop { animation: wispFxFloat 2.6s ease-in-out infinite; }

.wisp-svg.wisp-state-happy .wisp-wave-arm { transform-origin: 102px 142px; animation: wispWaveArm 0.7s ease-in-out infinite; }
.wisp-svg.wisp-state-thinking .wisp-head { transform-origin: 130px 120px; animation: wispThinkTilt 2.8s ease-in-out infinite; }
.wisp-svg.wisp-state-excited .wisp-body-rig { animation: wispExcitedJump 0.95s ease-in-out infinite; }
.wisp-svg.wisp-state-excited .wisp-wing-l { animation: wispWingFlyL 0.36s ease-in-out infinite; }
.wisp-svg.wisp-state-excited .wisp-wing-r { animation: wispWingFlyR 0.36s ease-in-out infinite; }
.wisp-svg.wisp-state-sleepy .wisp-torso { animation: wispBreathe 4.4s ease-in-out infinite; }
.wisp-svg.wisp-state-sleepy .wisp-tail { animation-duration: 7s; }

/* Walking locomotion */
.wisp-loco-walking .wisp-svg .wisp-body-rig { animation: wispWalkBob 0.52s ease-in-out infinite; }
.wisp-loco-walking .wisp-svg .wisp-foot-l { transform-origin: 106px 186px; animation: wispWalkFootL 0.52s ease-in-out infinite; }
.wisp-loco-walking .wisp-svg .wisp-foot-r { transform-origin: 154px 186px; animation: wispWalkFootR 0.52s ease-in-out infinite; }
.wisp-loco-walking .wisp-svg .wisp-tail { animation-duration: 0.7s; }

/* Flying locomotion */
.wisp-loco-flying .wisp-svg .wisp-body-rig { animation: wispFlyBob 0.75s ease-in-out infinite; }
.wisp-loco-flying .wisp-svg .wisp-wing-l { animation: wispWingFlyL 0.3s ease-in-out infinite; }
.wisp-loco-flying .wisp-svg .wisp-wing-r { animation: wispWingFlyR 0.3s ease-in-out infinite; }
.wisp-loco-flying .wisp-svg .wisp-shadow { transform-origin: 130px 204px; transform: scale(0.65); opacity: 0.45; }

/* Facing left flip */
.wisp-facing-left .wisp-char-flip { transform-origin: 130px 130px; transform: scaleX(-1); }

/* Autonomous roaming dragon container: NO corner card/box, pure character on screen */
#wisp-roam-layer {
  position: fixed;
  left: 0;
  top: 0;
  width: 118px;
  height: 114px;
  z-index: 9990;
  pointer-events: auto;
  cursor: grab;
  user-select: none;
  -webkit-user-select: none;
  touch-action: none;
  will-change: transform;
  background: transparent;
  border: none;
}
#wisp-roam-layer:active {
  cursor: grabbing;
}
#wisp-roam-layer.wisp-hidden-tab * {
  animation-play-state: paused !important;
}
#wisp-roam-bubble {
  position: absolute;
  bottom: 108%;
  left: 50%;
  transform: translateX(-50%) translateY(6px) scale(0.95);
  min-width: 135px;
  max-width: 215px;
  background: rgba(255, 255, 255, 0.96);
  color: #13294B;
  border: 1px solid #BFD5EE;
  border-radius: 14px;
  padding: 6px 10px;
  font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif;
  font-size: 12px;
  font-weight: 600;
  line-height: 1.3;
  text-align: center;
  box-shadow: 0 8px 20px rgba(19, 41, 75, 0.14);
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.2s ease, transform 0.2s ease;
  white-space: normal;
}
#wisp-roam-bubble.visible {
  opacity: 1;
  transform: translateX(-50%) translateY(0) scale(1);
}

@media (max-width: 768px) {
  #wisp-roam-layer {
    width: 86px;
    height: 84px;
  }
  #wisp-roam-bubble {
    font-size: 11px;
    max-width: 165px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .wisp-svg *, #wisp-roam-layer, #wisp-roam-bubble {
    animation: none !important;
    transition: none !important;
  }
}
</style>
"""
    return compact_markup(raw_css)


def _all_expressions_map(prop: str) -> dict[str, str]:
    """Pre-render all 7 expression SVGs for instant zero-rerun client transitions."""
    return {
        expr: build_living_wisp_svg(anim_state=expr, prop=prop, instance_id="roam")
        for expr in ALL_EXPRESSIONS
    }


def inject_roaming_wisp(
    *,
    anim_state: str,
    prop: str,
    whisper: str,
    seq: int,
    show_bubble: bool = False,
) -> None:
    """Mount or update the autonomous, draggable, walking & flying Wisp character in the parent DOM."""
    payload = json.dumps(
        {
            "state": anim_state if anim_state in ALL_EXPRESSIONS else "idle",
            "prop": prop,
            "whisper": whisper,
            "showBubble": show_bubble,
            "svgs": _all_expressions_map(prop),
            "css": get_dragon_animation_css(),
            "clickMessages": WISP_CLICK_MESSAGES,
            "seq": seq,
        }
    )

    script_html = f"""
<script>
(function() {{
  const data = {payload};
  let pWin, pDoc;
  try {{
    pWin = window.parent;
    pDoc = pWin.document;
    if (!pDoc || !pDoc.body) return;
  }} catch (e) {{
    return;
  }}

  if (!pWin.__wispRoamer) {{
    if (!pDoc.getElementById("wisp-living-css")) {{
      pDoc.head.insertAdjacentHTML("beforeend", data.css);
    }}

    const layer = pDoc.createElement("div");
    layer.id = "wisp-roam-layer";
    layer.setAttribute("role", "button");
    layer.setAttribute("tabindex", "0");
    layer.setAttribute("aria-label", "Wisp interactive dragon companion — click, double-click to fly, or drag to move");
    layer.innerHTML = `<div id="wisp-roam-bubble" aria-live="polite"></div><div id="wisp-roam-sprite"></div>`;
    pDoc.body.appendChild(layer);

    const bubble = pDoc.getElementById("wisp-roam-bubble");
    const sprite = pDoc.getElementById("wisp-roam-sprite");
    const reducedMotion = pWin.matchMedia && pWin.matchMedia("(prefers-reduced-motion: reduce)").matches;

    const getBounds = () => {{
      const vw = pWin.innerWidth || 1024;
      const vh = pWin.innerHeight || 768;
      const isMobile = vw <= 768;
      const w = isMobile ? 86 : 118;
      const h = isMobile ? 84 : 114;
      const sidebar = pDoc.querySelector('section[data-testid="stSidebar"]');
      let leftMin = 14;
      if (!isMobile && sidebar) {{
        const sr = sidebar.getBoundingClientRect();
        if (sr.width > 40 && sr.right > 40 && sr.right < vw * 0.5) {{
          leftMin = Math.round(sr.right + 16);
        }}
      }}
      const topMin = isMobile ? 56 : 70;
      const rightMax = Math.max(leftMin + 20, vw - w - 18);
      const bottomMax = Math.max(topMin + 20, vh - h - 138);
      return {{ leftMin, rightMax, topMin, bottomMax, w, h }};
    }};

    const clampPos = (x, y) => {{
      const b = getBounds();
      return {{
        x: Math.min(b.rightMax, Math.max(b.leftMin, x)),
        y: Math.min(b.bottomMax, Math.max(b.topMin, y)),
      }};
    }};

    let saved = null;
    try {{
      saved = JSON.parse(pWin.sessionStorage.getItem("wisp_roamer_pos") || "null");
    }} catch (e) {{}}
    const initB = getBounds();
    const startPos = saved ? clampPos(saved.x, saved.y) : {{
      x: Math.max(initB.leftMin, initB.rightMax - 30),
      y: Math.max(initB.topMin, Math.round((initB.topMin + initB.bottomMax) * 0.55)),
    }};

    const roamer = {{
      x: startPos.x,
      y: startPos.y,
      facingLeft: false,
      loco: "resting", // resting | walking | flying | dragging
      expr: "idle",
      baseExpr: "idle",
      svgs: data.svgs,
      clickMessages: data.clickMessages,
      clickIdx: 0,
      lastSeq: -1,
      bubbleTimer: null,
      roamTimer: null,
      settleTimer: null,
      typingTimer: null,
      inactivityTimer: null,
      moveAnimId: null,
      drag: null,
      rafEyes: false,
      pointer: {{ x: startPos.x, y: startPos.y }},

      savePos() {{
        try {{
          pWin.sessionStorage.setItem("wisp_roamer_pos", JSON.stringify({{ x: roamer.x, y: roamer.y }}));
        }} catch (e) {{}}
      }},

      applyTransform() {{
        layer.style.transform = `translate3d(${{roamer.x.toFixed(1)}}px, ${{roamer.y.toFixed(1)}}px, 0)`;
        layer.classList.toggle("wisp-facing-left", roamer.facingLeft);
        layer.classList.toggle("wisp-loco-walking", roamer.loco === "walking");
        layer.classList.toggle("wisp-loco-flying", roamer.loco === "flying" || roamer.loco === "dragging");
      }},

      setExpr(nextExpr) {{
        if (!roamer.svgs[nextExpr]) nextExpr = "idle";
        if (roamer.expr === nextExpr && sprite.innerHTML) return;
        roamer.expr = nextExpr;
        sprite.innerHTML = roamer.svgs[nextExpr];
      }},

      showBubble(msg, ms) {{
        if (!msg) return;
        bubble.textContent = msg;
        bubble.classList.add("visible");
        clearTimeout(roamer.bubbleTimer);
        if (ms > 0) {{
          roamer.bubbleTimer = setTimeout(() => bubble.classList.remove("visible"), ms);
        }}
      }},

      updateEyes(tx, ty) {{
        if (reducedMotion || roamer.expr === "sleepy") return;
        const rect = layer.getBoundingClientRect();
        if (!rect.width) return;
        const cx = rect.left + rect.width * 0.5;
        const cy = rect.top + rect.height * 0.42;
        const dx = tx - cx;
        const dy = ty - cy;
        const dist = Math.hypot(dx, dy) || 1;
        const ox = ((roamer.facingLeft ? -dx : dx) / dist) * Math.min(3.2, dist / 35);
        const oy = (dy / dist) * Math.min(3.2, dist / 35);
        layer.querySelectorAll(".wisp-pupil-l, .wisp-pupil-r").forEach((el) => {{
          el.style.transform = `translate(${{ox.toFixed(2)}}px, ${{oy.toFixed(2)}}px)`;
        }});
      }},

      stopMove() {{
        if (roamer.moveAnimId) {{
          pWin.cancelAnimationFrame(roamer.moveAnimId);
          roamer.moveAnimId = null;
        }}
      }},

      moveTo(targetX, targetY, mode, onDone) {{
        if (reducedMotion || roamer.drag) return;
        roamer.stopMove();
        const dest = clampPos(targetX, targetY);
        const startX = roamer.x;
        const startY = roamer.y;
        const dx = dest.x - startX;
        const dy = dest.y - startY;
        const dist = Math.hypot(dx, dy);
        if (dist < 12) {{
          if (onDone) onDone();
          return;
        }}
        roamer.facingLeft = dx < -4;
        roamer.loco = mode; // walking or flying
        if (mode === "flying") {{
          roamer.setExpr("excited");
        }} else {{
          roamer.setExpr("idle");
        }}
        const speed = mode === "flying" ? 135 : 58; // px/sec gentle pace
        const duration = Math.min(5200, Math.max(1200, (dist / speed) * 1000));
        const t0 = performance.now();

        const step = (now) => {{
          if (roamer.drag) return;
          const p = Math.min(1, (now - t0) / duration);
          const ease = p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2;
          const arcLift = mode === "flying" ? Math.sin(p * Math.PI) * -32 : 0;
          roamer.x = startX + dx * ease;
          roamer.y = startY + dy * ease + arcLift;
          roamer.applyTransform();
          if (p < 1) {{
            roamer.moveAnimId = pWin.requestAnimationFrame(step);
          }} else {{
            roamer.moveAnimId = null;
            roamer.x = dest.x;
            roamer.y = dest.y;
            roamer.loco = "resting";
            roamer.setExpr(roamer.baseExpr === "sleepy" ? "sleepy" : "idle");
            roamer.applyTransform();
            roamer.savePos();
            if (onDone) onDone();
          }}
        }};
        roamer.moveAnimId = pWin.requestAnimationFrame(step);
      }},

      scheduleNextRoam() {{
        clearTimeout(roamer.roamTimer);
        if (reducedMotion) return;
        const delay = 5500 + Math.random() * 4500;
        roamer.roamTimer = setTimeout(() => {{
          if (!roamer.drag && !pDoc.hidden && roamer.baseExpr !== "thinking" && roamer.baseExpr !== "sleepy") {{
            const b = getBounds();
            const roll = Math.random();
            if (roll < 0.48) {{
              // Walk to a nearby open spot
              const tx = b.leftMin + Math.random() * (b.rightMax - b.leftMin);
              const ty = Math.min(b.bottomMax, Math.max(b.topMin, roamer.y + (Math.random() - 0.5) * 90));
              roamer.moveTo(tx, ty, "walking", () => roamer.scheduleNextRoam());
              return;
            }} else if (roll < 0.78) {{
              // Fly to a new perch across the screen
              const tx = b.leftMin + Math.random() * (b.rightMax - b.leftMin);
              const ty = b.topMin + Math.random() * (b.bottomMax - b.topMin);
              roamer.moveTo(tx, ty, "flying", () => roamer.scheduleNextRoam());
              return;
            }} else {{
              // Curious look around in place
              roamer.setExpr("curious");
              setTimeout(() => {{
                if (roamer.loco === "resting" && roamer.baseExpr !== "thinking") roamer.setExpr("idle");
              }}, 2000);
            }}
          }}
          roamer.scheduleNextRoam();
        }}, delay);
      }},

      resetInactivity() {{
        clearTimeout(roamer.inactivityTimer);
        if (roamer.expr === "sleepy" && roamer.baseExpr !== "sleepy") {{
          roamer.setExpr(roamer.baseExpr || "idle");
        }}
        roamer.inactivityTimer = setTimeout(() => {{
          if (roamer.loco === "resting" && roamer.baseExpr !== "thinking") {{
            roamer.setExpr("sleepy");
          }}
        }}, 75000);
      }},

      syncFromPython(next) {{
        roamer.svgs = next.svgs;
        roamer.clickMessages = next.clickMessages || [];
        roamer.baseExpr = next.state;

        const isNewEvent = next.seq !== roamer.lastSeq;
        roamer.lastSeq = next.seq;

        // Re-render current expression SVG cleanly with updated prop
        sprite.innerHTML = roamer.svgs[roamer.expr] || roamer.svgs[next.state] || roamer.svgs.idle;
        roamer.applyTransform();

        if (!isNewEvent) return;
        clearTimeout(roamer.settleTimer);

        if (next.state === "thinking") {{
          roamer.stopMove();
          roamer.loco = "resting";
          roamer.setExpr("thinking");
          roamer.applyTransform();
          roamer.showBubble(next.whisper || "Hmm, let me think...", 0);
        }} else if (next.state === "excited") {{
          roamer.setExpr("excited");
          if (next.showBubble && next.whisper) roamer.showBubble(next.whisper, 3200);
          roamer.settleTimer = setTimeout(() => {{
            if (roamer.baseExpr === "excited" && roamer.loco === "resting") {{
              roamer.baseExpr = "idle";
              roamer.setExpr("idle");
            }}
          }}, 3600);
        }} else if (next.state === "sleepy") {{
          roamer.stopMove();
          roamer.loco = "resting";
          roamer.setExpr("sleepy");
          roamer.applyTransform();
          if (next.showBubble && next.whisper) roamer.showBubble(next.whisper, 3200);
        }} else {{
          roamer.setExpr(next.state);
          if (next.showBubble && next.whisper) roamer.showBubble(next.whisper, 3000);
          if (next.state !== "idle") {{
            roamer.settleTimer = setTimeout(() => {{
              if (roamer.loco === "resting" && roamer.baseExpr !== "thinking" && roamer.baseExpr !== "sleepy") {{
                roamer.baseExpr = "idle";
                roamer.setExpr("idle");
              }}
            }}, 3400);
          }}
        }}
      }}
    }};

    // Pointer Drag & Drop + Click + Double-Click (mouse & touch)
    let clickTimer = null;
    layer.addEventListener("pointerdown", (ev) => {{
      if (ev.button !== undefined && ev.button !== 0) return;
      roamer.resetInactivity();
      roamer.stopMove();
      try {{ layer.setPointerCapture(ev.pointerId); }} catch (e) {{}}
      roamer.drag = {{
        startX: ev.clientX,
        startY: ev.clientY,
        origX: roamer.x,
        origY: roamer.y,
        moved: false,
      }};
    }});

    layer.addEventListener("pointermove", (ev) => {{
      if (!roamer.drag) return;
      const dx = ev.clientX - roamer.drag.startX;
      const dy = ev.clientY - roamer.drag.startY;
      if (!roamer.drag.moved && Math.hypot(dx, dy) > 6) {{
        roamer.drag.moved = true;
        roamer.loco = "dragging";
        roamer.setExpr("surprised");
      }}
      if (roamer.drag.moved) {{
        const pos = clampPos(roamer.drag.origX + dx, roamer.drag.origY + dy);
        roamer.facingLeft = dx < -3;
        roamer.x = pos.x;
        roamer.y = pos.y;
        roamer.applyTransform();
      }}
    }});

    const endDragOrClick = (ev) => {{
      if (!roamer.drag) return;
      const wasMoved = roamer.drag.moved;
      roamer.drag = null;
      try {{ layer.releasePointerCapture(ev.pointerId); }} catch (e) {{}}
      if (wasMoved) {{
        roamer.loco = "resting";
        roamer.setExpr("happy");
        roamer.applyTransform();
        roamer.savePos();
        roamer.showBubble("Wheee! Nice spot!", 2400);
        setTimeout(() => {{ if (roamer.loco === "resting") roamer.setExpr("idle"); }}, 1800);
        return;
      }}
      // Single click vs Double click handling
      if (clickTimer) {{
        clearTimeout(clickTimer);
        clickTimer = null;
        // Double-click -> Fly across the screen!
        const b = getBounds();
        const tx = b.leftMin + Math.random() * (b.rightMax - b.leftMin);
        const ty = b.topMin + Math.random() * (b.bottomMax - b.topMin);
        roamer.showBubble("Wheee! Look at me fly!", 2400);
        roamer.moveTo(tx, ty, "flying", () => roamer.scheduleNextRoam());
      }} else {{
        clickTimer = setTimeout(() => {{
          clickTimer = null;
          // Repeated clicks cycle playful distinct expressions
          const cycle = ["happy", "surprised", "excited", "curious", "thinking", "sleepy"];
          const nextExpr = cycle[roamer.clickIdx % cycle.length];
          const msg = roamer.clickMessages[roamer.clickIdx % roamer.clickMessages.length];
          roamer.clickIdx += 1;
          roamer.baseExpr = nextExpr === "sleepy" ? "idle" : nextExpr;
          roamer.setExpr(nextExpr);
          roamer.showBubble(msg, 2800);
          clearTimeout(roamer.settleTimer);
          roamer.settleTimer = setTimeout(() => {{
            if (roamer.loco === "resting") roamer.setExpr("idle");
          }}, 2800);
        }}, 220);
      }}
    }};

    layer.addEventListener("pointerup", endDragOrClick);
    layer.addEventListener("pointercancel", endDragOrClick);

    // Hover turns eyes toward cursor
    layer.addEventListener("pointerenter", (ev) => {{
      roamer.resetInactivity();
      if (roamer.expr === "idle") roamer.setExpr("curious");
      roamer.updateEyes(ev.clientX, ev.clientY);
    }});
    layer.addEventListener("pointerleave", () => {{
      if (roamer.expr === "curious" && roamer.loco === "resting" && roamer.baseExpr === "idle") {{
        roamer.setExpr("idle");
      }}
    }});

    // Global eye-tracking (RAF-throttled)
    pDoc.addEventListener("mousemove", (ev) => {{
      roamer.pointer = {{ x: ev.clientX, y: ev.clientY }};
      roamer.resetInactivity();
      if (reducedMotion || roamer.rafEyes) return;
      roamer.rafEyes = true;
      pWin.requestAnimationFrame(() => {{
        roamer.rafEyes = false;
        roamer.updateEyes(roamer.pointer.x, roamer.pointer.y);
      }});
    }}, {{ passive: true }});

    // Typing reactivity
    const onInputFocus = (ev) => {{
      const tag = (ev.target && ev.target.tagName || "").toLowerCase();
      if (tag !== "textarea" && tag !== "input") return;
      roamer.resetInactivity();
      if (roamer.baseExpr === "thinking") return;
      const r = ev.target.getBoundingClientRect();
      roamer.updateEyes(r.left + r.width * 0.5, r.top + r.height * 0.5);
      roamer.setExpr("curious");
      clearTimeout(roamer.typingTimer);
      roamer.typingTimer = setTimeout(() => {{
        if (roamer.loco === "resting" && roamer.baseExpr !== "thinking") roamer.setExpr("idle");
      }}, 2200);
    }};
    pDoc.addEventListener("input", onInputFocus, {{ passive: true }});
    pDoc.addEventListener("focusin", onInputFocus, {{ passive: true }});

    // Keep inside viewport on window resize
    pWin.addEventListener("resize", () => {{
      const clamped = clampPos(roamer.x, roamer.y);
      roamer.x = clamped.x;
      roamer.y = clamped.y;
      roamer.applyTransform();
    }});

    pDoc.addEventListener("visibilitychange", () => {{
      layer.classList.toggle("wisp-hidden-tab", pDoc.hidden);
    }});

    pWin.__wispRoamer = roamer;
    roamer.applyTransform();
    roamer.scheduleNextRoam();
    roamer.resetInactivity();
  }}

  pWin.__wispRoamer.syncFromPython(data);
}})();
</script>
"""
    if hasattr(st, "iframe"):
        st.iframe(script_html, width=1, height=1)
    else:
        components.html(script_html, height=0)
