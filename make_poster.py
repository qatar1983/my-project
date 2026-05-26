from PIL import Image, ImageDraw, ImageFont
import math, os

FONTS = r"C:\Users\admin\.claude\skills\canvas-design\canvas-fonts"

W, H = 900, 1200
BG       = (15, 17, 20)        # near-black
ORANGE   = (249, 115, 22)      # #F97316
GREEN    = (34, 197, 94)       # #22C55E
WHITE    = (248, 250, 252)      # #F8FAFC
CHARCOAL = (31, 41, 55)        # #1F2937
MUTED    = (55, 65, 79)        # #374151

img = Image.new("RGB", (W, H), BG)
d   = ImageDraw.Draw(img)

# ── Load fonts ──────────────────────────────────────────────────────────────
def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)

big_bold   = font("BigShoulders-Bold.ttf",    200)
big_reg    = font("BigShoulders-Regular.ttf",  28)
bricolage  = font("BricolageGrotesque-Bold.ttf", 14)
bricolage_r= font("BricolageGrotesque-Regular.ttf", 13)
geist_mono = font("GeistMono-Regular.ttf",     11)
outfit_b   = font("Outfit-Bold.ttf",           48)
outfit_r   = font("Outfit-Regular.ttf",        16)
work_bold  = font("WorkSans-Bold.ttf",         72)
work_reg   = font("WorkSans-Regular.ttf",      13)

# ── Background grid (subtle muscle-fiber texture) ───────────────────────────
for x in range(0, W, 24):
    d.line([(x, 0), (x, H)], fill=(22, 24, 28), width=1)
for y in range(0, H, 24):
    d.line([(0, y), (W, y)], fill=(22, 24, 28), width=1)

# ── Diagonal slash — kinetic fragment ────────────────────────────────────────
slash_pts = [(W * 0.55, 0), (W * 1.05, 0), (W * 0.75, H * 0.68), (W * 0.25, H * 0.68)]
d.polygon(slash_pts, fill=(25, 28, 33))

# ── Large orange block (left sidebar energy bar) ─────────────────────────────
d.rectangle([0, 0, 12, H], fill=ORANGE)

# ── Top accent line ───────────────────────────────────────────────────────────
d.rectangle([12, 56, W, 60], fill=ORANGE)

# ── IRON keyword — monumental type ───────────────────────────────────────────
d.text((-8, 100), "IRON", font=big_bold, fill=ORANGE)

# ── WILL underneath ───────────────────────────────────────────────────────────
d.text((-8, 290), "WILL", font=big_bold, fill=WHITE)

# ── Thin divider + overline label ─────────────────────────────────────────────
d.rectangle([32, 490, 520, 492], fill=MUTED)
d.text((32, 472), "KINETIC  IRON  ATHLETIC  CLUB", font=work_reg, fill=MUTED)

# ── Main tagline ──────────────────────────────────────────────────────────────
d.text((32, 502), "FORGE YOURSELF.", font=outfit_b, fill=WHITE)
d.text((32, 556), "EVERY REP A RECKONING.", font=outfit_b, fill=ORANGE)

# ── Body copy block ───────────────────────────────────────────────────────────
lines = [
    "The weight does not care about your excuses.",
    "It only responds to effort, discipline, and time.",
    "This is where that transformation begins.",
]
y_txt = 630
for line in lines:
    d.text((32, y_txt), line, font=outfit_r, fill=(160, 170, 185))
    y_txt += 26

# ── Green accent wedge (bottom-right kinetic fragment) ───────────────────────
wedge = [(W - 200, H), (W, H - 90), (W, H)]
d.polygon(wedge, fill=GREEN)

# ── Bottom info bar ───────────────────────────────────────────────────────────
d.rectangle([0, H - 140, W, H - 138], fill=MUTED)
d.rectangle([0, H - 138, W, H], fill=CHARCOAL)

