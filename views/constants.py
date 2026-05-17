# ──────────────────────────────────────────────────────────────────────────────
# UI Constants — Colors and Fonts
#
# Centralizing colors and fonts here means we can change the whole app's
# look by editing this one file instead of hunting through every view.
# All view files import these with: from views.constants import *
# ──────────────────────────────────────────────────────────────────────────────

# Color palette — inspired by Facebook's design
BG         = "#f0f2f5"   # light grey — main background
WHITE      = "#ffffff"   # white — card backgrounds
BLUE       = "#1877f2"   # Facebook-style blue — primary buttons, accents
BLUE_DARK  = "#0a5dc8"   # darker blue — button hover/active state
TEXT       = "#050505"   # near-black — main text
TEXT_LIGHT = "#65676b"   # medium grey — subtitles, placeholder hints
BORDER     = "#dddfe2"   # light grey — dividers and borders
SIDEBAR_BG = "#ffffff"   # white — sidebar background
HOVER      = "#e4e6ea"   # hover background for sidebar buttons
RED        = "#e74c3c"   # red — logout button, error accents
GREEN      = "#27ae60"   # green — register button, success accents
CARD_BG    = "#ffffff"   # card background (same as WHITE)

# Font tuples — tkinter format: (family, size) or (family, size, style)
FONT_TITLE   = ("Helvetica", 22, "bold")   # page titles like "Friends", "Statistics"
FONT_HEADING = ("Helvetica", 14, "bold")   # section headings, usernames in lists
FONT_NORMAL  = ("Helvetica", 11)           # standard body text and labels
FONT_SMALL   = ("Helvetica", 9)            # secondary info, timestamps, hints
FONT_BTN     = ("Helvetica", 11, "bold")   # button labels
