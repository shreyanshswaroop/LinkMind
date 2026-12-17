"""Render the current LinkMind architecture as a PNG for the README."""

from math import atan2, cos, sin, pi
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "linkmind-architecture.png"
FONT_PAIRS = [
    ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
]
FONT, BOLD = next(((regular, heavy) for regular, heavy in FONT_PAIRS if Path(regular).exists() and Path(heavy).exists()), (None, None))

SCALE = 2
WIDTH, HEIGHT = 1800, 1120
BG = "#111315"
CARD = "#1c2024"
INNER = "#252a30"
WHITE = "#f4f6f8"
MUTED = "#acb5c0"
BLUE = "#6d9cff"
BORDER = "#3e4855"

im = Image.new("RGB", (WIDTH * SCALE, HEIGHT * SCALE), BG)
draw = ImageDraw.Draw(im)


def xy(box):
    return tuple(int(value * SCALE) for value in box)


def font(size, bold=False):
    path = BOLD if bold else FONT
    return ImageFont.truetype(path, size * SCALE) if path else ImageFont.load_default(size=size * SCALE)


def text(x, y, value, size=24, color=WHITE, bold=False, anchor=None):
    draw.text((x * SCALE, y * SCALE), value, font=font(size, bold), fill=color, anchor=anchor)


def rounded(box, fill=CARD, outline=BORDER, radius=22, width=2):
    draw.rounded_rectangle(xy(box), radius=radius * SCALE, fill=fill, outline=outline, width=width * SCALE)


def line(points, color=BORDER, width=3):
    draw.line([(x * SCALE, y * SCALE) for x, y in points], fill=color, width=width * SCALE, joint="curve")


def arrow(points, color=BLUE, width=3, head=12):
    line(points, color, width)
    (x1, y1), (x2, y2) = points[-2:]
    angle = atan2(y2 - y1, x2 - x1)
    wing = pi / 6
    draw.polygon(
        [
            (x2 * SCALE, y2 * SCALE),
            ((x2 - head * cos(angle - wing)) * SCALE, (y2 - head * sin(angle - wing)) * SCALE),
            ((x2 - head * cos(angle + wing)) * SCALE, (y2 - head * sin(angle + wing)) * SCALE),
        ],
        fill=color,
    )


def card_header(x, y, number, title):
    text(x, y, number, 20, BLUE, True)
    text(x + 40, y - 2, title, 23, WHITE, True)


# Header
text(70, 60, "LINKMIND", 52, WHITE, True)
text(70, 124, "AI research assistant  /  System architecture", 25, MUTED)
line([(70, 177), (1730, 177)], BORDER, 2)

# Main stages
rounded((70, 235, 350, 690))
rounded((420, 235, 750, 690))
rounded((820, 235, 1120, 690))
rounded((1190, 235, 1730, 690))

card_header(100, 270, "01", "INPUT & SESSION")
rounded((100, 330, 320, 420), INNER, "#4b5664", 15, 1)
text(125, 348, "User question", 28, WHITE, True)
text(125, 385, "Streamlit chat UI", 20, MUTED)
text(100, 468, "Prompt + current time", 24)
text(100, 511, "Selected chat ID", 24)
text(100, 554, "Visible chat history", 24)
line([(100, 614), (320, 614)], BORDER, 2)
text(100, 635, "src/main.py", 19, BLUE)

card_header(450, 270, "02", "AGENT & MODEL")
rounded((450, 330, 720, 420), INNER, "#4b5664", 15, 1)
text(475, 348, "Gemini model", 28, WHITE, True)
text(475, 385, "via LangChain agent", 20, MUTED)
text(450, 468, "Understand the question", 24)
text(450, 511, "Choose a tool or answer", 24)
text(450, 554, "Keep thread context", 24)
line([(450, 614), (720, 614)], BORDER, 2)
text(450, 635, "src/agents/agent.py", 19, BLUE)

card_header(850, 270, "03", "TOOL DECISION")
for y, label, note in [
    (330, "Search", "web + news"),
    (412, "OpenLink", "read a URL"),
    (494, "DBSearch", "saved chunks"),
    (576, "Direct answer", "no tool needed"),
]:
    rounded((850, y, 1090, y + 68), INNER, "#4b5664", 13, 1)
    text(870, y + 12, label, 23, WHITE, True)
    text(870, y + 41, note, 17, MUTED)

card_header(1220, 270, "04", "INFORMATION")
for y, title, detail in [
    (330, "DuckDuckGo", "web and news results"),
    (430, "Webpage text", "Trafilatura extraction"),
    (530, "FAISS index", "MiniLM embeddings + chunks"),
]:
    rounded((1220, y, 1695, y + 78), INNER, "#4b5664", 14, 1)
    text(1245, y + 14, title, 26, WHITE, True)
    text(1245, y + 46, detail, 19, MUTED)
arrow([(1458, 410), (1458, 430)], MUTED, 2, 9)
arrow([(1458, 510), (1458, 530)], MUTED, 2, 9)
text(1220, 642, "Search results and opened pages", 19, BLUE)

# Direction of information flow
arrow([(350, 462), (420, 462)])
arrow([(750, 462), (820, 462)])
arrow([(1120, 365), (1190, 365)])
arrow([(1120, 447), (1190, 469)])
arrow([(1120, 529), (1190, 569)])
text(360, 428, "question", 17, MUTED)
text(760, 428, "tool call", 17, MUTED)

# Answer stage and return path
rounded((535, 800, 1265, 980), CARD, BLUE, 22, 3)
card_header(570, 830, "05", "ANSWER GENERATION")
text(570, 884, "Gemini combines conversation and any tool results.", 26)
text(570, 924, "Streamlit displays the answer and available sources.", 22, MUTED)
arrow([(970, 690), (970, 800)])
arrow([(585, 690), (585, 780), (605, 780), (605, 800)], MUTED, 2, 10)
text(990, 731, "tool observations", 18, MUTED)
text(430, 737, "direct answer", 18, MUTED)
arrow([(535, 918), (210, 918), (210, 690)], MUTED, 2, 10)
text(245, 890, "response to user", 18, MUTED)

# Footer
line([(70, 1030), (1730, 1030)], BORDER, 2)
text(70, 1053, "Tools are optional  •  Opened pages can be indexed  •  Chat and FAISS data are in memory", 22, MUTED)

im.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS).save(OUTPUT, optimize=True)
print(OUTPUT)