# Days row
days = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
times = ["6AM–10PM", "6AM–10PM", "6AM–10PM", "6AM–10PM", "6AM–11PM", "7AM–9PM", "8AM–6PM"]
col_w = W // 7
for i, (day, t) in enumerate(zip(days, times)):
    x = 12 + i * col_w
    d.text((x, H - 126), day, font=bricolage, fill=ORANGE if i < 5 else GREEN)
    d.text((x, H - 106), t,   font=geist_mono, fill=(110, 120, 135))

# Address line
d.text((32, H - 72), "14 MERIDIAN BLVD  ·  EST. 2009  ·  KINETICGYM.IO",
        font=work_reg, fill=(80, 90, 100))

# ── Diagonal rule marks ───────────────────────────────────────────────────────
for i in range(6):
    x_off = 32 + i * 15
    d.line([(W - 80 + x_off, 500), (W - 70 + x_off, 540)], fill=MUTED, width=1)

# ── Corner marker (top-right) ────────────────────────────────────────────────
d.rectangle([W - 48, 0, W, 4], fill=ORANGE)
d.rectangle([W - 4, 0, W, 48], fill=ORANGE)

# ── Fine metric labels (systematic notation) ─────────────────────────────────
d.text((W - 90, 12), "KI-24 / A0", font=geist_mono, fill=MUTED)
d.text((W - 66, 24), "REV.03",     font=geist_mono, fill=(50, 58, 68))

# ── Repeated dot-grid accent strip ───────────────────────────────────────────
for i in range(30):
    cx = 32 + i * 22
    cy = 720
    r  = 2
    d.ellipse([(cx - r, cy - r), (cx + r, cy + r)], fill=MUTED)

# ── Stat blocks ──────────────────────────────────────────────────────────────
stats = [("24", "STATIONS"), ("3", "FLOORS"), ("500+", "MEMBERS")]
sx = 32
for val, label in stats:
    d.text((sx, 752), val,   font=work_bold, fill=GREEN)
    d.text((sx, 828), label, font=work_reg,  fill=MUTED)
    sx += 200

# ── Second divider ────────────────────────────────────────────────────────────
d.rectangle([32, 880, 520, 882], fill=MUTED)

# ── CTA line ─────────────────────────────────────────────────────────────────
d.text((32, 892), "FREE FIRST SESSION  →  USE CODE: IRON01",
        font=bricolage, fill=ORANGE)

# ── Class schedule visual block ───────────────────────────────────────────────
classes = [
    ("05:30", "STRENGTH FUNDAMENTALS"),
    ("07:00", "HIIT & CONDITIONING"),
    ("12:15", "POWERLIFTING"),
    ("18:30", "ATHLETIC CIRCUIT"),
    ("20:00", "LATE IRON SESSION"),
]
cy2 = 924
for time_str, cls_name in classes:
    # row bg on alternating
    if classes.index((time_str, cls_name)) % 2 == 0:
        d.rectangle([32, cy2 - 2, W - 32, cy2 + 18], fill=(22, 26, 31))
    d.text((32,  cy2), time_str,  font=geist_mono,  fill=GREEN)
    d.text((110, cy2), cls_name,  font=bricolage_r, fill=(170, 180, 195))
    # right dot indicator
    d.ellipse([(W - 48, cy2 + 4), (W - 40, cy2 + 12)], fill=ORANGE)
    cy2 += 22

# ── Second pass refinements ──────────────────────────────────────────────────
# Thicken left bar top cap
d.rectangle([0, 0, 12, 60], fill=WHITE)
# Subtle vignette-like corner darks
for alpha_step in range(6):
    sz = 60 + alpha_step * 20
    shade = (10 + alpha_step * 2,) * 3
    d.rectangle([W - sz, 0, W, sz], fill=None, outline=shade)

# Extra horizontal rule above class list
d.rectangle([32, 918, W - 32, 920], fill=MUTED)

# Final save
out = r"C:\Users\admin\projects\my-project\gym-poster.png"
img.save(out, "PNG", dpi=(300, 300))
print(f"Saved: {out}")
