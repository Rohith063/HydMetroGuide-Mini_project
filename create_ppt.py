"""
Generate a premium, business-class PowerPoint presentation
for the Hyderabad Metro Rail research paper.
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
import copy

# ── Design System ──────────────────────────────────────────────
# Premium dark-theme color palette
BG_DARK       = RGBColor(0x0B, 0x0E, 0x17)   # Very dark navy
BG_CARD       = RGBColor(0x12, 0x17, 0x24)   # Card background
ACCENT_BLUE   = RGBColor(0x3B, 0x82, 0xF6)   # Bright blue
ACCENT_CYAN   = RGBColor(0x06, 0xB6, 0xD4)   # Cyan
ACCENT_PURPLE = RGBColor(0x8B, 0x5C, 0xF6)   # Purple
ACCENT_GREEN  = RGBColor(0x10, 0xB9, 0x81)   # Emerald
ACCENT_AMBER  = RGBColor(0xF5, 0x9E, 0x0B)   # Amber
ACCENT_ROSE   = RGBColor(0xF4, 0x3F, 0x5E)   # Rose
WHITE         = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY    = RGBColor(0xCB, 0xD5, 0xE1)   # Muted white
MID_GRAY      = RGBColor(0x94, 0xA3, 0xB8)   # Subtle text
DIM_GRAY      = RGBColor(0x64, 0x74, 0x8B)   # Very muted
LINE_COLOR    = RGBColor(0x1E, 0x29, 0x3B)   # Subtle borders

# Metro line colors
RED_LINE      = RGBColor(0xEF, 0x44, 0x44)
BLUE_LINE     = RGBColor(0x3B, 0x82, 0xF6)
GREEN_LINE    = RGBColor(0x22, 0xC5, 0x5E)

SLIDE_WIDTH  = Inches(13.333)
SLIDE_HEIGHT = Inches(7.5)


def set_slide_bg(slide, color):
    """Set solid background color for a slide."""
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_gradient_rect(slide, left, top, width, height, color1, color2, angle=0):
    """Add a rectangle with gradient fill."""
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.line.fill.background()
    
    fill = shape.fill
    fill.gradient()
    fill.gradient_stops[0].color.rgb = color1
    fill.gradient_stops[0].position = 0.0
    fill.gradient_stops[1].color.rgb = color2
    fill.gradient_stops[1].position = 1.0
    
    # Set angle via underlying XML
    spPr = shape._element.spPr
    gradFill = spPr.find(qn('a:gradFill'))
    if gradFill is not None:
        gradFill.set('rotWithShape', '0')
        lin = gradFill.find(qn('a:lin'))
        if lin is None:
            from lxml import etree
            lin = etree.SubElement(gradFill, qn('a:lin'))
        lin.set('ang', str(angle * 60000))
        lin.set('scaled', '1')
    
    return shape


def add_text_box(slide, left, top, width, height, text, font_size=18,
                 color=WHITE, bold=False, align=PP_ALIGN.LEFT, font_name='Segoe UI'):
    """Add a styled text box."""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = align
    return txBox


def add_bullet_list(slide, left, top, width, height, items, font_size=14,
                    color=LIGHT_GRAY, bullet_color=ACCENT_CYAN, font_name='Segoe UI'):
    """Add a bulleted list with custom bullet colors."""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        
        # Add bullet symbol
        run1 = p.add_run()
        run1.text = "▸  "
        run1.font.size = Pt(font_size)
        run1.font.color.rgb = bullet_color
        run1.font.name = font_name
        run1.font.bold = True
        
        run2 = p.add_run()
        run2.text = item
        run2.font.size = Pt(font_size)
        run2.font.color.rgb = color
        run2.font.name = font_name
        
        p.space_after = Pt(8)
    
    return txBox


def add_card(slide, left, top, width, height, fill_color=BG_CARD, border_color=LINE_COLOR, corner_radius=Inches(0.15)):
    """Add a rounded card/container shape."""
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.color.rgb = border_color
    shape.line.width = Pt(1)
    return shape


def add_accent_line(slide, left, top, width, color=ACCENT_BLUE, height=Pt(3)):
    """Add a thin accent line."""
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape


def add_icon_badge(slide, left, top, size, text, bg_color=ACCENT_BLUE, text_color=WHITE):
    """Add a circular icon badge with text/emoji."""
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, left, top, size, size)
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg_color
    shape.line.fill.background()
    
    tf = shape.text_frame
    tf.word_wrap = False
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(int(size / Inches(1) * 18))
    p.font.color.rgb = text_color
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    shape.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    return shape


def add_stat_card(slide, left, top, width, height, value, label,
                  accent=ACCENT_BLUE, value_size=36, label_size=12):
    """Add a statistics card with big number and label."""
    card = add_card(slide, left, top, width, height)
    
    # Accent bar at top
    add_accent_line(slide, left + Inches(0.15), top + Inches(0.1), width - Inches(0.3), accent, Pt(3))
    
    # Value
    add_text_box(slide, left + Inches(0.2), top + Inches(0.25), width - Inches(0.4), Inches(0.6),
                 value, font_size=value_size, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    
    # Label
    add_text_box(slide, left + Inches(0.2), top + Inches(0.85), width - Inches(0.4), Inches(0.4),
                 label, font_size=label_size, color=MID_GRAY, bold=False, align=PP_ALIGN.CENTER)


def add_slide_number(slide, num, total):
    """Add slide number at bottom right."""
    add_text_box(slide, Inches(11.5), Inches(7.0), Inches(1.5), Inches(0.4),
                 f"{num} / {total}", font_size=10, color=DIM_GRAY, align=PP_ALIGN.RIGHT)


def add_section_header(slide, left, top, section_num, title, accent=ACCENT_BLUE):
    """Add a consistent section header with number badge."""
    # Number badge
    badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, Inches(0.55), Inches(0.55))
    badge.fill.solid()
    badge.fill.fore_color.rgb = accent
    badge.line.fill.background()
    tf = badge.text_frame
    tf.word_wrap = False
    p = tf.paragraphs[0]
    p.text = section_num
    p.font.size = Pt(20)
    p.font.color.rgb = WHITE
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER
    
    # Title
    add_text_box(slide, left + Inches(0.75), top, Inches(10), Inches(0.55),
                 title, font_size=28, color=WHITE, bold=True)
    
    # Accent underline
    add_accent_line(slide, left + Inches(0.75), top + Inches(0.6), Inches(2), accent)


# ══════════════════════════════════════════════════════════════
# CREATE PRESENTATION
# ══════════════════════════════════════════════════════════════

prs = Presentation()
prs.slide_width = SLIDE_WIDTH
prs.slide_height = SLIDE_HEIGHT

TOTAL_SLIDES = 15
blank_layout = prs.slide_layouts[6]  # Blank layout

# ── SLIDE 1: TITLE SLIDE ──────────────────────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, BG_DARK)

# Top gradient bar
add_gradient_rect(slide, Inches(0), Inches(0), SLIDE_WIDTH, Inches(0.08), ACCENT_BLUE, ACCENT_PURPLE)

# Left decorative element - vertical gradient strip
add_gradient_rect(slide, Inches(0), Inches(0), Inches(0.06), SLIDE_HEIGHT, ACCENT_BLUE, ACCENT_CYAN, 180)

# Decorative circles (abstract)
for i, (x, y, size, color) in enumerate([
    (10.5, 1.0, 2.0, ACCENT_BLUE),
    (11.2, 2.8, 1.5, ACCENT_PURPLE),
    (10.0, 3.5, 1.0, ACCENT_CYAN),
]):
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(size), Inches(size))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.fill.fore_color.brightness = 0.7  # Very transparent look
    shape.line.fill.background()

# Conference badge
badge_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.0), Inches(3.2), Inches(0.45))
badge_shape.fill.solid()
badge_shape.fill.fore_color.rgb = RGBColor(0x1E, 0x29, 0x3B)
badge_shape.line.color.rgb = ACCENT_BLUE
badge_shape.line.width = Pt(1)
txb = add_text_box(slide, Inches(0.9), Inches(1.05), Inches(3.0), Inches(0.35),
                   "📄  RESEARCH PAPER PRESENTATION", font_size=11, color=ACCENT_CYAN, bold=True)

# Main Title
add_text_box(slide, Inches(0.8), Inches(1.8), Inches(9.0), Inches(1.2),
             "A Hybrid Graph-Theoretic and Machine Learning Framework",
             font_size=36, color=WHITE, bold=True, font_name='Segoe UI Semibold')

add_text_box(slide, Inches(0.8), Inches(2.8), Inches(9.0), Inches(0.8),
             "for Urban Metro Route Optimization and Fare Prediction",
             font_size=30, color=ACCENT_CYAN, bold=True, font_name='Segoe UI Light')

# Subtitle
add_text_box(slide, Inches(0.8), Inches(3.7), Inches(9.0), Inches(0.5),
             "A Case Study of Hyderabad Metro Rail",
             font_size=20, color=MID_GRAY, bold=False, font_name='Segoe UI')

# Divider line
add_accent_line(slide, Inches(0.8), Inches(4.4), Inches(4), ACCENT_BLUE)

# Authors
add_text_box(slide, Inches(0.8), Inches(4.7), Inches(6), Inches(0.4),
             "Renuguntla Rohith¹  •  Dharani Kommoji²  •  Koturi Gnanendra³",
             font_size=13, color=LIGHT_GRAY, bold=False)

add_text_box(slide, Inches(0.8), Inches(5.1), Inches(6), Inches(0.4),
             "H Hima Giri⁴  •  S Srinivas⁵  •  Bandaru Ramana⁶",
             font_size=13, color=LIGHT_GRAY, bold=False)

# Institution
add_text_box(slide, Inches(0.8), Inches(5.6), Inches(8), Inches(0.4),
             "Department of CSE (Data Science), Holy Mary Institute of Technology and Science, Hyderabad",
             font_size=12, color=DIM_GRAY, bold=False)

# Bottom bar
add_gradient_rect(slide, Inches(0), Inches(7.42), SLIDE_WIDTH, Inches(0.08), ACCENT_PURPLE, ACCENT_BLUE)

add_slide_number(slide, 1, TOTAL_SLIDES)


# ── SLIDE 2: AGENDA / TABLE OF CONTENTS ──────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, BG_DARK)
add_gradient_rect(slide, Inches(0), Inches(0), SLIDE_WIDTH, Inches(0.06), ACCENT_BLUE, ACCENT_PURPLE)

add_section_header(slide, Inches(0.8), Inches(0.5), "≡", "PRESENTATION OVERVIEW", ACCENT_PURPLE)

agenda_items = [
    ("01", "Introduction & Problem Statement", "Urban transportation challenges in Hyderabad", ACCENT_BLUE),
    ("02", "Literature Review", "Prior work in graph algorithms & ML for transit", ACCENT_CYAN),
    ("03", "Dataset Description", "Hyderabad Metro Rail network data model", ACCENT_GREEN),
    ("04", "Methodology", "Dijkstra's algorithm + Decision Tree Regression", ACCENT_PURPLE),
    ("05", "System Architecture", "Dual-weight graph, Flask deployment, UI design", ACCENT_AMBER),
    ("06", "Implementation", "Python, Flask, Scikit-learn integration", ACCENT_ROSE),
    ("07", "Results & Discussion", "Performance metrics and model comparison", ACCENT_BLUE),
    ("08", "Conclusions & Future Work", "Key findings and research directions", ACCENT_CYAN),
]

for i, (num, title, desc, color) in enumerate(agenda_items):
    row = i // 2
    col = i % 2
    x = Inches(0.8) + col * Inches(6.2)
    y = Inches(1.5) + row * Inches(1.4)
    
    card = add_card(slide, x, y, Inches(5.8), Inches(1.2))
    
    # Number badge
    nbadge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x + Inches(0.15), y + Inches(0.25), Inches(0.6), Inches(0.6))
    nbadge.fill.solid()
    nbadge.fill.fore_color.rgb = color
    nbadge.line.fill.background()
    tf = nbadge.text_frame
    p = tf.paragraphs[0]
    p.text = num
    p.font.size = Pt(20)
    p.font.color.rgb = WHITE
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER
    
    add_text_box(slide, x + Inches(0.95), y + Inches(0.2), Inches(4.5), Inches(0.4),
                 title, font_size=16, color=WHITE, bold=True)
    add_text_box(slide, x + Inches(0.95), y + Inches(0.6), Inches(4.5), Inches(0.4),
                 desc, font_size=11, color=MID_GRAY)

add_slide_number(slide, 2, TOTAL_SLIDES)


# ── SLIDE 3: INTRODUCTION & PROBLEM ─────────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, BG_DARK)
add_gradient_rect(slide, Inches(0), Inches(0), SLIDE_WIDTH, Inches(0.06), ACCENT_BLUE, ACCENT_PURPLE)

add_section_header(slide, Inches(0.8), Inches(0.5), "01", "INTRODUCTION & PROBLEM STATEMENT", ACCENT_BLUE)

# Left column - Problem context
add_card(slide, Inches(0.8), Inches(1.4), Inches(5.8), Inches(5.6))
add_text_box(slide, Inches(1.1), Inches(1.6), Inches(5.3), Inches(0.4),
             "🏙️  Urban Transportation Challenge", font_size=16, color=ACCENT_CYAN, bold=True)

problem_points = [
    "Hyderabad: One of India's fastest-growing metro cities with 29–30% migrant population",
    "Daily commuter inflow: 7–8.5 lakh people (workers, students, job seekers)",
    "TSRTC buses: ~25 lakh passengers/day; Metro: ~5 lakh passengers/day",
    "New migrants face challenges: optimal routes, interchange stations, fare estimation",
    "Static route maps require manual interpretation — no dynamic optimization",
    "Technology gap between rural migrants and urban digital systems",
]
add_bullet_list(slide, Inches(1.1), Inches(2.1), Inches(5.2), Inches(4.5),
                problem_points, font_size=13, bullet_color=ACCENT_BLUE)

# Right column - Solution overview
add_card(slide, Inches(7.0), Inches(1.4), Inches(5.5), Inches(5.6))
add_text_box(slide, Inches(7.3), Inches(1.6), Inches(5.0), Inches(0.4),
             "💡  Proposed Solution", font_size=16, color=ACCENT_GREEN, bold=True)

solution_points = [
    "Hybrid framework: Graph-theoretic routing + ML-based fare estimation",
    "Dijkstra's algorithm for time-optimal path computation",
    "Decision Tree Regressor for piecewise fare prediction",
    "Flask-based web app for real-time user interaction",
    "Complete coverage: 64 stations across 3 metro corridors",
]
add_bullet_list(slide, Inches(7.3), Inches(2.1), Inches(4.9), Inches(3.0),
                solution_points, font_size=13, bullet_color=ACCENT_GREEN)

# Key stats at bottom right
add_stat_card(slide, Inches(7.3), Inches(5.3), Inches(2.4), Inches(1.4), "64", "Metro Stations", ACCENT_BLUE)
add_stat_card(slide, Inches(10.0), Inches(5.3), Inches(2.2), Inches(1.4), "3", "Corridors", ACCENT_PURPLE)

add_slide_number(slide, 3, TOTAL_SLIDES)


# ── SLIDE 4: HYDERABAD METRO OVERVIEW ─────────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, BG_DARK)
add_gradient_rect(slide, Inches(0), Inches(0), SLIDE_WIDTH, Inches(0.06), ACCENT_BLUE, ACCENT_PURPLE)

add_section_header(slide, Inches(0.8), Inches(0.5), "01", "HYDERABAD METRO RAIL NETWORK", ACCENT_BLUE)

# Three corridor cards
corridors = [
    ("RED LINE", "Miyapur → LB Nagar", "27 Stations", RED_LINE, "🔴"),
    ("BLUE LINE", "Nagole → Raidurg", "23 Stations", BLUE_LINE, "🔵"),
    ("GREEN LINE", "JBS → MG Bus Station", "9 Stations", GREEN_LINE, "🟢"),
]

for i, (name, route, stations, color, icon) in enumerate(corridors):
    x = Inches(0.8) + i * Inches(4.1)
    y = Inches(1.5)
    
    card = add_card(slide, x, y, Inches(3.8), Inches(2.2))
    add_accent_line(slide, x + Inches(0.15), y + Inches(0.1), Inches(3.5), color)
    
    add_text_box(slide, x + Inches(0.2), y + Inches(0.3), Inches(3.4), Inches(0.4),
                 f"{icon}  {name}", font_size=20, color=color, bold=True)
    add_text_box(slide, x + Inches(0.2), y + Inches(0.8), Inches(3.4), Inches(0.4),
                 route, font_size=14, color=WHITE)
    add_text_box(slide, x + Inches(0.2), y + Inches(1.3), Inches(3.4), Inches(0.4),
                 stations, font_size=28, color=LIGHT_GRAY, bold=True)

# Interchange stations section
add_card(slide, Inches(0.8), Inches(4.0), Inches(11.7), Inches(3.0))
add_text_box(slide, Inches(1.1), Inches(4.2), Inches(10), Inches(0.4),
             "🔄  KEY INTERCHANGE STATIONS", font_size=16, color=ACCENT_AMBER, bold=True)

interchange_data = [
    ("Ameerpet", "Red ↔ Blue Line Transfer", "Busiest interchange hub"),
    ("Parade Ground", "Red ↔ Green Line Transfer", "Northern corridor junction"),
    ("MG Bus Station", "Blue ↔ Green Line Transfer", "Central city hub"),
]

for i, (station, transfer, desc) in enumerate(interchange_data):
    x = Inches(1.1) + i * Inches(3.8)
    y = Inches(4.8)
    
    add_text_box(slide, x, y, Inches(3.5), Inches(0.4),
                 f"📍 {station}", font_size=15, color=WHITE, bold=True)
    add_text_box(slide, x, y + Inches(0.35), Inches(3.5), Inches(0.35),
                 transfer, font_size=12, color=ACCENT_CYAN)
    add_text_box(slide, x, y + Inches(0.7), Inches(3.5), Inches(0.35),
                 desc, font_size=11, color=MID_GRAY)

add_slide_number(slide, 4, TOTAL_SLIDES)


# ── SLIDE 5: LITERATURE REVIEW ─────────────────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, BG_DARK)
add_gradient_rect(slide, Inches(0), Inches(0), SLIDE_WIDTH, Inches(0.06), ACCENT_BLUE, ACCENT_PURPLE)

add_section_header(slide, Inches(0.8), Inches(0.5), "02", "LITERATURE REVIEW", ACCENT_CYAN)

lit_sections = [
    ("Graph-Based Routing Algorithms", ACCENT_BLUE, [
        "Dijkstra (1959): Single-source shortest path, O((V+E) log V)",
        "Bellman-Ford: Supports negative weights, O(VE) — too slow for real-time",
        "Floyd-Warshall: All-pairs shortest paths, O(V³) — computationally expensive",
        "A*: Heuristic-guided, requires coordinate estimation",
    ]),
    ("ML in Transportation Systems", ACCENT_GREEN, [
        "Decision Trees: Interpretable, models non-linear relationships (Breiman et al.)",
        "Applied in demand prediction, travel time estimation, fare modeling",
        "Scikit-learn ecosystem widely used in ML-based transit research",
        "Vlahogianni et al.: Short-term traffic forecasting survey",
    ]),
    ("Hybrid & Web-Based Approaches", ACCENT_PURPLE, [
        "Tang et al.: Improved Dijkstra for urban rail with transfer time",
        "Assoul et al.: Dijkstra + Edge computing for real-time traffic",
        "Flask microframework for lightweight web deployment (Grinberg)",
        "Gap: Most work focuses on routing OR prediction — not both",
    ]),
]

for i, (title, color, points) in enumerate(lit_sections):
    x = Inches(0.8) + i * Inches(4.1)
    y = Inches(1.4)
    
    card = add_card(slide, x, y, Inches(3.8), Inches(5.5))
    add_accent_line(slide, x + Inches(0.15), y + Inches(0.1), Inches(3.5), color)
    
    add_text_box(slide, x + Inches(0.2), y + Inches(0.3), Inches(3.4), Inches(0.5),
                 title, font_size=15, color=color, bold=True)
    
    add_bullet_list(slide, x + Inches(0.2), y + Inches(0.9), Inches(3.3), Inches(4.2),
                    points, font_size=12, bullet_color=color)

add_slide_number(slide, 5, TOTAL_SLIDES)


# ── SLIDE 6: DATASET ────────────────────────────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, BG_DARK)
add_gradient_rect(slide, Inches(0), Inches(0), SLIDE_WIDTH, Inches(0.06), ACCENT_BLUE, ACCENT_PURPLE)

add_section_header(slide, Inches(0.8), Inches(0.5), "03", "DATASET DESCRIPTION", ACCENT_GREEN)

# Dataset overview card
add_card(slide, Inches(0.8), Inches(1.4), Inches(7.5), Inches(5.6))
add_text_box(slide, Inches(1.1), Inches(1.6), Inches(7.0), Inches(0.4),
             "📊  Hyderabad Metro Rail Network Data Model", font_size=16, color=ACCENT_GREEN, bold=True)

dataset_desc = [
    "Real-world HMRL data modeled as a weighted graph",
    "64 stations across 3 operational corridors (Red, Blue, Green)",
    "Bidirectional edges with inter-station travel time and distance",
    "Interchange stations: Ameerpet, Parade Ground, MG Bus Station",
    "Distance-based fare dataset for dynamic cost estimation",
    "Connected transportation graph for complete network coverage",
]
add_bullet_list(slide, Inches(1.1), Inches(2.2), Inches(7.0), Inches(3.5),
                dataset_desc, font_size=14, bullet_color=ACCENT_GREEN)

# Graph notation
add_text_box(slide, Inches(1.1), Inches(5.0), Inches(7.0), Inches(0.4),
             "Graph Model:  G = (V, E)", font_size=20, color=ACCENT_CYAN, bold=True,
             font_name='Consolas')
add_text_box(slide, Inches(1.1), Inches(5.5), Inches(7.0), Inches(0.7),
             "V = set of 64 metro stations  |  E = bidirectional inter-station connections\nWeights: travel time (minutes) and distance (km)",
             font_size=12, color=MID_GRAY, font_name='Consolas')

# Right side - stats
stats = [
    ("64", "Total Stations", ACCENT_BLUE),
    ("3", "Metro Corridors", ACCENT_PURPLE),
    ("2", "Weight Types\n(Time & Distance)", ACCENT_CYAN),
    ("3", "Interchange\nStations", ACCENT_GREEN),
]

for i, (val, label, color) in enumerate(stats):
    y = Inches(1.4) + i * Inches(1.4)
    card = add_card(slide, Inches(8.8), y, Inches(3.7), Inches(1.2))
    add_accent_line(slide, Inches(8.95), y + Inches(0.08), Inches(3.4), color, Pt(2))
    add_text_box(slide, Inches(9.0), y + Inches(0.15), Inches(1.2), Inches(0.8),
                 val, font_size=36, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text_box(slide, Inches(10.2), y + Inches(0.25), Inches(2.2), Inches(0.7),
                 label, font_size=12, color=MID_GRAY)

add_slide_number(slide, 6, TOTAL_SLIDES)


# ── SLIDE 7: METHODOLOGY - OVERVIEW ─────────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, BG_DARK)
add_gradient_rect(slide, Inches(0), Inches(0), SLIDE_WIDTH, Inches(0.06), ACCENT_BLUE, ACCENT_PURPLE)

add_section_header(slide, Inches(0.8), Inches(0.5), "04", "METHODOLOGY OVERVIEW", ACCENT_PURPLE)

# Two-stage pipeline
stages = [
    ("STAGE 1", "Route Optimization", ACCENT_BLUE, [
        "Model metro network as weighted graph G = (V, E)",
        "Apply Dijkstra's algorithm for time-optimal path",
        "Min-heap priority queue for efficient extraction",
        "Edge relaxation until destination reached",
        "Guaranteed optimality with non-negative weights",
    ]),
    ("STAGE 2", "Fare Estimation", ACCENT_GREEN, [
        "Extract total travel distance from optimal route",
        "Input distance to trained Decision Tree Regressor",
        "Model trained on official HMRL fare slab data",
        "3 points per zone: lower, midpoint, upper boundary",
        "Prevents zone-edge misassignment errors",
    ]),
]

for i, (stage, title, color, points) in enumerate(stages):
    x = Inches(0.8) + i * Inches(6.2)
    
    # Stage card
    add_card(slide, x, Inches(1.4), Inches(5.8), Inches(5.5))
    
    # Stage badge
    badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x + Inches(0.2), Inches(1.6), Inches(1.6), Inches(0.4))
    badge.fill.solid()
    badge.fill.fore_color.rgb = color
    badge.line.fill.background()
    tf = badge.text_frame
    p = tf.paragraphs[0]
    p.text = stage
    p.font.size = Pt(12)
    p.font.color.rgb = WHITE
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER
    
    add_text_box(slide, x + Inches(2.0), Inches(1.55), Inches(3.5), Inches(0.45),
                 title, font_size=20, color=color, bold=True)
    
    add_accent_line(slide, x + Inches(0.2), Inches(2.15), Inches(5.4), color)
    
    add_bullet_list(slide, x + Inches(0.2), Inches(2.4), Inches(5.4), Inches(4.2),
                    points, font_size=13, bullet_color=color)

# Arrow between stages
add_text_box(slide, Inches(6.1), Inches(3.5), Inches(0.8), Inches(0.6),
             "→", font_size=40, color=ACCENT_AMBER, bold=True, align=PP_ALIGN.CENTER)

add_slide_number(slide, 7, TOTAL_SLIDES)


# ── SLIDE 8: DIJKSTRA'S ALGORITHM DEEP DIVE ──────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, BG_DARK)
add_gradient_rect(slide, Inches(0), Inches(0), SLIDE_WIDTH, Inches(0.06), ACCENT_BLUE, ACCENT_PURPLE)

add_section_header(slide, Inches(0.8), Inches(0.5), "04", "DIJKSTRA'S ALGORITHM — ROUTE OPTIMIZATION", ACCENT_BLUE)

# Algorithm steps card
add_card(slide, Inches(0.8), Inches(1.4), Inches(7.0), Inches(5.6))
add_text_box(slide, Inches(1.1), Inches(1.6), Inches(6.5), Inches(0.4),
             "⚙️  Algorithm Steps", font_size=16, color=ACCENT_BLUE, bold=True)

algo_steps = [
    "Initialize all station distances to ∞; source distance = 0",
    "Use min-heap priority queue to store (distance, station) pairs",
    "Extract station with minimum tentative travel time",
    "For each neighbor: if new_dist < current_dist → relax edge",
    "Mark station as visited to avoid redundant processing",
    "Repeat until destination station is reached",
    "Backtrack to reconstruct the optimal path",
]
add_bullet_list(slide, Inches(1.1), Inches(2.2), Inches(6.5), Inches(4.0),
                algo_steps, font_size=13, bullet_color=ACCENT_BLUE)

# Properties card
add_card(slide, Inches(8.2), Inches(1.4), Inches(4.3), Inches(2.8))
add_text_box(slide, Inches(8.5), Inches(1.6), Inches(3.8), Inches(0.4),
             "📐  Properties", font_size=16, color=ACCENT_CYAN, bold=True)

props = [
    "Time Complexity: O((V+E) log V)",
    "Greedy strategy approach",
    "Optimal for non-negative weights",
    "Sub-millisecond execution",
]
add_bullet_list(slide, Inches(8.5), Inches(2.1), Inches(3.8), Inches(1.8),
                props, font_size=12, bullet_color=ACCENT_CYAN)

# Why Dijkstra card
add_card(slide, Inches(8.2), Inches(4.5), Inches(4.3), Inches(2.5))
add_text_box(slide, Inches(8.5), Inches(4.7), Inches(3.8), Inches(0.4),
             "✅  Why Dijkstra?", font_size=16, color=ACCENT_GREEN, bold=True)

why = [
    "Non-negative metro travel times",
    "Sparse network (64 nodes) — fast",
    "Guarantees global optimum",
    "Simple, reliable implementation",
]
add_bullet_list(slide, Inches(8.5), Inches(5.2), Inches(3.8), Inches(1.5),
                why, font_size=12, bullet_color=ACCENT_GREEN)

add_slide_number(slide, 8, TOTAL_SLIDES)


# ── SLIDE 9: DECISION TREE REGRESSION ─────────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, BG_DARK)
add_gradient_rect(slide, Inches(0), Inches(0), SLIDE_WIDTH, Inches(0.06), ACCENT_BLUE, ACCENT_PURPLE)

add_section_header(slide, Inches(0.8), Inches(0.5), "04", "FARE ESTIMATION — DECISION TREE REGRESSION", ACCENT_GREEN)

# Fare structure explanation
add_card(slide, Inches(0.8), Inches(1.4), Inches(5.8), Inches(3.0))
add_text_box(slide, Inches(1.1), Inches(1.6), Inches(5.3), Inches(0.4),
             "💰  HMRL Fare Structure", font_size=16, color=ACCENT_AMBER, bold=True)

fare_points = [
    "Distance-based fare with predefined fare zones",
    "Fare = stepwise function f(x) of travel distance x",
    "Piecewise constant: same fare within each zone band",
    "Example: ₹47 for any distance in 9.1–12 km range",
    "Zone-edge transitions cause ₹5–₹10 fare jumps",
]
add_bullet_list(slide, Inches(1.1), Inches(2.2), Inches(5.3), Inches(2.0),
                fare_points, font_size=13, bullet_color=ACCENT_AMBER)

# Model configuration card
add_card(slide, Inches(0.8), Inches(4.6), Inches(5.8), Inches(2.6))
add_text_box(slide, Inches(1.1), Inches(4.8), Inches(5.3), Inches(0.4),
             "🔧  Model Configuration", font_size=16, color=ACCENT_PURPLE, bold=True)

config_lines = [
    "Algorithm: Scikit-learn Decision Tree Regressor",
    "max_depth = 10  |  min_samples_split = 2",
    "min_samples_leaf = 1  |  random_state = 42",
    "Training: 3 points per zone (lower, mid, upper boundary)",
]
add_bullet_list(slide, Inches(1.1), Inches(5.3), Inches(5.3), Inches(1.6),
                config_lines, font_size=12, bullet_color=ACCENT_PURPLE)

# Right side - Why DT over LR
add_card(slide, Inches(7.0), Inches(1.4), Inches(5.5), Inches(5.8))
add_text_box(slide, Inches(7.3), Inches(1.6), Inches(5.0), Inches(0.4),
             "🆚  Why Decision Tree over Linear Regression?", font_size=15, color=ACCENT_ROSE, bold=True)

comparison_points = [
    "Linear Regression: fits continuous line through discrete slabs",
    "LR predicts invalid decimal fares (e.g., ₹48.2) — impractical",
    "LR MAE ≈ 3.45 — systematic error on zone boundaries",
    "Decision Tree: naturally partitions into interval-based regions",
    "DT captures piecewise constant nature perfectly",
    "DT boundary-covering training prevents zone mismatch",
    "DT achieves: MAE = 0.0, MSE = 0.0, R² = 1.0",
    "O(depth) prediction — negligible for shallow trees",
]
add_bullet_list(slide, Inches(7.3), Inches(2.2), Inches(5.0), Inches(4.5),
                comparison_points, font_size=12, bullet_color=ACCENT_ROSE)

add_slide_number(slide, 9, TOTAL_SLIDES)


# ── SLIDE 10: SYSTEM ARCHITECTURE ─────────────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, BG_DARK)
add_gradient_rect(slide, Inches(0), Inches(0), SLIDE_WIDTH, Inches(0.06), ACCENT_BLUE, ACCENT_PURPLE)

add_section_header(slide, Inches(0.8), Inches(0.5), "05", "SYSTEM ARCHITECTURE", ACCENT_AMBER)

# Architecture components as flow
components = [
    ("User Interface\n(Web Frontend)", "🖥️", ACCENT_CYAN, "HTML/CSS/JS\nDropdowns\nResult Display"),
    ("Flask Server\n(Backend API)", "⚡", ACCENT_GREEN, "Route endpoint\nJSON response\nStateless processing"),
    ("Dijkstra Engine\n(Route Optimizer)", "🔍", ACCENT_BLUE, "Min-heap queue\nEdge relaxation\nPath reconstruction"),
    ("Decision Tree\n(Fare Predictor)", "🧠", ACCENT_PURPLE, "Scikit-learn model\nDistance → Fare\nZone classification"),
    ("Metro Graph\n(Data Layer)", "📊", ACCENT_AMBER, "Time-weighted graph\nDist-weighted graph\nO(V+E) memory"),
]

for i, (title, icon, color, details) in enumerate(components):
    x = Inches(0.5) + i * Inches(2.5)
    y = Inches(1.5)
    
    card = add_card(slide, x, y, Inches(2.3), Inches(3.3))
    add_accent_line(slide, x + Inches(0.1), y + Inches(0.08), Inches(2.1), color, Pt(3))
    
    add_text_box(slide, x + Inches(0.1), y + Inches(0.2), Inches(2.1), Inches(0.4),
                 icon, font_size=28, color=color, align=PP_ALIGN.CENTER)
    
    add_text_box(slide, x + Inches(0.1), y + Inches(0.7), Inches(2.1), Inches(0.6),
                 title, font_size=12, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    
    add_accent_line(slide, x + Inches(0.3), y + Inches(1.4), Inches(1.7), LINE_COLOR, Pt(1))
    
    add_text_box(slide, x + Inches(0.15), y + Inches(1.55), Inches(2.0), Inches(1.5),
                 details, font_size=10, color=MID_GRAY, align=PP_ALIGN.CENTER)
    
    # Arrow between components
    if i < len(components) - 1:
        add_text_box(slide, x + Inches(2.2), y + Inches(1.2), Inches(0.4), Inches(0.4),
                     "→", font_size=20, color=DIM_GRAY, bold=True, align=PP_ALIGN.CENTER)

# Data flow description
add_card(slide, Inches(0.8), Inches(5.1), Inches(11.7), Inches(2.0))
add_text_box(slide, Inches(1.1), Inches(5.3), Inches(11.0), Inches(0.4),
             "🔄  DATA FLOW PIPELINE", font_size=14, color=ACCENT_AMBER, bold=True)

flow_text = "User selects Source & Destination  →  Flask receives request  →  Dijkstra computes optimal route  →  Distance extracted  →  Decision Tree predicts fare  →  Results rendered as JSON  →  Frontend displays: Route, Time, Distance, Fare, and Interchange info"
add_text_box(slide, Inches(1.1), Inches(5.8), Inches(11.0), Inches(1.0),
             flow_text, font_size=12, color=LIGHT_GRAY)

add_slide_number(slide, 10, TOTAL_SLIDES)


# ── SLIDE 11: DUAL-WEIGHT GRAPH MODEL ─────────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, BG_DARK)
add_gradient_rect(slide, Inches(0), Inches(0), SLIDE_WIDTH, Inches(0.06), ACCENT_BLUE, ACCENT_PURPLE)

add_section_header(slide, Inches(0.8), Inches(0.5), "05", "DUAL-WEIGHT GRAPH MODEL & WEB INTERFACE", ACCENT_AMBER)

# Time-weighted graph
add_card(slide, Inches(0.8), Inches(1.4), Inches(5.8), Inches(2.5))
add_accent_line(slide, Inches(0.95), Inches(1.5), Inches(5.5), ACCENT_BLUE, Pt(3))
add_text_box(slide, Inches(1.1), Inches(1.65), Inches(5.3), Inches(0.4),
             "⏱️  Time-Weighted Graph", font_size=16, color=ACCENT_BLUE, bold=True)
time_points = [
    "Edge weights = travel time in minutes",
    "Used for shortest path (Dijkstra) computation",
    "Optimizes for fastest route between stations",
]
add_bullet_list(slide, Inches(1.1), Inches(2.2), Inches(5.3), Inches(1.5),
                time_points, font_size=13, bullet_color=ACCENT_BLUE)

# Distance-weighted graph
add_card(slide, Inches(0.8), Inches(4.1), Inches(5.8), Inches(2.5))
add_accent_line(slide, Inches(0.95), Inches(4.2), Inches(5.5), ACCENT_GREEN, Pt(3))
add_text_box(slide, Inches(1.1), Inches(4.35), Inches(5.3), Inches(0.4),
             "📏  Distance-Weighted Graph", font_size=16, color=ACCENT_GREEN, bold=True)
dist_points = [
    "Edge weights = inter-station distance in km",
    "Used for fare estimation (Decision Tree input)",
    "Independent optimization without affecting route logic",
]
add_bullet_list(slide, Inches(1.1), Inches(4.9), Inches(5.3), Inches(1.5),
                dist_points, font_size=13, bullet_color=ACCENT_GREEN)

# Web interface features
add_card(slide, Inches(7.0), Inches(1.4), Inches(5.5), Inches(5.2))
add_accent_line(slide, Inches(7.15), Inches(1.5), Inches(5.2), ACCENT_CYAN, Pt(3))
add_text_box(slide, Inches(7.3), Inches(1.65), Inches(5.0), Inches(0.4),
             "🌐  Web Interface Features", font_size=16, color=ACCENT_CYAN, bold=True)

web_features = [
    "Source & Destination station dropdown selectors",
    "Real-time route computation with visual output",
    "Ordered station list with line color indicators",
    "Travel time (min), Distance (km), Fare (₹) display",
    "Interchange station highlighting",
    "Fare zone classification label",
    "Full-screen MP4 Hyderabad cityscape video background",
    "Static metro network map via navigation bar",
]
add_bullet_list(slide, Inches(7.3), Inches(2.2), Inches(5.0), Inches(4.0),
                web_features, font_size=12, bullet_color=ACCENT_CYAN)

add_slide_number(slide, 11, TOTAL_SLIDES)


# ── SLIDE 12: RESULTS — ROUTE OPTIMIZATION ─────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, BG_DARK)
add_gradient_rect(slide, Inches(0), Inches(0), SLIDE_WIDTH, Inches(0.06), ACCENT_BLUE, ACCENT_PURPLE)

add_section_header(slide, Inches(0.8), Inches(0.5), "07", "RESULTS — ROUTE OPTIMIZATION", ACCENT_BLUE)

# Sample trip 1
add_card(slide, Inches(0.8), Inches(1.4), Inches(5.8), Inches(2.8))
add_text_box(slide, Inches(1.1), Inches(1.6), Inches(5.3), Inches(0.4),
             "🚇  Trip 1:  LB Nagar  →  Hitec City", font_size=16, color=ACCENT_BLUE, bold=True)

# Stats row
trip1_stats = [("24.3 km", "Distance", ACCENT_CYAN), ("21", "Stations", ACCENT_GREEN), ("50 min", "Travel Time", ACCENT_PURPLE)]
for j, (val, label, color) in enumerate(trip1_stats):
    x = Inches(1.1) + j * Inches(1.8)
    add_text_box(slide, x, Inches(2.2), Inches(1.6), Inches(0.4), val, font_size=24, color=WHITE, bold=True)
    add_text_box(slide, x, Inches(2.6), Inches(1.6), Inches(0.3), label, font_size=11, color=color)

add_text_box(slide, Inches(1.1), Inches(3.1), Inches(5.3), Inches(0.6),
             "Cross-line journey traversing Red and Blue lines via Ameerpet interchange",
             font_size=12, color=MID_GRAY)

# Sample trip 2
add_card(slide, Inches(0.8), Inches(4.5), Inches(5.8), Inches(2.8))
add_text_box(slide, Inches(1.1), Inches(4.7), Inches(5.3), Inches(0.4),
             "🚇  Trip 2:  Miyapur  →  Raidurg", font_size=16, color=ACCENT_GREEN, bold=True)

trip2_stats = [("22.8 km", "Distance", ACCENT_CYAN), ("—", "Optimal Transfer", ACCENT_AMBER), ("48 min", "Travel Time", ACCENT_PURPLE)]
for j, (val, label, color) in enumerate(trip2_stats):
    x = Inches(1.1) + j * Inches(1.8)
    add_text_box(slide, x, Inches(5.3), Inches(1.6), Inches(0.4), val, font_size=24, color=WHITE, bold=True)
    add_text_box(slide, x, Inches(5.7), Inches(1.6), Inches(0.3), label, font_size=11, color=color)

add_text_box(slide, Inches(1.1), Inches(6.2), Inches(5.3), Inches(0.6),
             "Optimal transfer identified at Ameerpet junction (Red → Blue line)",
             font_size=12, color=MID_GRAY)

# Performance highlights
add_card(slide, Inches(7.0), Inches(1.4), Inches(5.5), Inches(5.9))
add_text_box(slide, Inches(7.3), Inches(1.6), Inches(5.0), Inches(0.4),
             "⚡  Performance Highlights", font_size=16, color=ACCENT_AMBER, bold=True)

# Big stat
add_text_box(slide, Inches(7.3), Inches(2.2), Inches(5.0), Inches(0.6),
             "< 1 ms", font_size=48, color=ACCENT_CYAN, bold=True, align=PP_ALIGN.CENTER)
add_text_box(slide, Inches(7.3), Inches(2.8), Inches(5.0), Inches(0.4),
             "Route Computation Time", font_size=14, color=MID_GRAY, align=PP_ALIGN.CENTER)

perf_points = [
    "Sub-millisecond execution on consumer hardware",
    "Intel i5, 8GB RAM — standard notebook",
    "Suitable for high-concurrency web deployment",
    "Real-time, stateless request-response processing",
    "Correct interchange handling across all line combinations",
    "Sparse graph (64 nodes) enables O((V+E) log V) efficiency",
]
add_bullet_list(slide, Inches(7.3), Inches(3.5), Inches(5.0), Inches(3.5),
                perf_points, font_size=12, bullet_color=ACCENT_AMBER)

add_slide_number(slide, 12, TOTAL_SLIDES)


# ── SLIDE 13: RESULTS — FARE PREDICTION & COMPARISON ──────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, BG_DARK)
add_gradient_rect(slide, Inches(0), Inches(0), SLIDE_WIDTH, Inches(0.06), ACCENT_BLUE, ACCENT_PURPLE)

add_section_header(slide, Inches(0.8), Inches(0.5), "07", "RESULTS — FARE PREDICTION & MODEL COMPARISON", ACCENT_GREEN)

# Comparison table
add_card(slide, Inches(0.8), Inches(1.4), Inches(11.7), Inches(3.2))
add_text_box(slide, Inches(1.1), Inches(1.55), Inches(10), Inches(0.4),
             "📊  TABLE I: COMPARISON OF FARE ESTIMATION APPROACHES", font_size=14, color=ACCENT_AMBER, bold=True)

# Table header
headers = ["Feature", "Linear Regression", "Traditional Dijkstra", "Our Hybrid (DT)"]
header_colors = [MID_GRAY, ACCENT_ROSE, ACCENT_BLUE, ACCENT_GREEN]

for j, (h, hc) in enumerate(zip(headers, header_colors)):
    x = Inches(1.1) + j * Inches(2.8)
    add_text_box(slide, x, Inches(2.1), Inches(2.6), Inches(0.35),
                 h, font_size=11, color=hc, bold=True)

# Table data
table_data = [
    ["Logic Type", "Continuous / Predictive", "Distance-based math", "ML-Based (Decision Tree)"],
    ["Fare Accuracy", "Low (MAE ~3.45)", "Discrete Math", "High (MAE 0.0)"],
    ["Scalability", "Medium", "High", "Very High (Trainable)"],
    ["Transfer Handling", "N/A", "Basic", "Excellent (Line Tracking)"],
]

for i, row in enumerate(table_data):
    y = Inches(2.55) + i * Inches(0.4)
    for j, cell in enumerate(row):
        x = Inches(1.1) + j * Inches(2.8)
        c = WHITE if j == 0 else LIGHT_GRAY
        b = True if j == 0 else False
        add_text_box(slide, x, y, Inches(2.6), Inches(0.35),
                     cell, font_size=10, color=c, bold=b)

# Bottom section - DT vs LR comparison cards
add_card(slide, Inches(0.8), Inches(4.9), Inches(5.8), Inches(2.3))
add_accent_line(slide, Inches(0.95), Inches(5.0), Inches(5.5), ACCENT_ROSE, Pt(3))
add_text_box(slide, Inches(1.1), Inches(5.15), Inches(5.3), Inches(0.4),
             "❌  Linear Regression — Why It Failed", font_size=14, color=ACCENT_ROSE, bold=True)
lr_issues = [
    "MAE ≈ 3.45 — systematic prediction errors",
    "Predicts invalid decimal fares (₹48.2)",
    "Cannot model step-function pricing structure",
]
add_bullet_list(slide, Inches(1.1), Inches(5.6), Inches(5.3), Inches(1.2),
                lr_issues, font_size=12, bullet_color=ACCENT_ROSE)

add_card(slide, Inches(7.0), Inches(4.9), Inches(5.5), Inches(2.3))
add_accent_line(slide, Inches(7.15), Inches(5.0), Inches(5.2), ACCENT_GREEN, Pt(3))
add_text_box(slide, Inches(7.3), Inches(5.15), Inches(5.0), Inches(0.4),
             "✅  Decision Tree — Perfect Fit", font_size=14, color=ACCENT_GREEN, bold=True)
dt_wins = [
    "MAE = 0.0  |  R² = 1.0 — Zero error",
    "Captures piecewise constant zones perfectly",
    "100% match with official HMRL fare chart",
]
add_bullet_list(slide, Inches(7.3), Inches(5.6), Inches(5.0), Inches(1.2),
                dt_wins, font_size=12, bullet_color=ACCENT_GREEN)

add_slide_number(slide, 13, TOTAL_SLIDES)


# ── SLIDE 14: CONCLUSIONS ──────────────────────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, BG_DARK)
add_gradient_rect(slide, Inches(0), Inches(0), SLIDE_WIDTH, Inches(0.06), ACCENT_BLUE, ACCENT_PURPLE)

add_section_header(slide, Inches(0.8), Inches(0.5), "08", "CONCLUSIONS", ACCENT_CYAN)

# Key findings
add_card(slide, Inches(0.8), Inches(1.4), Inches(7.5), Inches(3.0))
add_text_box(slide, Inches(1.1), Inches(1.6), Inches(7.0), Inches(0.4),
             "🏆  KEY FINDINGS", font_size=16, color=ACCENT_CYAN, bold=True)

findings = [
    "Dijkstra provides reliable, sub-millisecond route computation for sparse metro networks",
    "Decision Tree Regressor: perfect fare prediction (MAE = 0.0, R² = 1.0)",
    "Significantly outperforms Linear Regression (MAE ~3.45) for step-function pricing",
    "Flask-based deployment enables real-time, stateless computation on consumer hardware",
    "Dual-weight graph model independently optimizes time and distance",
]
add_bullet_list(slide, Inches(1.1), Inches(2.2), Inches(7.0), Inches(1.8),
                findings, font_size=13, bullet_color=ACCENT_CYAN)

# Contributions
add_card(slide, Inches(0.8), Inches(4.7), Inches(7.5), Inches(2.5))
add_text_box(slide, Inches(1.1), Inches(4.9), Inches(7.0), Inches(0.4),
             "🎯  MAIN CONTRIBUTIONS", font_size=16, color=ACCENT_GREEN, bold=True)

contributions = [
    "Dual-weight graph model for independent time and distance optimization",
    "Supervised ML approach eliminates explicit rule-based fare encoding",
    "Complete web-deployable system for real-world commuter assistance",
]
add_bullet_list(slide, Inches(1.1), Inches(5.5), Inches(7.0), Inches(1.5),
                contributions, font_size=13, bullet_color=ACCENT_GREEN)

# Result metric badges on right
metrics = [
    ("MAE", "0.0", "Zero Error", ACCENT_GREEN),
    ("R²", "1.0", "Perfect Score", ACCENT_BLUE),
    ("Time", "< 1ms", "Route Compute", ACCENT_CYAN),
    ("Nodes", "64", "Metro Stations", ACCENT_PURPLE),
]

for i, (label, val, desc, color) in enumerate(metrics):
    y = Inches(1.5) + i * Inches(1.5)
    card = add_card(slide, Inches(8.8), y, Inches(3.7), Inches(1.3))
    add_accent_line(slide, Inches(8.95), y + Inches(0.08), Inches(3.4), color, Pt(3))
    
    add_text_box(slide, Inches(9.0), y + Inches(0.15), Inches(1.0), Inches(0.35),
                 label, font_size=11, color=color, bold=True)
    add_text_box(slide, Inches(9.0), y + Inches(0.45), Inches(1.5), Inches(0.5),
                 val, font_size=30, color=WHITE, bold=True)
    add_text_box(slide, Inches(10.5), y + Inches(0.55), Inches(1.8), Inches(0.35),
                 desc, font_size=11, color=MID_GRAY)

add_slide_number(slide, 14, TOTAL_SLIDES)


# ── SLIDE 15: FUTURE WORK & THANK YOU ─────────────────────────
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, BG_DARK)
add_gradient_rect(slide, Inches(0), Inches(0), SLIDE_WIDTH, Inches(0.06), ACCENT_BLUE, ACCENT_PURPLE)

add_section_header(slide, Inches(0.8), Inches(0.5), "08", "FUTURE RESEARCH DIRECTIONS", ACCENT_PURPLE)

# Future work items
future_items = [
    ("Dynamic Pricing Models", "Incorporate time-of-day and demand-based fare adjustments", "💹", ACCENT_BLUE),
    ("Crowd Density Estimation", "Real-time passenger load prediction for congestion management", "👥", ACCENT_CYAN),
    ("Multi-Modal Integration", "Metro + Bus (TSRTC) + Suburban Rail (MMTS) unified routing", "🔗", ACCENT_GREEN),
    ("Network Expansion", "Extend framework to other Indian metro systems (Delhi, Mumbai, Bangalore)", "🗺️", ACCENT_AMBER),
    ("Early Bird Discounts", "Add time-based discounts and promotional fare features", "🌅", ACCENT_PURPLE),
    ("Mobile Application", "Native Android/iOS app for on-the-go commuter assistance", "📱", ACCENT_ROSE),
]

for i, (title, desc, icon, color) in enumerate(future_items):
    row = i // 3
    col = i % 3
    x = Inches(0.8) + col * Inches(4.1)
    y = Inches(1.4) + row * Inches(1.8)
    
    card = add_card(slide, x, y, Inches(3.8), Inches(1.6))
    add_accent_line(slide, x + Inches(0.1), y + Inches(0.08), Inches(3.6), color, Pt(2))
    
    add_text_box(slide, x + Inches(0.2), y + Inches(0.2), Inches(3.4), Inches(0.4),
                 f"{icon}  {title}", font_size=14, color=color, bold=True)
    add_text_box(slide, x + Inches(0.2), y + Inches(0.65), Inches(3.4), Inches(0.7),
                 desc, font_size=11, color=MID_GRAY)

# Thank you section
add_gradient_rect(slide, Inches(0.8), Inches(5.3), Inches(11.7), Inches(1.8),
                  RGBColor(0x15, 0x1B, 0x2B), RGBColor(0x1A, 0x22, 0x35))

add_text_box(slide, Inches(0.8), Inches(5.5), Inches(11.7), Inches(0.6),
             "THANK YOU", font_size=36, color=WHITE, bold=True, align=PP_ALIGN.CENTER,
             font_name='Segoe UI Semibold')

add_text_box(slide, Inches(0.8), Inches(6.1), Inches(11.7), Inches(0.4),
             "Questions & Discussion", font_size=18, color=ACCENT_CYAN, align=PP_ALIGN.CENTER)

add_text_box(slide, Inches(0.8), Inches(6.5), Inches(11.7), Inches(0.35),
             "renuguntlarohith@gmail.com  |  Dept. of CSE (Data Science), Holy Mary Inst. of Tech. and Science",
             font_size=11, color=DIM_GRAY, align=PP_ALIGN.CENTER)

# Bottom gradient bar
add_gradient_rect(slide, Inches(0), Inches(7.42), SLIDE_WIDTH, Inches(0.08), ACCENT_PURPLE, ACCENT_BLUE)

add_slide_number(slide, 15, TOTAL_SLIDES)


# ── SAVE ───────────────────────────────────────────────────────
output_path = "Hyderabad_Metro_Research_Presentation.pptx"
prs.save(output_path)
print(f"✅ Presentation saved: {output_path}")
print(f"   Total slides: {TOTAL_SLIDES}")
print(f"   Design: Premium dark-theme, business-class layout")
