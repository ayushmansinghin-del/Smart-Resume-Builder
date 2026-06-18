# PROJECT   : Smart Resume Builder (GUI Version) – Enhanced
# LANGUAGE  : Python (Tkinter GUI)
# CONCEPTS  : OOP, File Handling, Exception Handling,
#             Lists, Dictionaries, Loops, Functions, Tkinter
# ============================================================

import html as _html
import json
import os
import re
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext

# ---- Optional PDF support (reportlab preferred, fpdf2 fallback) ----
PDF_LIB = None
try:
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import (SimpleDocTemplate, Paragraph,
                                     Spacer, HRFlowable)
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib import colors as _rc
    from reportlab.lib.units import cm as _cm
    PDF_LIB = "reportlab"
except ImportError:
    try:
        from fpdf import FPDF as _FPDF
        PDF_LIB = "fpdf"
    except ImportError:
        PDF_LIB = None


# ============================================================
# THEME SYSTEM
# ============================================================
# Two complete palettes (light / dark) are defined below. The
# active palette is copied into a set of module-level globals
# (BG_MAIN, ACCENT, etc.) which every widget-factory function and
# page reads from at *creation time*. Switching themes simply
# updates these globals and rebuilds the UI, so every widget is
# re-created with the new colors -- no manual widget walking
# required.
# ============================================================

THEMES = {
    "light": {
        "BG_MAIN":      "#F3F5F8",   # app background
        "BG_SIDEBAR":   "#1E2A3A",   # left nav
        "BG_CARD":      "#FFFFFF",   # cards / panels
        "BG_HEADER":    "#2C3E50",   # page header bar
        "ACCENT":       "#3B82F6",   # primary action (blue)
        "ACCENT_HOVER": "#2563EB",
        "TEXT_LIGHT":   "#FFFFFF",
        "TEXT_DARK":    "#1F2937",
        "TEXT_MUTED":   "#6B7280",
        "BTN_SUCCESS":       "#16A34A",
        "BTN_SUCCESS_HOVER": "#15803D",
        "BTN_DANGER":        "#DC2626",
        "BTN_DANGER_HOVER":  "#B91C1C",
        "SECONDARY":         "#5B7083",  # neutral slate (export / utility actions)
        "SECONDARY_HOVER":   "#465A6E",
        "INFO":              "#0D9488",  # teal (PDF export)
        "INFO_HOVER":        "#0F766E",
        "BORDER_COLOR": "#DCE3EA",
        "INPUT_BG":     "#FFFFFF",
        "PREVIEW_BG":   "#FAFBFC",
        "SIDEBAR_TEXT":        "#B6C2D1",
        "SIDEBAR_ACTIVE_TEXT": "#FFFFFF",
        "NAV_HOVER":           "#28384C",
        "LOGO_BG":             "#16202E",
        "SCROLLBAR_BG":        "#E7ECF1",
        "SCROLLBAR_FG":        "#BCC6D1",
    },
    "dark": {
        "BG_MAIN":      "#13151A",   # deep navy-black base
        "BG_SIDEBAR":   "#0F1117",   # slightly darker sidebar
        "BG_CARD":      "#1C1F26",   # elevated surface with clear contrast
        "BG_HEADER":    "#1C1F26",
        "ACCENT":       "#4F8EF7",   # muted blue — readable, not neon
        "ACCENT_HOVER": "#6BA3F9",
        "TEXT_LIGHT":   "#F0F2F5",
        "TEXT_DARK":    "#D8DCE3",   # softer white for body text
        "TEXT_MUTED":   "#7A8494",
        "BTN_SUCCESS":       "#1E7A45",   # deep professional green
        "BTN_SUCCESS_HOVER": "#22904F",
        "BTN_DANGER":        "#C0392B",   # controlled red, not screaming
        "BTN_DANGER_HOVER":  "#D44638",
        "SECONDARY":         "#4A5260",   # muted slate
        "SECONDARY_HOVER":   "#5A6270",
        "INFO":              "#0E7490",   # deep teal, premium feel
        "INFO_HOVER":        "#0891A2",
        "BORDER_COLOR": "#252830",   # subtle border
        "INPUT_BG":     "#22252D",   # input fields slightly elevated
        "PREVIEW_BG":   "#171A20",
        "SIDEBAR_TEXT":        "#8A94A2",
        "SIDEBAR_ACTIVE_TEXT": "#F0F2F5",
        "NAV_HOVER":           "#1A1D24",
        "LOGO_BG":             "#0A0C10",
        "SCROLLBAR_BG":        "#1C1F26",
        "SCROLLBAR_FG":        "#383C45",
    },
}

# Hover-color lookup: maps a "base" button color to its hover shade.
# Rebuilt by apply_theme() whenever the theme changes.
HOVER = {}

CURRENT_THEME = "light"


def apply_theme(name):
    """Copy the chosen palette into module-level globals and rebuild
    the HOVER lookup table. Call this, then rebuild the UI so that
    newly-created widgets pick up the new colors."""
    global CURRENT_THEME
    CURRENT_THEME = name
    palette = THEMES[name]
    g = globals()
    for key, value in palette.items():
        g[key] = value

    HOVER.clear()
    HOVER[ACCENT]      = ACCENT_HOVER
    HOVER[BTN_SUCCESS] = BTN_SUCCESS_HOVER
    HOVER[BTN_DANGER]  = BTN_DANGER_HOVER
    HOVER[SECONDARY]   = SECONDARY_HOVER
    HOVER[INFO]        = INFO_HOVER


# Initialise globals with the light theme before the first use.
apply_theme("light")


FONT_TITLE   = ("Segoe UI", 18, "bold")
FONT_HEADING = ("Segoe UI", 12, "bold")
FONT_SUBHEAD = ("Segoe UI", 10, "bold")
FONT_BODY    = ("Segoe UI", 10)
FONT_SMALL   = ("Segoe UI", 9)
FONT_MONO    = ("Consolas", 9)


# ============================================================
# DATA CLASSES
# ============================================================

class Person:
    def __init__(self):
        self.name     = ""
        self.phone    = ""
        self.email    = ""
        self.address  = ""
        self.linkedin = ""
        self.github   = ""

    def to_dict(self):
        return {"name": self.name, "phone": self.phone,
                "email": self.email, "address": self.address,
                "linkedin": self.linkedin, "github": self.github}

    def from_dict(self, data):
        self.name     = data.get("name", "")
        self.phone    = data.get("phone", "")
        self.email    = data.get("email", "")
        self.address  = data.get("address", "")
        self.linkedin = data.get("linkedin", "")
        self.github   = data.get("github", "")


class Education:
    def __init__(self, degree="", college="", year="", grade=""):
        self.degree  = degree
        self.college = college
        self.year    = year
        self.grade   = grade

    def to_dict(self):
        return {"degree": self.degree, "college": self.college,
                "year": self.year, "grade": self.grade}

    def from_dict(self, data):
        self.degree  = data.get("degree", "")
        self.college = data.get("college", "")
        self.year    = data.get("year", "")
        self.grade   = data.get("grade", "")


class Project:
    def __init__(self, title="", description=""):
        self.title       = title
        self.description = description

    def to_dict(self):
        return {"title": self.title, "description": self.description}

    def from_dict(self, data):
        self.title       = data.get("title", "")
        self.description = data.get("description", "")


class WorkExperience:
    def __init__(self, title="", company="", duration="", description=""):
        self.title       = title
        self.company     = company
        self.duration    = duration
        self.description = description

    def to_dict(self):
        return {"title": self.title, "company": self.company,
                "duration": self.duration, "description": self.description}

    def from_dict(self, data):
        self.title       = data.get("title", "")
        self.company     = data.get("company", "")
        self.duration    = data.get("duration", "")
        self.description = data.get("description", "")


# ============================================================
# RESUME BUILDER  (data + logic, no UI)
# ============================================================

class ResumeBuilder:
    def __init__(self):
        self.person           = Person()
        self.education_list   = []
        self.skill_categories = {}   # {category_name: [skill, ...]}
        self.certifications   = []
        self.projects         = []
        self.work_experience  = []
        self.languages        = []
        self.achievements     = []
        self.objective        = ""

    # ----------------------------------------------------------
    # Flatten all skills across categories
    # ----------------------------------------------------------
    def get_all_skills(self):
        skills = []
        for cat_skills in self.skill_categories.values():
            skills.extend(cat_skills)
        return skills

    # ----------------------------------------------------------
    # Build resume text (preview / TXT export)
    # Section order: Summary → Work Exp → Education → Skills →
    #   Certifications → Projects → Achievements → Languages
    # Empty sections are hidden entirely.
    # ----------------------------------------------------------
    def _build_resume_text(self):
        SEP   = "─" * 70
        THICK = "═" * 70
        lines = []

        # ---- Header ----
        lines.append(THICK)
        name = self.person.name.upper() if self.person.name else "[ NAME NOT PROVIDED ]"
        lines.append(name.center(70))

        cparts = []
        if self.person.phone:    cparts.append(f"✆ {self.person.phone}")
        if self.person.email:    cparts.append(f"✉ {self.person.email}")
        if self.person.address:  cparts.append(f"⌂ {self.person.address}")
        if cparts:
            lines.append(" | ".join(cparts).center(70))

        lparts = []
        if self.person.linkedin: lparts.append(f"LinkedIn: {self.person.linkedin}")
        if self.person.github:   lparts.append(f"GitHub: {self.person.github}")
        if lparts:
            lines.append(" | ".join(lparts).center(70))

        lines.append(THICK)

        def _wrap(text, width=68, indent=""):
            words = text.split()
            cur, result = indent, []
            for word in words:
                pad = 1 if cur.strip() else 0
                if len(cur) + pad + len(word) <= width:
                    cur += (" " * pad) + word
                else:
                    result.append(cur)
                    cur = indent + word
            if cur.strip():
                result.append(cur)
            return result

        def _bullets(description):
            out = []
            for part in description.split("."):
                part = part.strip()
                if part:
                    out.append(f"      - {part}.")
            return out

        # 1. Professional Summary
        if self.objective:
            lines.append("")
            lines.append("PROFESSIONAL SUMMARY")
            lines.append(SEP)
            lines.extend(_wrap(self.objective))

        # 2. Work Experience
        if self.work_experience:
            lines.append("")
            lines.append("WORK EXPERIENCE")
            lines.append(SEP)
            for exp in self.work_experience:
                lines.append(f"  {exp.title}  |  {exp.company}  |  {exp.duration}")
                if exp.description:
                    lines.extend(_bullets(exp.description))
                lines.append("")

        # 3. Education
        if self.education_list:
            lines.append("EDUCATION")
            lines.append(SEP)
            for edu in self.education_list:
                lines.append(f"  {edu.degree}")
                lines.append(f"  {edu.college}")
                lines.append(f"  Year: {edu.year}    CGPA / Percentage: {edu.grade}")
                lines.append("")

        # 4. Skills (categorised)
        if self.skill_categories and any(self.skill_categories.values()):
            lines.append("SKILLS")
            lines.append(SEP)
            for cat, skills in self.skill_categories.items():
                if not skills:
                    continue
                lines.append(f"  {cat}:")
                pairs = [skills[i:i+2] for i in range(0, len(skills), 2)]
                for pair in pairs:
                    if len(pair) == 2:
                        left  = f"    • {pair[0]}"
                        right = f"• {pair[1]}"
                        lines.append(f"{left:<34} {right}")
                    else:
                        lines.append(f"    • {pair[0]}")
                lines.append("")

        # 5. Certifications
        if self.certifications:
            lines.append("CERTIFICATIONS")
            lines.append(SEP)
            for cert in self.certifications:
                lines.append(f"  ✓ {cert}")
            lines.append("")

        # 6. Projects
        if self.projects:
            lines.append("PROJECTS")
            lines.append(SEP)
            for proj in self.projects:
                lines.append(f"  ► {proj.title}")
                lines.extend(_bullets(proj.description))
                lines.append("")

        # 7. Achievements
        if self.achievements:
            lines.append("ACHIEVEMENTS & AWARDS")
            lines.append(SEP)
            for ach in self.achievements:
                lines.append(f"  ★ {ach}")
            lines.append("")

        # 8. Languages
        if self.languages:
            lines.append("LANGUAGES")
            lines.append(SEP)
            lines.append("  " + "  |  ".join(self.languages))
            lines.append("")

        lines.append(THICK)
        lines.append("Generated by Smart Resume Builder".center(105))
        lines.append(THICK)

        return "\n".join(lines)

    # ----------------------------------------------------------
    # Resume Completeness Analysis
    # Returns (base_score, bonus_points, suggestions_list)
    # Max base = 100, bonus = 5 when both Work Exp + Projects present
    # ─ Weights ─────────────────────────────────────────────────
    # Personal Info   15   |  Work Experience  12
    # Summary         10   |  Projects         12
    # Education       15   |  Certifications    8
    # Skills          10   |  Languages         8
    # Achievements     5   |  LinkedIn/GitHub    5   → Total = 100
    # ----------------------------------------------------------
    def get_analysis(self):
        base = 0
        sugg = []
        p    = self.person

        # 1. Personal Info (15 pts)
        if p.name and p.phone and p.email:
            base += 15
        elif p.name:
            base += 7
            sugg.append("Add your phone number and email address to complete personal info.")
        else:
            sugg.append("Fill in your name, phone, and email address.")

        # 2. Professional Summary (10 pts)
        obj_words = len(self.objective.split()) if self.objective else 0
        if obj_words >= 20:
            base += 10
        elif obj_words > 0:
            base += 5
            sugg.append("Expand your professional summary to at least 20 words for better impact.")
        else:
            sugg.append("Add a professional summary to introduce yourself effectively.")

        # 3. Education (15 pts)
        if self.education_list:
            base += 15
        else:
            sugg.append("Add at least one education entry (degree, institution, year).")

        # 4. Skills (10 pts)
        all_skills = self.get_all_skills()
        if len(all_skills) >= 5:
            base += 10
        elif all_skills:
            base += 5
            sugg.append("Add at least 5 skills across your categories to strengthen your profile.")
        else:
            sugg.append("Add skills grouped by category (e.g., Programming, Tools, Soft Skills).")

        # 5. Work Experience (12 pts — independent)
        has_work = bool(self.work_experience)
        if has_work:
            base += 12
        else:
            sugg.append("Add work experience or internships (if available) to boost your resume.")

        # 6. Projects (12 pts — independent)
        has_proj = bool(self.projects)
        if len(self.projects) >= 2:
            base += 12
        elif has_proj:
            base += 6
            sugg.append("Add at least 2 projects to better showcase your abilities.")
        else:
            sugg.append("Add personal or academic projects to demonstrate your skills.")

        # 7. Certifications (8 pts)
        if self.certifications:
            base += 8
        else:
            sugg.append("Add certifications or completed courses to increase credibility.")

        # 8. Languages (8 pts)
        if len(self.languages) >= 2:
            base += 8
        elif self.languages:
            base += 4
            sugg.append("List at least 2 languages you know to broaden your profile.")
        else:
            sugg.append("Add languages you are proficient in (e.g., English, Hindi).")

        # 9. Achievements (5 pts)
        if self.achievements:
            base += 5
        else:
            sugg.append("Add achievements or awards to make your resume stand out.")

        # 10. LinkedIn / GitHub (5 pts)
        if p.linkedin or p.github:
            base += 5
        else:
            sugg.append("Add a LinkedIn profile or GitHub link to increase visibility.")

        # Bonus: both Work Experience AND Projects present (+5)
        bonus = 5 if (has_work and has_proj) else 0

        return base, bonus, sugg

    # ----------------------------------------------------------
    # Career Suggestions — expanded rule-based, no percentages
    # ----------------------------------------------------------
    def get_career_suggestions(self):
        career_map = [
            # ── Python ──────────────────────────────────────────
            ({"python", "sql"},                         "Data Analyst"),
            ({"python", "sql", "data analysis"},        "Business Intelligence Analyst"),
            ({"python", "sql", "mongodb"},              "Database Developer"),
            ({"python", "flask"},                       "Python Backend Developer"),
            ({"python", "django"},                      "Django Web Developer"),
            ({"python", "rest api"},                    "Python API Developer"),
            ({"python", "machine learning"},            "Machine Learning Engineer"),
            ({"python", "data analysis"},               "Data Scientist"),
            ({"python", "javascript"},                  "Full Stack Developer"),
            ({"python", "react"},                       "Full Stack Developer"),
            # ── Java ────────────────────────────────────────────
            ({"java"},                                  "Java Software Developer"),
            ({"java", "android"},                       "Android App Developer"),
            ({"java", "android development"},           "Android App Developer"),
            ({"java", "spring"},                        "Java Spring Developer"),
            ({"java", "sql"},                           "Java Backend Developer"),
            ({"java", "javascript"},                    "Full Stack Java Developer"),
            ({"java", "react"},                         "Full Stack Java Developer"),
            # ── C++ ─────────────────────────────────────────────
            ({"c++"},                                   "Systems Programmer"),
            ({"c++", "sql"},                            "C++ Application Developer"),
            # ── JavaScript / Frontend ───────────────────────────
            ({"javascript", "react"},                   "React Frontend Developer"),
            ({"html", "css", "javascript"},             "Frontend Web Developer"),
            ({"html", "css"},                           "Web Designer"),
            ({"javascript"},                            "JavaScript Developer"),
            ({"react"},                                 "React Developer"),
            ({"frontend development"},                  "Frontend Developer"),
            # ── Backend / Full Stack ────────────────────────────
            ({"backend development", "sql"},            "Backend Developer"),
            ({"backend development", "rest api"},       "Backend API Developer"),
            ({"full stack development"},                "Full Stack Developer"),
            ({"html", "css", "javascript", "python"},  "Full Stack Developer"),
            ({"html", "css", "javascript", "java"},    "Full Stack Java Developer"),
            ({"rest api", "javascript"},               "API Developer"),
            ({"rest api"},                             "API Integration Developer"),
            # ── Database ────────────────────────────────────────
            ({"sql"},                                   "Database Administrator"),
            ({"sql", "mongodb"},                        "Database Developer"),
            ({"mongodb"},                               "NoSQL Database Developer"),
            # ── Data ────────────────────────────────────────────
            ({"data analysis"},                        "Data Analyst"),
            ({"data analysis", "sql"},                 "Data Analyst"),
            ({"data analysis", "python"},              "Data Scientist"),
            # ── Android ─────────────────────────────────────────
            ({"android development"},                  "Android Developer"),
            ({"android development", "java"},          "Android App Developer"),
            # ── General combos ──────────────────────────────────
            ({"sql", "javascript"},                    "Web Application Developer"),
        ]

        lower_skills = {s.lower() for s in self.get_all_skills()}
        seen, matched = set(), []
        for required, role in career_map:
            if required.issubset(lower_skills) and role not in seen:
                seen.add(role)
                matched.append(role)
        return matched

    # ----------------------------------------------------------
    # Save / Load JSON  (includes all new sections)
    # ----------------------------------------------------------
    def save_data(self, filepath="resume_data.json"):
        try:
            data = {
                "person":           self.person.to_dict(),
                "objective":        self.objective,
                "education":        [e.to_dict() for e in self.education_list],
                "skill_categories": self.skill_categories,
                "certifications":   self.certifications,
                "projects":         [p.to_dict() for p in self.projects],
                "work_experience":  [w.to_dict() for w in self.work_experience],
                "languages":        self.languages,
                "achievements":     self.achievements,
            }
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4)
            return True, filepath
        except IOError as e:
            return False, str(e)

    def load_data(self, filepath="resume_data.json"):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read().strip()
            if not content:
                return False, "Save file is empty."
            data = json.loads(content)
            self.person.from_dict(data.get("person", {}))
            self.objective     = data.get("objective", "")
            self.education_list = []
            for e in data.get("education", []):
                edu = Education(); edu.from_dict(e)
                self.education_list.append(edu)
            # Support old flat-skills format
            if "skill_categories" in data:
                self.skill_categories = data["skill_categories"]
            elif "skills" in data:
                old = data.get("skills", [])
                self.skill_categories = {"General": old} if old else {}
            else:
                self.skill_categories = {}
            self.certifications = data.get("certifications", [])
            self.projects = []
            for pr in data.get("projects", []):
                p = Project(); p.from_dict(pr)
                self.projects.append(p)
            self.work_experience = []
            for w in data.get("work_experience", []):
                exp = WorkExperience(); exp.from_dict(w)
                self.work_experience.append(exp)
            self.languages    = data.get("languages", [])
            self.achievements = data.get("achievements", [])
            return True, "Data loaded successfully."
        except FileNotFoundError:
            return False, "No saved data found."
        except json.JSONDecodeError:
            return False, "Save file is corrupted."
        except Exception as e:
            return False, str(e)

    # ----------------------------------------------------------
    # PDF Export  (dispatches to reportlab or fpdf)
    # ----------------------------------------------------------
    def build_pdf(self, filepath):
        if PDF_LIB == "reportlab":
            self._pdf_reportlab(filepath)
        elif PDF_LIB == "fpdf":
            self._pdf_fpdf(filepath)
        else:
            raise RuntimeError(
                "No PDF library installed.\n"
                "Run: pip install reportlab")

    def _pdf_reportlab(self, filepath):
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import (SimpleDocTemplate, Paragraph,
                                         Spacer, HRFlowable)
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib import colors as rc
        from reportlab.lib.units import cm

        doc = SimpleDocTemplate(filepath, pagesize=A4,
                                leftMargin=2*cm, rightMargin=2*cm,
                                topMargin=1.5*cm, bottomMargin=1.5*cm)

        def sty(name, **kw):
            return ParagraphStyle(name, **kw)

        name_sty = sty("N", fontSize=20, fontName="Helvetica-Bold",
                        alignment=1, spaceAfter=15,
                        textColor=rc.HexColor("#2C3E50"))
        con_sty  = sty("C", fontSize=9, alignment=1, spaceAfter=8,
                        textColor=rc.HexColor("#555555"))
        sec_sty  = sty("S", fontSize=11, fontName="Helvetica-Bold",
                        spaceBefore=10, spaceAfter=3,
                        textColor=rc.HexColor("#3498DB"))
        bod_sty  = sty("B", fontSize=10, spaceAfter=3, leading=14,
                        textColor=rc.HexColor("#2C3E50"))
        bul_sty  = sty("U", fontSize=10, spaceAfter=2, leading=13,
                        leftIndent=14, textColor=rc.HexColor("#333333"))

        b = self
        p = self.person
        story = []

        story.append(Paragraph(p.name.upper() or "RESUME", name_sty))

        cparts = [x for x in [p.phone, p.email, p.address] if x]
        if cparts:
            story.append(Paragraph(" | ".join(cparts), con_sty))
        lparts = []
        if p.linkedin: lparts.append(f"LinkedIn: {p.linkedin}")
        if p.github:   lparts.append(f"GitHub: {p.github}")
        if lparts:
            story.append(Paragraph(" | ".join(lparts), con_sty))

        story.append(HRFlowable(width="100%", thickness=2,
                                color=rc.HexColor("#3498DB"), spaceAfter=4))

        def sh(title):
            story.append(Paragraph(title, sec_sty))
            story.append(HRFlowable(width="100%", thickness=0.5,
                                    color=rc.HexColor("#D5DCE4"), spaceAfter=4))

        def buls(text):
            for part in text.split("."):
                part = part.strip()
                if part:
                    story.append(Paragraph(f"• {part}.", bul_sty))

        # 1. Summary
        if b.objective:
            sh("PROFESSIONAL SUMMARY")
            story.append(Paragraph(b.objective, bod_sty))
            story.append(Spacer(1, 4))

        # 2. Work Experience
        if b.work_experience:
            sh("WORK EXPERIENCE")
            for exp in b.work_experience:
                story.append(Paragraph(
                    f"<b>{exp.title}</b> — {exp.company}"
                    f"<font color='#7F8C8D'>&nbsp;|&nbsp;{exp.duration}</font>",
                    bod_sty))
                if exp.description:
                    buls(exp.description)
                story.append(Spacer(1, 4))

        # 3. Education
        if b.education_list:
            sh("EDUCATION")
            for edu in b.education_list:
                story.append(Paragraph(
                    f"<b>{edu.degree}</b> — {edu.college}", bod_sty))
                story.append(Paragraph(
                    f"Year: {edu.year}  |  CGPA / %: {edu.grade}", bul_sty))
                story.append(Spacer(1, 4))

        # 4. Skills
        if b.skill_categories and any(b.skill_categories.values()):
            sh("SKILLS")
            for cat, skills in b.skill_categories.items():
                if skills:
                    story.append(Paragraph(
                        f"<b>{cat}:</b> {', '.join(skills)}", bod_sty))
            story.append(Spacer(1, 4))

        # 5. Certifications
        if b.certifications:
            sh("CERTIFICATIONS")
            for cert in b.certifications:
                story.append(Paragraph(f"• {cert}", bul_sty))
            story.append(Spacer(1, 4))

        # 6. Projects
        if b.projects:
            sh("PROJECTS")
            for proj in b.projects:
                story.append(Paragraph(f"<b>{proj.title}</b>", bod_sty))
                buls(proj.description)
                story.append(Spacer(1, 4))

        # 7. Achievements
        if b.achievements:
            sh("ACHIEVEMENTS & AWARDS")
            for ach in b.achievements:
                story.append(Paragraph(f"★  {ach}", bul_sty))
            story.append(Spacer(1, 4))

        # 8. Languages
        if b.languages:
            sh("LANGUAGES")
            story.append(Paragraph(", ".join(b.languages), bod_sty))

        doc.build(story)

    def _pdf_fpdf(self, filepath):
        from fpdf import FPDF

        class _PDF(FPDF):
            def footer(self):
                self.set_y(-10)
                self.set_font("Helvetica", "I", 8)
                self.set_text_color(170, 170, 170)
                self.cell(0, 10, "Generated by Smart Resume Builder", align="C")

        pdf = _PDF(orientation="P", unit="mm", format="A4")
        pdf.add_page()
        pdf.set_margins(20, 20, 20)
        pdf.set_auto_page_break(auto=True, margin=15)
        b = self
        p = self.person

        pdf.set_font("Helvetica", "B", 20)
        pdf.set_text_color(44, 62, 80)
        pdf.cell(0, 10, p.name.upper() or "RESUME", align="C",
                 new_x="LMARGIN", new_y="NEXT")

        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(85, 85, 85)
        cparts = [x for x in [p.phone, p.email, p.address] if x]
        if cparts:
            pdf.cell(0, 5, " | ".join(cparts), align="C",
                     new_x="LMARGIN", new_y="NEXT")
        lparts = []
        if p.linkedin: lparts.append(f"LinkedIn: {p.linkedin}")
        if p.github:   lparts.append(f"GitHub: {p.github}")
        if lparts:
            pdf.cell(0, 5, " | ".join(lparts), align="C",
                     new_x="LMARGIN", new_y="NEXT")

        pdf.set_draw_color(52, 152, 219)
        pdf.set_line_width(0.8)
        pdf.line(20, pdf.get_y() + 2, 190, pdf.get_y() + 2)
        pdf.ln(6)

        def sh(title):
            pdf.set_font("Helvetica", "B", 11)
            pdf.set_text_color(52, 152, 219)
            pdf.cell(0, 6, title, new_x="LMARGIN", new_y="NEXT")
            pdf.set_draw_color(213, 220, 228)
            pdf.set_line_width(0.3)
            pdf.line(20, pdf.get_y(), 190, pdf.get_y())
            pdf.ln(3)
            pdf.set_text_color(44, 62, 80)

        def body(text, bold=False, indent=0):
            pdf.set_font("Helvetica", "B" if bold else "", 10)
            pdf.set_text_color(44, 62, 80)
            pdf.set_x(20 + indent)
            pdf.multi_cell(170 - indent, 5, text)

        def bullet(text, indent=5):
            pdf.set_font("Helvetica", "", 10)
            pdf.set_text_color(51, 51, 51)
            pdf.set_x(20 + indent)
            pdf.multi_cell(170 - indent, 5, f"• {text}")

        def buls(description):
            for part in description.split("."):
                part = part.strip()
                if part:
                    bullet(f"{part}.")

        if b.objective:
            sh("PROFESSIONAL SUMMARY"); body(b.objective); pdf.ln(3)
        if b.work_experience:
            sh("WORK EXPERIENCE")
            for exp in b.work_experience:
                body(f"{exp.title} — {exp.company} | {exp.duration}", bold=True)
                if exp.description: buls(exp.description)
                pdf.ln(2)
        if b.education_list:
            sh("EDUCATION")
            for edu in b.education_list:
                body(f"{edu.degree} — {edu.college}", bold=True)
                bullet(f"Year: {edu.year}  |  CGPA / %: {edu.grade}")
                pdf.ln(2)
        if b.skill_categories and any(b.skill_categories.values()):
            sh("SKILLS")
            for cat, skills in b.skill_categories.items():
                if skills:
                    body(f"{cat}: {', '.join(skills)}")
            pdf.ln(2)
        if b.certifications:
            sh("CERTIFICATIONS")
            for cert in b.certifications: bullet(cert)
            pdf.ln(2)
        if b.projects:
            sh("PROJECTS")
            for proj in b.projects:
                body(proj.title, bold=True)
                buls(proj.description)
                pdf.ln(2)
        if b.achievements:
            sh("ACHIEVEMENTS & AWARDS")
            for ach in b.achievements: bullet(f"★ {ach}")
            pdf.ln(2)
        if b.languages:
            sh("LANGUAGES")
            body(", ".join(b.languages))

        pdf.output(filepath)


# ============================================================
# HELPER WIDGETS
# ============================================================
# NOTE: each factory reads the module-level color/font constants
# at *call time*. When the theme changes (apply_theme) and the UI
# is rebuilt, every newly-created widget automatically gets the
# new palette.
# ============================================================

def make_label(parent, text, font=FONT_BODY, fg=None, bg=None, **kw):
    fg = TEXT_DARK if fg is None else fg
    bg = BG_CARD if bg is None else bg
    return tk.Label(parent, text=text, font=font, fg=fg, bg=bg, **kw)

def make_entry(parent, textvariable=None, width=30, **kw):
    return tk.Entry(parent, textvariable=textvariable, width=width,
                    font=FONT_BODY, fg=TEXT_DARK,
                    bg=INPUT_BG, insertbackground=TEXT_DARK,
                    relief="flat", bd=0,
                    highlightthickness=1, highlightbackground=BORDER_COLOR,
                    highlightcolor=ACCENT, **kw)

def make_button(parent, text, command, color=None, width=18, fg=None, **kw):
    color = ACCENT if color is None else color
    fg = TEXT_LIGHT if fg is None else fg
    btn = tk.Button(parent, text=text, command=command,
                    bg=color, fg=fg, font=FONT_SUBHEAD,
                    activebackground=HOVER.get(color, color),
                    activeforeground=fg,
                    relief="flat", bd=0, cursor="hand2",
                    padx=10, pady=6, width=width, **kw)
    hover_color = HOVER.get(color, color)
    def on_enter(e): btn.config(bg=hover_color)
    def on_leave(e): btn.config(bg=color)
    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    return btn

def card_frame(parent, **kw):
    return tk.Frame(parent, bg=BG_CARD, bd=0,
                    highlightthickness=1, highlightbackground=BORDER_COLOR, **kw)

def section_header(parent, text):
    tk.Frame(parent, bg=ACCENT, height=3).pack(fill="x")
    tk.Label(parent, text=text, font=FONT_HEADING,
             fg=TEXT_DARK, bg=BG_CARD, anchor="w", padx=12, pady=6).pack(fill="x")

def bind_enter_chain(widgets, final_action=None):
    """Bind Enter to move focus through a list of widgets, last triggers action."""
    for i, w in enumerate(widgets):
        if i < len(widgets) - 1:
            nxt = widgets[i + 1]
            w.bind("<Return>", lambda e, n=nxt: n.focus_set())
        elif final_action:
            w.bind("<Return>", lambda e: final_action())


# ============================================================
# PAGE: Personal Information
# ============================================================

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")


class PersonalInfoPage(tk.Frame):
    def __init__(self, parent, builder, status_cb):
        super().__init__(parent, bg=BG_MAIN)
        self.builder   = builder
        self.status_cb = status_cb
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=BG_HEADER, pady=12)
        hdr.pack(fill="x")
        tk.Label(hdr, text="Personal Information", font=FONT_TITLE,
                 fg=TEXT_LIGHT, bg=BG_HEADER, padx=20).pack(side="left")

        canvas = tk.Canvas(self, bg=BG_MAIN, highlightthickness=0)
        sb = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True, padx=20, pady=16)

        content = tk.Frame(canvas, bg=BG_MAIN)
        wid = canvas.create_window((0, 0), window=content, anchor="nw")
        content.bind("<Configure>",
                     lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(wid, width=e.width))

        card = card_frame(content)
        card.pack(fill="x", pady=4)
        section_header(card, "Contact Details")

        form = tk.Frame(card, bg=BG_CARD, padx=20, pady=14)
        form.pack(fill="x")

        fields = [
            ("Full Name *",    "name"),
            ("Phone Number *", "phone"),
            ("Email Address *","email"),
            ("Address",        "address"),
            ("LinkedIn URL",   "linkedin"),
            ("GitHub URL",     "github"),
        ]

        self.vars    = {}
        self._entries = []
        for row, (label, key) in enumerate(fields):
            make_label(form, label, bg=BG_CARD, anchor="w")\
                .grid(row=row, column=0, sticky="w", pady=5, padx=(0, 14))
            var = tk.StringVar(value=getattr(self.builder.person, key))
            self.vars[key] = var
            ent = make_entry(form, textvariable=var, width=46)
            ent.grid(row=row, column=1, sticky="w", pady=5)
            self._entries.append(ent)

        obj_card = card_frame(content)
        obj_card.pack(fill="x", pady=(10, 4))
        section_header(obj_card, "Professional Summary")
        obj_frm = tk.Frame(obj_card, bg=BG_CARD, padx=20, pady=14)
        obj_frm.pack(fill="x")
        self.obj_text = tk.Text(obj_frm, font=FONT_BODY, height=4, width=60,
                                bg=INPUT_BG, fg=TEXT_DARK,
                                insertbackground=TEXT_DARK,
                                relief="flat", bd=0,
                                highlightthickness=1,
                                highlightbackground=BORDER_COLOR,
                                highlightcolor=ACCENT, wrap="word")
        self.obj_text.insert("1.0", self.builder.objective)
        self.obj_text.pack(anchor="w", pady=(6, 0))

        btn_row = tk.Frame(content, bg=BG_MAIN)
        btn_row.pack(pady=16)
        make_button(btn_row, "  Save Information", self._save,
                    color=BTN_SUCCESS, width=22).pack()

        # Enter navigation through entry fields → Save
        bind_enter_chain(self._entries, self._save)

    def _save(self):
        name  = self.vars["name"].get().strip()
        phone = self.vars["phone"].get().strip()
        email = self.vars["email"].get().strip()

        if not name:
            messagebox.showerror("Missing Field", "Full Name is required.")
            return
        if phone and (len(phone) != 10 or not phone.isdigit()):
            messagebox.showerror("Invalid Phone", "Phone must be exactly 10 digits.")
            return
        if email and not EMAIL_RE.match(email):
            messagebox.showerror("Invalid Email",
                                  "Please enter a valid email address\n"
                                  "(e.g., name@example.com).")
            return

        p = self.builder.person
        p.name     = name
        p.phone    = phone
        p.email    = email
        p.address  = self.vars["address"].get().strip()
        p.linkedin = self.vars["linkedin"].get().strip()
        p.github   = self.vars["github"].get().strip()
        self.builder.objective = self.obj_text.get("1.0", "end").strip()

        self.status_cb("Personal information saved.")
        messagebox.showinfo("Saved", "Personal information saved successfully.")

    def _flush(self):
        """Silently commit current field values to the builder (no validation).
        Called before the UI is destroyed (e.g. on theme switch) so in-progress
        text is not lost."""
        p = self.builder.person
        p.name     = self.vars["name"].get().strip()
        p.phone    = self.vars["phone"].get().strip()
        p.email    = self.vars["email"].get().strip()
        p.address  = self.vars["address"].get().strip()
        p.linkedin = self.vars["linkedin"].get().strip()
        p.github   = self.vars["github"].get().strip()
        self.builder.objective = self.obj_text.get("1.0", "end").strip()

    def refresh(self):
        p = self.builder.person
        for key, var in self.vars.items():
            var.set(getattr(p, key))
        self.obj_text.delete("1.0", "end")
        self.obj_text.insert("1.0", self.builder.objective)


# ============================================================
# PAGE: Work Experience
# ============================================================

class WorkExperiencePage(tk.Frame):
    def __init__(self, parent, builder, status_cb):
        super().__init__(parent, bg=BG_MAIN)
        self.builder   = builder
        self.status_cb = status_cb
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=BG_HEADER, pady=12)
        hdr.pack(fill="x")
        tk.Label(hdr, text="Work Experience", font=FONT_TITLE,
                 fg=TEXT_LIGHT, bg=BG_HEADER, padx=20).pack(side="left")

        body = tk.Frame(self, bg=BG_MAIN)
        body.pack(fill="both", expand=True, padx=20, pady=16)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=2)

        # ---- Add Form ----
        add_card = card_frame(body)
        add_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        section_header(add_card, "Add Entry")
        frm = tk.Frame(add_card, bg=BG_CARD, padx=16, pady=14)
        frm.pack(fill="x")

        labels = ["Job Title *", "Company Name *",
                  "Duration (e.g. Jan 2023 – May 2024)", "Description"]
        self._vars = [tk.StringVar() for _ in range(3)]
        entries = []

        for i, lbl in enumerate(labels[:3]):
            make_label(frm, lbl, bg=BG_CARD, anchor="w")\
                .grid(row=i*2, column=0, sticky="w", pady=(6, 0))
            ent = make_entry(frm, textvariable=self._vars[i], width=34)
            ent.grid(row=i*2+1, column=0, sticky="w", pady=(2, 0))
            entries.append(ent)

        make_label(frm, "Description", bg=BG_CARD, anchor="w")\
            .grid(row=6, column=0, sticky="w", pady=(6, 0))
        self._desc = tk.Text(frm, font=FONT_BODY, height=5, width=34,
                             bg=INPUT_BG, fg=TEXT_DARK,
                             insertbackground=TEXT_DARK,
                             relief="flat", bd=0,
                             highlightthickness=1,
                             highlightbackground=BORDER_COLOR,
                             highlightcolor=ACCENT, wrap="word")
        self._desc.grid(row=7, column=0, sticky="w", pady=(2, 0))

        btn_row = tk.Frame(add_card, bg=BG_CARD, padx=16, pady=10)
        btn_row.pack(fill="x")
        make_button(btn_row, "Add Entry", self._add, color=ACCENT)\
            .pack(side="left")
        make_button(btn_row, "Remove Selected", self._remove,
                    color=BTN_DANGER, width=16).pack(side="left", padx=(8, 0))

        # Enter chain: Title → Company → Duration → Add
        bind_enter_chain(entries, self._add)

        # ---- List ----
        list_card = card_frame(body)
        list_card.grid(row=0, column=1, sticky="nsew")
        section_header(list_card, "Saved Entries")
        list_frm = tk.Frame(list_card, bg=BG_CARD, padx=16, pady=10)
        list_frm.pack(fill="both", expand=True)

        self._listbox = tk.Listbox(list_frm, font=FONT_BODY, height=10,
                                   bg=INPUT_BG, fg=TEXT_DARK,
                                   selectbackground=ACCENT,
                                   selectforeground=TEXT_LIGHT,
                                   activestyle="none", relief="flat",
                                   highlightthickness=1,
                                   highlightbackground=BORDER_COLOR)
        self._listbox.pack(fill="both", expand=True)
        self._listbox.bind("<<ListboxSelect>>", self._on_select)

        make_label(list_frm, "Description Preview",
                   font=FONT_SUBHEAD, bg=BG_CARD, anchor="w")\
            .pack(anchor="w", pady=(10, 2))
        self._preview = tk.Text(list_frm, font=FONT_SMALL, height=4,
                                state="disabled", bg=PREVIEW_BG, fg=TEXT_DARK,
                                relief="flat", bd=0,
                                highlightthickness=1,
                                highlightbackground=BORDER_COLOR)
        self._preview.pack(fill="x")

        self._refresh_list()

    def _refresh_list(self):
        self._listbox.delete(0, "end")
        for exp in self.builder.work_experience:
            self._listbox.insert("end",
                f"  {exp.title}  |  {exp.company}  |  {exp.duration}")

    def _on_select(self, event):
        sel = self._listbox.curselection()
        if not sel:
            return
        exp = self.builder.work_experience[sel[0]]
        self._preview.config(state="normal")
        self._preview.delete("1.0", "end")
        self._preview.insert("end", exp.description)
        self._preview.config(state="disabled")

    def _add(self):
        title    = self._vars[0].get().strip()
        company  = self._vars[1].get().strip()
        duration = self._vars[2].get().strip()
        desc     = self._desc.get("1.0", "end").strip()

        if not title or not company:
            messagebox.showerror("Missing Field",
                                 "Job Title and Company Name are required.")
            return

        exp = WorkExperience(title, company, duration, desc)
        self.builder.work_experience.append(exp)
        for v in self._vars:
            v.set("")
        self._desc.delete("1.0", "end")
        self._refresh_list()
        self.status_cb(f"Work experience '{title}' added.")

    def _remove(self):
        sel = self._listbox.curselection()
        if not sel:
            messagebox.showwarning("No Selection", "Select an entry to remove.")
            return
        removed = self.builder.work_experience.pop(sel[0])
        self._refresh_list()
        self._preview.config(state="normal")
        self._preview.delete("1.0", "end")
        self._preview.config(state="disabled")
        self.status_cb(f"Removed: {removed.title}")

    def refresh(self):
        self._refresh_list()


# ============================================================
# PAGE: Education
# ============================================================

class EducationPage(tk.Frame):
    def __init__(self, parent, builder, status_cb):
        super().__init__(parent, bg=BG_MAIN)
        self.builder   = builder
        self.status_cb = status_cb
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=BG_HEADER, pady=12)
        hdr.pack(fill="x")
        tk.Label(hdr, text="Education Details", font=FONT_TITLE,
                 fg=TEXT_LIGHT, bg=BG_HEADER, padx=20).pack(side="left")

        body = tk.Frame(self, bg=BG_MAIN)
        body.pack(fill="both", expand=True, padx=20, pady=16)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=2)

        add_card = card_frame(body)
        add_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        section_header(add_card, "Add Entry")
        frm = tk.Frame(add_card, bg=BG_CARD, padx=16, pady=14)
        frm.pack(fill="x")

        labels = ["Degree / Course *", "College / Institution *",
                  "Year (e.g. 2023-2027)", "CGPA / Percentage *"]
        self.edu_vars = [tk.StringVar() for _ in labels]
        entries = []
        for i, (lbl, var) in enumerate(zip(labels, self.edu_vars)):
            make_label(frm, lbl, bg=BG_CARD, anchor="w")\
                .grid(row=i, column=0, sticky="w", pady=5)
            ent = make_entry(frm, textvariable=var, width=32)
            ent.grid(row=i, column=1, sticky="w", pady=5, padx=(10, 0))
            entries.append(ent)

        btn_row = tk.Frame(add_card, bg=BG_CARD, padx=16, pady=10)
        btn_row.pack(fill="x")
        make_button(btn_row, "Add Entry", self._add, color=ACCENT).pack(side="left")
        make_button(btn_row, "Remove Selected", self._remove,
                    color=BTN_DANGER, width=16).pack(side="left", padx=(8, 0))

        bind_enter_chain(entries, self._add)

        list_card = card_frame(body)
        list_card.grid(row=0, column=1, sticky="nsew")
        section_header(list_card, "Saved Entries")
        list_frm = tk.Frame(list_card, bg=BG_CARD, padx=16, pady=10)
        list_frm.pack(fill="both", expand=True)

        self.edu_list = tk.Listbox(list_frm, font=FONT_BODY, height=14,
                                   bg=INPUT_BG, fg=TEXT_DARK,
                                   selectbackground=ACCENT,
                                   selectforeground=TEXT_LIGHT,
                                   activestyle="none", relief="flat",
                                   highlightthickness=1,
                                   highlightbackground=BORDER_COLOR)
        self.edu_list.pack(fill="both", expand=True)
        self._refresh_list()

    def _refresh_list(self):
        self.edu_list.delete(0, "end")
        for edu in self.builder.education_list:
            self.edu_list.insert("end",
                f"  {edu.degree}  |  {edu.college}  |  {edu.year}  |  {edu.grade}")

    def _add(self):
        vals = [v.get().strip() for v in self.edu_vars]
        degree, college, year, grade = vals
        if not degree or not college or not grade:
            messagebox.showerror("Missing Field",
                                 "Degree, College, and CGPA are required.")
            return
        self.builder.education_list.append(Education(degree, college, year, grade))
        for v in self.edu_vars:
            v.set("")
        self._refresh_list()
        self.status_cb(f"Education entry '{degree}' added.")

    def _remove(self):
        sel = self.edu_list.curselection()
        if not sel:
            messagebox.showwarning("No Selection", "Select an entry to remove.")
            return
        removed = self.builder.education_list.pop(sel[0])
        self._refresh_list()
        self.status_cb(f"Removed: {removed.degree}")

    def refresh(self):
        self._refresh_list()


# ============================================================
# PAGE: Skills & Certifications  (categorised skills)
# ============================================================

class SkillsPage(tk.Frame):
    def __init__(self, parent, builder, status_cb):
        super().__init__(parent, bg=BG_MAIN)
        self.builder   = builder
        self.status_cb = status_cb
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=BG_HEADER, pady=12)
        hdr.pack(fill="x")
        tk.Label(hdr, text="Skills & Certifications", font=FONT_TITLE,
                 fg=TEXT_LIGHT, bg=BG_HEADER, padx=20).pack(side="left")

        body = tk.Frame(self, bg=BG_MAIN)
        body.pack(fill="both", expand=True, padx=20, pady=16)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)

        # ── LEFT: Categorised Skills ──────────────────────────────
        sk_card = card_frame(body)
        sk_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        section_header(sk_card, "Skills by Category")
        sk_frm = tk.Frame(sk_card, bg=BG_CARD, padx=16, pady=10)
        sk_frm.pack(fill="both", expand=True)

        # --- Category input row ---
        cat_row = tk.Frame(sk_frm, bg=BG_CARD)
        cat_row.pack(fill="x", pady=(0, 4))
        make_label(cat_row, "Category:", bg=BG_CARD).pack(side="left")
        self._cat_var = tk.StringVar()
        cat_ent = make_entry(cat_row, textvariable=self._cat_var, width=18)
        cat_ent.pack(side="left", padx=(6, 6))
        make_button(cat_row, "Add Category", self._add_category, width=14)\
            .pack(side="left")
        cat_ent.bind("<Return>", lambda e: self._add_category())

        # --- Category listbox ---
        make_label(sk_frm, "Categories:", bg=BG_CARD, anchor="w",
                   font=FONT_SMALL, fg=TEXT_MUTED).pack(anchor="w")
        self._cat_list = tk.Listbox(sk_frm, font=FONT_BODY, height=5,
                                    bg=INPUT_BG, fg=TEXT_DARK,
                                    selectbackground=ACCENT,
                                    selectforeground=TEXT_LIGHT,
                                    activestyle="none", relief="flat",
                                    highlightthickness=1,
                                    highlightbackground=BORDER_COLOR)
        self._cat_list.pack(fill="x", pady=(2, 6))
        self._cat_list.bind("<<ListboxSelect>>", self._on_cat_select)

        # --- Skill input row ---
        sk_row = tk.Frame(sk_frm, bg=BG_CARD)
        sk_row.pack(fill="x", pady=(0, 4))
        make_label(sk_row, "Skill:", bg=BG_CARD).pack(side="left")
        self._sk_var = tk.StringVar()
        sk_ent = make_entry(sk_row, textvariable=self._sk_var, width=18)
        sk_ent.pack(side="left", padx=(6, 6))
        make_button(sk_row, "Add Skill", self._add_skill, width=10)\
            .pack(side="left")
        sk_ent.bind("<Return>", lambda e: self._add_skill())

        # --- Skills listbox (for selected category) ---
        make_label(sk_frm, "Skills in selected category:", bg=BG_CARD,
                   anchor="w", font=FONT_SMALL, fg=TEXT_MUTED).pack(anchor="w")
        self._sk_list = tk.Listbox(sk_frm, font=FONT_BODY, height=6,
                                   bg=INPUT_BG, fg=TEXT_DARK,
                                   selectbackground=ACCENT,
                                   selectforeground=TEXT_LIGHT,
                                   activestyle="none", relief="flat",
                                   highlightthickness=1,
                                   highlightbackground=BORDER_COLOR)
        self._sk_list.pack(fill="x", pady=(2, 8))

        btn_row2 = tk.Frame(sk_frm, bg=BG_CARD)
        btn_row2.pack(fill="x")
        make_button(btn_row2, "Remove Category", self._remove_category,
                    color=BTN_DANGER, width=16).pack(side="left")
        make_button(btn_row2, "Remove Skill", self._remove_skill,
                    color=SECONDARY, width=14).pack(side="left", padx=(8, 0))

        self._refresh_categories()

        # ── RIGHT: Certifications ─────────────────────────────────
        cert_card = card_frame(body)
        cert_card.grid(row=0, column=1, sticky="nsew")
        section_header(cert_card, "Certifications")
        cert_frm = tk.Frame(cert_card, bg=BG_CARD, padx=16, pady=10)
        cert_frm.pack(fill="both", expand=True)

        cert_row = tk.Frame(cert_frm, bg=BG_CARD)
        cert_row.pack(fill="x", pady=(0, 8))
        make_label(cert_row, "Certification:", bg=BG_CARD).pack(side="left")
        self._cert_var = tk.StringVar()
        cert_ent = make_entry(cert_row, textvariable=self._cert_var, width=20)
        cert_ent.pack(side="left", padx=(6, 6))
        make_button(cert_row, "Add", self._add_cert, width=6).pack(side="left")
        cert_ent.bind("<Return>", lambda e: self._add_cert())

        self._cert_list = tk.Listbox(cert_frm, font=FONT_BODY, height=12,
                                     bg=INPUT_BG, fg=TEXT_DARK,
                                     selectbackground=ACCENT,
                                     selectforeground=TEXT_LIGHT,
                                     activestyle="none", relief="flat",
                                     highlightthickness=1,
                                     highlightbackground=BORDER_COLOR)
        self._cert_list.pack(fill="both", expand=True, pady=(0, 8))
        make_button(cert_frm, "Remove Selected", self._remove_cert,
                    color=BTN_DANGER, width=18).pack(anchor="w")
        self._refresh_certs()

    # ── Category helpers ──────────────────────────────────────

    def _refresh_categories(self):
        self._cat_list.delete(0, "end")
        for cat in self.builder.skill_categories:
            self._cat_list.insert("end", f"  {cat}")
        self._sk_list.delete(0, "end")

    def _on_cat_select(self, _event=None):
        sel = self._cat_list.curselection()
        self._sk_list.delete(0, "end")
        if not sel:
            return
        cat = list(self.builder.skill_categories.keys())[sel[0]]
        for sk in self.builder.skill_categories[cat]:
            self._sk_list.insert("end", f"  {sk}")

    def _add_category(self):
        cat = self._cat_var.get().strip()
        if not cat:
            messagebox.showwarning("Empty Input", "Enter a category name.")
            return
        if cat in self.builder.skill_categories:
            messagebox.showwarning("Duplicate", f"Category '{cat}' already exists.")
            return
        self.builder.skill_categories[cat] = []
        self._cat_var.set("")
        self._refresh_categories()
        self.status_cb(f"Category '{cat}' added.")

    def _remove_category(self):
        sel = self._cat_list.curselection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a category to remove.")
            return
        cat = list(self.builder.skill_categories.keys())[sel[0]]
        if not messagebox.askyesno("Confirm",
                f"Remove category '{cat}' and all its skills?"):
            return
        del self.builder.skill_categories[cat]
        self._refresh_categories()
        self.status_cb(f"Category '{cat}' removed.")

    def _add_skill(self):
        sel = self._cat_list.curselection()
        if not sel:
            messagebox.showwarning("No Category", "Select a category first.")
            return
        cat   = list(self.builder.skill_categories.keys())[sel[0]]
        skill = self._sk_var.get().strip()
        if not skill:
            messagebox.showwarning("Empty Input", "Enter a skill name.")
            return
        if skill in self.builder.skill_categories[cat]:
            messagebox.showwarning("Duplicate", f"'{skill}' is already in '{cat}'.")
            return
        self.builder.skill_categories[cat].append(skill)
        self._sk_var.set("")
        self._on_cat_select()
        self.status_cb(f"Skill '{skill}' added to '{cat}'.")

    def _remove_skill(self):
        cat_sel = self._cat_list.curselection()
        sk_sel  = self._sk_list.curselection()
        if not cat_sel or not sk_sel:
            messagebox.showwarning("No Selection",
                                   "Select a category and a skill to remove.")
            return
        cat = list(self.builder.skill_categories.keys())[cat_sel[0]]
        removed = self.builder.skill_categories[cat].pop(sk_sel[0])
        self._on_cat_select()
        self.status_cb(f"Skill '{removed}' removed.")

    # ── Certification helpers ─────────────────────────────────

    def _refresh_certs(self):
        self._cert_list.delete(0, "end")
        for c in self.builder.certifications:
            self._cert_list.insert("end", f"  {c}")

    def _add_cert(self):
        val = self._cert_var.get().strip()
        if not val:
            messagebox.showwarning("Empty Input", "Enter a certification.")
            return
        self.builder.certifications.append(val)
        self._cert_var.set("")
        self._refresh_certs()
        self.status_cb(f"Certification '{val}' added.")

    def _remove_cert(self):
        sel = self._cert_list.curselection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a certification to remove.")
            return
        removed = self.builder.certifications.pop(sel[0])
        self._refresh_certs()
        self.status_cb(f"Certification '{removed}' removed.")

    def refresh(self):
        self._refresh_categories()
        self._refresh_certs()


# ============================================================
# PAGE: Projects
# ============================================================

class ProjectsPage(tk.Frame):
    def __init__(self, parent, builder, status_cb):
        super().__init__(parent, bg=BG_MAIN)
        self.builder   = builder
        self.status_cb = status_cb
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=BG_HEADER, pady=12)
        hdr.pack(fill="x")
        tk.Label(hdr, text="Projects", font=FONT_TITLE,
                 fg=TEXT_LIGHT, bg=BG_HEADER, padx=20).pack(side="left")

        body = tk.Frame(self, bg=BG_MAIN)
        body.pack(fill="both", expand=True, padx=20, pady=16)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=2)

        add_card = card_frame(body)
        add_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        section_header(add_card, "Add Project")
        frm = tk.Frame(add_card, bg=BG_CARD, padx=16, pady=14)
        frm.pack(fill="both", expand=True)

        make_label(frm, "Project Title *", bg=BG_CARD, anchor="w")\
            .grid(row=0, column=0, sticky="w", pady=(0, 4))
        self.title_var = tk.StringVar()
        title_ent = make_entry(frm, textvariable=self.title_var, width=34)
        title_ent.grid(row=1, column=0, sticky="w", pady=(0, 12))

        make_label(frm, "Description *", bg=BG_CARD, anchor="w")\
            .grid(row=2, column=0, sticky="w", pady=(0, 4))
        self.desc_text = tk.Text(frm, font=FONT_BODY, height=7, width=34,
                                 bg=INPUT_BG, fg=TEXT_DARK,
                                 insertbackground=TEXT_DARK,
                                 relief="flat", bd=0,
                                 highlightthickness=1,
                                 highlightbackground=BORDER_COLOR,
                                 highlightcolor=ACCENT, wrap="word")
        self.desc_text.grid(row=3, column=0, sticky="w", pady=(0, 12))

        # Enter on title → desc (can't chain Text widget with Enter, so just desc focus)
        title_ent.bind("<Return>", lambda e: self.desc_text.focus_set())

        btn_row = tk.Frame(add_card, bg=BG_CARD, padx=16, pady=10)
        btn_row.pack(fill="x")
        make_button(btn_row, "Add Project", self._add, color=ACCENT)\
            .pack(side="left")
        make_button(btn_row, "Remove Selected", self._remove,
                    color=BTN_DANGER, width=16).pack(side="left", padx=(8, 0))

        list_card = card_frame(body)
        list_card.grid(row=0, column=1, sticky="nsew")
        section_header(list_card, "Saved Projects")
        list_frm = tk.Frame(list_card, bg=BG_CARD, padx=16, pady=10)
        list_frm.pack(fill="both", expand=True)

        self.proj_list = tk.Listbox(list_frm, font=FONT_BODY, height=14,
                                    bg=INPUT_BG, fg=TEXT_DARK,
                                    selectbackground=ACCENT,
                                    selectforeground=TEXT_LIGHT,
                                    activestyle="none", relief="flat",
                                    highlightthickness=1,
                                    highlightbackground=BORDER_COLOR)
        self.proj_list.pack(fill="both", expand=True)
        self.proj_list.bind("<<ListboxSelect>>", self._on_select)

        make_label(list_frm, "Description Preview",
                   bg=BG_CARD, anchor="w", font=FONT_SUBHEAD)\
            .pack(anchor="w", pady=(10, 2))
        self.preview_text = tk.Text(list_frm, font=FONT_SMALL, height=4,
                                    state="disabled", bg=PREVIEW_BG, fg=TEXT_DARK,
                                    relief="flat", bd=0,
                                    highlightthickness=1,
                                    highlightbackground=BORDER_COLOR)
        self.preview_text.pack(fill="x")
        self._refresh_list()

    def _refresh_list(self):
        self.proj_list.delete(0, "end")
        for proj in self.builder.projects:
            self.proj_list.insert("end", f"  {proj.title}")

    def _on_select(self, event):
        sel = self.proj_list.curselection()
        if not sel:
            return
        proj = self.builder.projects[sel[0]]
        self.preview_text.config(state="normal")
        self.preview_text.delete("1.0", "end")
        self.preview_text.insert("end", proj.description)
        self.preview_text.config(state="disabled")

    def _add(self):
        title = self.title_var.get().strip()
        desc  = self.desc_text.get("1.0", "end").strip()
        if not title or not desc:
            messagebox.showerror("Missing Field",
                                 "Both Project Title and Description are required.")
            return
        self.builder.projects.append(Project(title, desc))
        self.title_var.set("")
        self.desc_text.delete("1.0", "end")
        self._refresh_list()
        self.status_cb(f"Project '{title}' added.")

    def _remove(self):
        sel = self.proj_list.curselection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a project to remove.")
            return
        removed = self.builder.projects.pop(sel[0])
        self._refresh_list()
        self.preview_text.config(state="normal")
        self.preview_text.delete("1.0", "end")
        self.preview_text.config(state="disabled")
        self.status_cb(f"Project '{removed.title}' removed.")

    def refresh(self):
        self._refresh_list()


# ============================================================
# PAGE: Extra — Languages & Achievements
# ============================================================

class ExtraPage(tk.Frame):
    def __init__(self, parent, builder, status_cb):
        super().__init__(parent, bg=BG_MAIN)
        self.builder   = builder
        self.status_cb = status_cb
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=BG_HEADER, pady=12)
        hdr.pack(fill="x")
        tk.Label(hdr, text="Languages & Achievements", font=FONT_TITLE,
                 fg=TEXT_LIGHT, bg=BG_HEADER, padx=20).pack(side="left")

        body = tk.Frame(self, bg=BG_MAIN)
        body.pack(fill="both", expand=True, padx=20, pady=16)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)

        # ── LEFT: Languages ───────────────────────────────────────
        lang_card = card_frame(body)
        lang_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        section_header(lang_card, "Languages")
        lang_frm = tk.Frame(lang_card, bg=BG_CARD, padx=16, pady=10)
        lang_frm.pack(fill="both", expand=True)

        make_label(lang_frm,
                   "List languages you speak (e.g. English, Hindi, Spanish).",
                   fg=TEXT_MUTED, bg=BG_CARD, font=FONT_SMALL).pack(anchor="w", pady=(0, 8))

        lang_row = tk.Frame(lang_frm, bg=BG_CARD)
        lang_row.pack(fill="x", pady=(0, 8))
        make_label(lang_row, "Language:", bg=BG_CARD).pack(side="left")
        self._lang_var = tk.StringVar()
        lang_ent = make_entry(lang_row, textvariable=self._lang_var, width=20)
        lang_ent.pack(side="left", padx=(6, 6))
        make_button(lang_row, "Add", self._add_lang, width=6).pack(side="left")
        lang_ent.bind("<Return>", lambda e: self._add_lang())

        self._lang_list = tk.Listbox(lang_frm, font=FONT_BODY, height=12,
                                     bg=INPUT_BG, fg=TEXT_DARK,
                                     selectbackground=ACCENT,
                                     selectforeground=TEXT_LIGHT,
                                     activestyle="none", relief="flat",
                                     highlightthickness=1,
                                     highlightbackground=BORDER_COLOR)
        self._lang_list.pack(fill="both", expand=True, pady=(0, 8))
        make_button(lang_frm, "Remove Selected", self._remove_lang,
                    color=BTN_DANGER, width=18).pack(anchor="w")
        self._refresh_langs()

        # ── RIGHT: Achievements ───────────────────────────────────
        ach_card = card_frame(body)
        ach_card.grid(row=0, column=1, sticky="nsew")
        section_header(ach_card, "Achievements & Awards")
        ach_frm = tk.Frame(ach_card, bg=BG_CARD, padx=16, pady=10)
        ach_frm.pack(fill="both", expand=True)

        make_label(ach_frm,
                   "Add awards, honors, competitions, or notable achievements.",
                   fg=TEXT_MUTED, bg=BG_CARD, font=FONT_SMALL).pack(anchor="w", pady=(0, 8))

        ach_row = tk.Frame(ach_frm, bg=BG_CARD)
        ach_row.pack(fill="x", pady=(0, 8))
        make_label(ach_row, "Achievement:", bg=BG_CARD).pack(side="left")
        self._ach_var = tk.StringVar()
        ach_ent = make_entry(ach_row, textvariable=self._ach_var, width=18)
        ach_ent.pack(side="left", padx=(6, 6))
        make_button(ach_row, "Add", self._add_ach, width=6).pack(side="left")
        ach_ent.bind("<Return>", lambda e: self._add_ach())

        self._ach_list = tk.Listbox(ach_frm, font=FONT_BODY, height=12,
                                    bg=INPUT_BG, fg=TEXT_DARK,
                                    selectbackground=ACCENT,
                                    selectforeground=TEXT_LIGHT,
                                    activestyle="none", relief="flat",
                                    highlightthickness=1,
                                    highlightbackground=BORDER_COLOR)
        self._ach_list.pack(fill="both", expand=True, pady=(0, 8))
        make_button(ach_frm, "Remove Selected", self._remove_ach,
                    color=BTN_DANGER, width=18).pack(anchor="w")
        self._refresh_achs()

    # ── Languages ─────────────────────────────────────────────

    def _refresh_langs(self):
        self._lang_list.delete(0, "end")
        for l in self.builder.languages:
            self._lang_list.insert("end", f"  {l}")

    def _add_lang(self):
        val = self._lang_var.get().strip()
        if not val:
            messagebox.showwarning("Empty Input", "Enter a language.")
            return
        if val in self.builder.languages:
            messagebox.showwarning("Duplicate", f"'{val}' is already listed.")
            return
        self.builder.languages.append(val)
        self._lang_var.set("")
        self._refresh_langs()
        self.status_cb(f"Language '{val}' added.")

    def _remove_lang(self):
        sel = self._lang_list.curselection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a language to remove.")
            return
        removed = self.builder.languages.pop(sel[0])
        self._refresh_langs()
        self.status_cb(f"Language '{removed}' removed.")

    # ── Achievements ──────────────────────────────────────────

    def _refresh_achs(self):
        self._ach_list.delete(0, "end")
        for a in self.builder.achievements:
            self._ach_list.insert("end", f"  {a}")

    def _add_ach(self):
        val = self._ach_var.get().strip()
        if not val:
            messagebox.showwarning("Empty Input", "Enter an achievement.")
            return
        self.builder.achievements.append(val)
        self._ach_var.set("")
        self._refresh_achs()
        self.status_cb(f"Achievement added.")

    def _remove_ach(self):
        sel = self._ach_list.curselection()
        if not sel:
            messagebox.showwarning("No Selection", "Select an achievement to remove.")
            return
        removed = self.builder.achievements.pop(sel[0])
        self._refresh_achs()
        self.status_cb(f"Achievement removed.")

    def refresh(self):
        self._refresh_langs()
        self._refresh_achs()


# ============================================================
# PAGE: Preview & Export
# ============================================================

class PreviewPage(tk.Frame):
    def __init__(self, parent, builder, status_cb):
        super().__init__(parent, bg=BG_MAIN)
        self.builder   = builder
        self.status_cb = status_cb
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=BG_HEADER, pady=12)
        hdr.pack(fill="x")
        tk.Label(hdr, text="Resume Preview & Export", font=FONT_TITLE,
                 fg=TEXT_LIGHT, bg=BG_HEADER, padx=20).pack(side="left")

        toolbar = tk.Frame(self, bg=BG_MAIN, pady=10)
        toolbar.pack(fill="x", padx=20)
        make_button(toolbar, "🔄  Refresh Preview", self._refresh_preview,
                    color=ACCENT, width=20).pack(side="left")
        make_button(toolbar, "🌐  Save as HTML", self._save_html,
                    color=SECONDARY, width=16).pack(side="left", padx=(10, 0))
        make_button(toolbar, "📄  Save as PDF", self._save_pdf,
                    color=INFO, width=16).pack(side="left", padx=(10, 0))

        card = card_frame(self)
        card.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        self.preview = scrolledtext.ScrolledText(
            card, font=FONT_MONO, bg=PREVIEW_BG, fg=TEXT_DARK,
            insertbackground=TEXT_DARK,
            relief="flat", bd=0, wrap="none",
            highlightthickness=0, state="disabled"
        )
        self.preview.pack(fill="both", expand=True, padx=10, pady=10)
        self._refresh_preview()

    def _refresh_preview(self):
        text = self.builder._build_resume_text()
        self.preview.config(state="normal")
        self.preview.delete("1.0", "end")
        self.preview.insert("end", text)
        self.preview.config(state="disabled")
        self.status_cb("Resume preview updated.")

    def _save_html(self):
        name = self.builder.person.name.replace(" ", "_") or "resume"
        fp = filedialog.asksaveasfilename(
            defaultextension=".html", initialfile=f"{name}_resume",
            filetypes=[("HTML Files", "*.html"), ("All Files", "*.*")])
        if not fp:
            return
        try:
            with open(fp, "w", encoding="utf-8") as f:
                f.write(self._build_html())
            self.status_cb(f"Saved: {os.path.basename(fp)}")
            messagebox.showinfo("Saved", f"Resume saved as HTML:\n{fp}")
        except IOError as e:
            messagebox.showerror("Error", f"Could not save file:\n{e}")

    def _save_pdf(self):
        if PDF_LIB is None:
            messagebox.showerror(
                "PDF Not Available",
                "PDF export requires the 'reportlab' library.\n"
                "Install it with:  pip install reportlab")
            return
        name = self.builder.person.name.replace(" ", "_") or "resume"
        fp = filedialog.asksaveasfilename(
            defaultextension=".pdf", initialfile=f"{name}_resume",
            filetypes=[("PDF Files", "*.pdf"), ("All Files", "*.*")])
        if not fp:
            return
        try:
            self.builder.build_pdf(fp)
            self.status_cb(f"PDF saved: {os.path.basename(fp)}")
            messagebox.showinfo("Saved", f"Resume saved as PDF:\n{fp}")
        except Exception as e:
            messagebox.showerror("Error", f"Could not save PDF:\n{e}")

    # ----------------------------------------------------------
    # HTML Builder — all sections, empty sections omitted
    # Section order: Summary → Work Exp → Education → Skills →
    #   Certifications → Projects → Achievements → Languages
    # ----------------------------------------------------------
    def _build_html(self):
        b = self.builder
        p = b.person
        # Shorthand: escape user text before inserting into HTML
        esc = _html.escape

        cparts = []
        if p.phone:   cparts.append(esc(p.phone))
        if p.email:   cparts.append(
            f'<a href="mailto:{esc(p.email)}">{esc(p.email)}</a>')
        if p.address: cparts.append(esc(p.address))

        links = ""
        if p.linkedin:
            links += f'<a href="{esc(p.linkedin)}">LinkedIn</a> &nbsp; '
        if p.github:
            links += f'<a href="{esc(p.github)}">GitHub</a>'

        sec = ""   # accumulated sections HTML

        # 1. Professional Summary
        if b.objective:
            sec += (f'\n  <h2>Professional Summary</h2>'
                    f'\n  <p class="objective">{esc(b.objective)}</p>')

        # 2. Work Experience
        if b.work_experience:
            sec += "\n  <h2>Work Experience</h2>"
            for exp in b.work_experience:
                desc_html = ""
                if exp.description:
                    items = [pt.strip() for pt in exp.description.split(".")
                             if pt.strip()]
                    desc_html = ("<ul>"
                                 + "".join(f"<li>{esc(i)}.</li>" for i in items)
                                 + "</ul>")
                sec += (f'\n  <div class="entry">'
                        f'<strong>{esc(exp.title)}</strong> &mdash; {esc(exp.company)}'
                        f'<span class="dur">&nbsp;|&nbsp;{esc(exp.duration)}</span>'
                        f'{desc_html}</div>')

        # 3. Education
        if b.education_list:
            sec += "\n  <h2>Education</h2>"
            for edu in b.education_list:
                sec += (f'\n  <div class="entry">'
                        f'<strong>{esc(edu.degree)}</strong> &mdash; {esc(edu.college)}<br>'
                        f'Year: {esc(edu.year)} &nbsp;|&nbsp; CGPA / %: {esc(edu.grade)}'
                        f'</div>')

        # 4. Skills (categorised)
        if b.skill_categories and any(b.skill_categories.values()):
            sec += "\n  <h2>Skills</h2>"
            for cat, skills in b.skill_categories.items():
                if skills:
                    tags = "".join(f'<span class="tag">{esc(s)}</span>'
                                   for s in skills)
                    sec += (f'\n  <div class="skill-cat">'
                            f'<span class="cat-lbl">{esc(cat)}:</span> {tags}</div>')

        # 5. Certifications
        if b.certifications:
            items = "".join(f"<li>{esc(c)}</li>" for c in b.certifications)
            sec += f'\n  <h2>Certifications</h2>\n  <ul class="certs">{items}</ul>'

        # 6. Projects
        if b.projects:
            sec += "\n  <h2>Projects</h2>"
            for proj in b.projects:
                pts = [pt.strip() for pt in proj.description.split(".")
                       if pt.strip()]
                buls = "".join(f"<li>{esc(pt)}.</li>" for pt in pts)
                sec += (f'\n  <div class="entry">'
                        f'<strong>{esc(proj.title)}</strong>'
                        f'<ul>{buls}</ul></div>')

        # 7. Achievements
        if b.achievements:
            items = "".join(f"<li>{esc(a)}</li>" for a in b.achievements)
            sec += (f'\n  <h2>Achievements &amp; Awards</h2>'
                    f'\n  <ul class="certs">{items}</ul>')

        # 8. Languages
        if b.languages:
            lang_tags = "".join(f'<span class="tag">{esc(l)}</span>'
                                for l in b.languages)
            sec += f"\n  <h2>Languages</h2>\n  <div>{lang_tags}</div>"

        contact_line = (" &nbsp;|&nbsp; ".join(cparts)
                        if cparts else "")
        link_line    = (f'<div class="contact">{links}</div>'
                        if links else "")

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(p.name)} – Resume</title>
<style>
  body {{ font-family: 'Segoe UI', Arial, sans-serif; margin: 0;
         background: #f4f6f9; color: #2c3e50; }}
  .page {{ max-width: 820px; margin: 30px auto; background: #fff;
           padding: 40px 50px; box-shadow: 0 2px 16px rgba(0,0,0,.10); }}
  .header {{ text-align: center; border-bottom: 3px solid #3498db;
             padding-bottom: 16px; margin-bottom: 20px; }}
  .header h1 {{ margin: 0 0 6px; font-size: 28px; letter-spacing: 2px;
                color: #2c3e50; }}
  .contact {{ font-size: 13px; color: #555; margin: 4px 0; }}
  .contact a {{ color: #3498db; text-decoration: none; }}
  h2 {{ font-size: 14px; text-transform: uppercase; letter-spacing: 1px;
        color: #3498db; border-bottom: 1px solid #d5dce4;
        padding-bottom: 4px; margin: 22px 0 10px; }}
  .entry {{ margin-bottom: 10px; font-size: 14px; line-height: 1.6; }}
  .entry ul {{ margin: 4px 0 0 18px; padding: 0; }}
  .entry li {{ margin-bottom: 2px; }}
  .dur {{ float: right; color: #7f8c8d; font-size: 13px; }}
  .tag {{ display: inline-block; background: #eaf4fd; color: #2980b9;
          border: 1px solid #aed6f1; border-radius: 3px;
          padding: 2px 10px; margin: 3px 3px; font-size: 13px; }}
  .objective {{ font-size: 14px; line-height: 1.7; color: #444; }}
  ul.certs {{ padding-left: 18px; font-size: 14px; line-height: 1.8; }}
  .skill-cat {{ margin-bottom: 8px; font-size: 14px; }}
  .cat-lbl {{ font-weight: bold; color: #2c3e50; margin-right: 6px; }}
  .footer {{ text-align: center; font-size: 11px; color: #aaa;
             margin-top: 30px; border-top: 1px solid #eee;
             padding-top: 10px; }}
</style>
</head>
<body>
<div class="page">
  <div class="header">
    <h1>{esc(p.name.upper())}</h1>
    <div class="contact">{contact_line}</div>
    {link_line}
  </div>
{sec}
  <div class="footer">Generated by Smart Resume Builder</div>
</div>
</body>
</html>"""
        return html

    def refresh(self):
        self._refresh_preview()


# ============================================================
# PAGE: Analysis  (Completeness scoring + expanded careers)
# ============================================================

class AnalysisPage(tk.Frame):
    def __init__(self, parent, builder, status_cb):
        super().__init__(parent, bg=BG_MAIN)
        self.builder   = builder
        self.status_cb = status_cb
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=BG_HEADER, pady=12)
        hdr.pack(fill="x")
        tk.Label(hdr, text="Resume Analysis", font=FONT_TITLE,
                 fg=TEXT_LIGHT, bg=BG_HEADER, padx=20).pack(side="left")

        # Scrollable container so career suggestions are never clipped
        canvas = tk.Canvas(self, bg=BG_MAIN, highlightthickness=0)
        vsb = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True, padx=0, pady=0)

        body = tk.Frame(canvas, bg=BG_MAIN)
        wid = canvas.create_window((0, 0), window=body, anchor="nw")
        body.bind("<Configure>",
                  lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(wid, width=e.width))

        # Mouse-wheel scrolling
        def _on_wheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", _on_wheel)

        inner = tk.Frame(body, bg=BG_MAIN, padx=20, pady=16)
        inner.pack(fill="both", expand=True)
        inner.columnconfigure(0, weight=1)
        inner.columnconfigure(1, weight=2)

        # ── Score card ─────────────────────────────────────────
        score_card = card_frame(inner)
        score_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        section_header(score_card, "Resume Completeness")
        sc_frm = tk.Frame(score_card, bg=BG_CARD, padx=16, pady=14)
        sc_frm.pack(fill="both", expand=True)

        self.score_label = tk.Label(sc_frm, text="—",
                                    font=("Segoe UI", 48, "bold"),
                                    fg=ACCENT, bg=BG_CARD)
        self.score_label.pack(pady=(10, 0))
        tk.Label(sc_frm, text="Final Score", font=FONT_BODY,
                 fg=TEXT_MUTED, bg=BG_CARD).pack()

        self.breakdown_label = tk.Label(
            sc_frm, text="", font=FONT_SMALL,
            fg=TEXT_MUTED, bg=BG_CARD)
        self.breakdown_label.pack(pady=(4, 0))

        self.bar_canvas = tk.Canvas(sc_frm, height=18, bg=BG_CARD,
                                    highlightthickness=0)
        self.bar_canvas.pack(fill="x", pady=(12, 0))

        # Checklist labels area
        self.checks_frm = tk.Frame(sc_frm, bg=BG_CARD)
        self.checks_frm.pack(fill="x", pady=(14, 0))

        make_button(sc_frm, "Run Analysis", self._run,
                    color=ACCENT, width=18).pack(pady=(16, 0))

        # ── Suggestions card ───────────────────────────────────
        sug_card = card_frame(inner)
        sug_card.grid(row=0, column=1, sticky="nsew")
        section_header(sug_card, "Improvement Suggestions")
        sug_frm = tk.Frame(sug_card, bg=BG_CARD, padx=16, pady=12)
        sug_frm.pack(fill="both", expand=True)

        self.sug_text = scrolledtext.ScrolledText(
            sug_frm, font=FONT_BODY, height=16,
            bg=PREVIEW_BG, fg=TEXT_DARK, relief="flat", bd=0,
            insertbackground=TEXT_DARK,
            highlightthickness=0, state="disabled")
        self.sug_text.pack(fill="both", expand=True)

        # ── Career card (full width) ───────────────────────────
        career_card = card_frame(inner)
        career_card.grid(row=1, column=0, columnspan=2,
                         sticky="ew", pady=(10, 0))
        section_header(career_card, "Career Suggestions")
        self.career_frm = tk.Frame(career_card, bg=BG_CARD, padx=16, pady=14)
        self.career_frm.pack(fill="x")
        tk.Label(self.career_frm,
                 text="Run analysis to see career suggestions.",
                 font=FONT_BODY, fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")

    def _run(self):
        base, bonus, suggestions = self.builder.get_analysis()
        final = base + bonus

        color = (BTN_SUCCESS if final >= 80
                 else (SECONDARY if final >= 50 else BTN_DANGER))

        # Score label
        self.score_label.config(text=str(final), fg=color)

        # Breakdown line
        bonus_str = f"+{bonus} bonus" if bonus else "no bonus"
        self.breakdown_label.config(
            text=f"Base: {base}  |  Bonus: {bonus_str}  |  Final: {final}")

        # Bar
        self.bar_canvas.update_idletasks()
        w = self.bar_canvas.winfo_width()
        self.bar_canvas.delete("all")
        self.bar_canvas.create_rectangle(0, 0, w, 18, fill=BORDER_COLOR, outline="")
        bar_w = int(w * min(final, 105) / 105)
        self.bar_canvas.create_rectangle(0, 0, bar_w, 18, fill=color, outline="")

        # Section checklist
        for widget in self.checks_frm.winfo_children():
            widget.destroy()
        b = self.builder
        p = b.person
        checks = [
            ("Personal Info",      bool(p.name and p.phone and p.email)),
            ("Professional Summary", bool(b.objective)),
            ("Education",          bool(b.education_list)),
            ("Skills",             bool(b.get_all_skills())),
            ("Work Experience",    bool(b.work_experience)),
            ("Projects",           bool(b.projects)),
            ("Certifications",     bool(b.certifications)),
            ("Languages",          bool(b.languages)),
            ("Achievements",       bool(b.achievements)),
        ]
        for label, ok in checks:
            icon = "✓" if ok else "✗"
            fg   = BTN_SUCCESS if ok else BTN_DANGER
            tk.Label(self.checks_frm, text=f" {icon}  {label}",
                     font=FONT_SMALL, fg=fg, bg=BG_CARD,
                     anchor="w").pack(anchor="w", pady=1)

        # Suggestions
        self.sug_text.config(state="normal")
        self.sug_text.delete("1.0", "end")
        if suggestions:
            for i, s in enumerate(suggestions, 1):
                self.sug_text.insert("end", f"  {i}.  {s}\n\n")
        else:
            self.sug_text.insert(
                "end", "  ✓  Your resume looks complete. Great job!")
        self.sug_text.config(state="disabled")

        # Career suggestions
        for widget in self.career_frm.winfo_children():
            widget.destroy()
        roles = self.builder.get_career_suggestions()
        if roles:
            wrap = tk.Frame(self.career_frm, bg=BG_CARD)
            wrap.pack(fill="x")
            for role in roles:
                tk.Label(wrap, text=f"  {role}  ", font=FONT_SUBHEAD,
                         bg=ACCENT, fg=TEXT_LIGHT,
                         padx=8, pady=4, relief="flat")\
                    .pack(side="left", padx=4, pady=4)
        else:
            msg = ("Add skills first to get career suggestions."
                   if not self.builder.get_all_skills()
                   else "No strong role match yet. Keep adding relevant skills.")
            tk.Label(self.career_frm, text=msg,
                     font=FONT_BODY, fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")

        self.status_cb(f"Analysis complete. Final Score: {final}/105")

    def refresh(self):
        pass  # runs only on button click


# ============================================================
# PAGE: Save / Load Data
# ============================================================

class DataPage(tk.Frame):
    def __init__(self, parent, builder, status_cb, refresh_all_cb):
        super().__init__(parent, bg=BG_MAIN)
        self.builder     = builder
        self.status_cb   = status_cb
        self.refresh_all = refresh_all_cb
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=BG_HEADER, pady=12)
        hdr.pack(fill="x")
        tk.Label(hdr, text="Save / Load Data", font=FONT_TITLE,
                 fg=TEXT_LIGHT, bg=BG_HEADER, padx=20).pack(side="left")

        body = tk.Frame(self, bg=BG_MAIN)
        body.pack(fill="both", expand=True, padx=20, pady=16)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)

        # Save
        save_card = card_frame(body)
        save_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        section_header(save_card, "Save Data")
        s_frm = tk.Frame(save_card, bg=BG_CARD, padx=20, pady=20)
        s_frm.pack(fill="both", expand=True)
        make_label(s_frm, "Save all resume data to a JSON file.",
                   fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", pady=(0, 16))
        make_button(s_frm, "💾  Save Data", self._save,
                    color=BTN_SUCCESS, width=20).pack(anchor="w")

        # Load
        load_card = card_frame(body)
        load_card.grid(row=0, column=1, sticky="nsew")
        section_header(load_card, "Load Data")
        l_frm = tk.Frame(load_card, bg=BG_CARD, padx=20, pady=20)
        l_frm.pack(fill="both", expand=True)
        make_label(l_frm, "Load resume data from a saved JSON file.",
                   fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", pady=(0, 16))
        make_button(l_frm, "📂  Load Data", self._load,
                    color=ACCENT, width=20).pack(anchor="w")

        # Reset
        reset_card = card_frame(body)
        reset_card.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        section_header(reset_card, "New Resume")
        r_frm = tk.Frame(reset_card, bg=BG_CARD, padx=20, pady=14)
        r_frm.pack(fill="x")
        make_label(r_frm,
                   "Clear all resume data and start fresh. This cannot be undone.",
                   fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", pady=(0, 12))
        make_button(r_frm, "🗑  Reset Resume", self._reset,
                    color=BTN_DANGER, width=20).pack(anchor="w")

        # Log
        log_card = card_frame(body)
        log_card.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        section_header(log_card, "Activity Log")
        log_frm = tk.Frame(log_card, bg=BG_CARD, padx=16, pady=10)
        log_frm.pack(fill="x")
        self.log = scrolledtext.ScrolledText(
            log_frm, font=FONT_MONO, height=8, bg=PREVIEW_BG, fg=TEXT_DARK,
            insertbackground=TEXT_DARK,
            relief="flat", bd=0, highlightthickness=0, state="disabled")
        self.log.pack(fill="x")

    def _log(self, msg):
        self.log.config(state="normal")
        self.log.insert("end", f"  {msg}\n")
        self.log.see("end")
        self.log.config(state="disabled")

    def _reset(self):
        if not messagebox.askyesno(
                "Reset Resume",
                "This will permanently clear all resume data.\nContinue?",
                icon="warning"):
            return
        b = self.builder
        b.person           = Person()
        b.education_list   = []
        b.skill_categories = {}
        b.certifications   = []
        b.projects         = []
        b.work_experience  = []
        b.languages        = []
        b.achievements     = []
        b.objective        = ""
        self.refresh_all()
        self._log("Resume reset. All data cleared.")
        self.status_cb("Resume reset.")

    def _save(self):
        fp = filedialog.asksaveasfilename(
            defaultextension=".json", initialfile="resume_data",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")])
        if not fp:
            return
        ok, msg = self.builder.save_data(fp)
        if ok:
            self._log(f"Saved to: {fp}")
            self.status_cb("Data saved.")
            messagebox.showinfo("Saved", f"Data saved to:\n{fp}")
        else:
            self._log(f"ERROR: {msg}")
            messagebox.showerror("Error", f"Could not save:\n{msg}")

    def _load(self):
        fp = filedialog.askopenfilename(
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")])
        if not fp:
            return
        ok, msg = self.builder.load_data(fp)
        if ok:
            self._log(f"Loaded from: {fp}")
            self.status_cb("Data loaded.")
            self.refresh_all()
            messagebox.showinfo("Loaded", "Data loaded successfully.")
        else:
            self._log(f"ERROR: {msg}")
            messagebox.showerror("Error", f"Could not load:\n{msg}")

    def refresh(self):
        pass


# ============================================================
# MAIN APPLICATION WINDOW
# ============================================================

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Smart Resume Builder")
        self.geometry("1150x720")
        self.minsize(950, 600)

        self._current_page = "Personal Info"
        self.builder = ResumeBuilder()

        self._configure_ttk_style()
        self._build_layout()
        self._build_sidebar()
        self._build_pages()
        self._switch_page("Personal Info")

    # --------------------------------------------------------
    # ttk styling (Scrollbar, Separator) — must be redone on
    # every theme switch since ttk widgets don't use plain
    # bg=/fg= options.
    # --------------------------------------------------------
    def _configure_ttk_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TSeparator", background=BORDER_COLOR)
        style.configure("Vertical.TScrollbar",
                        background=SCROLLBAR_FG,
                        troughcolor=SCROLLBAR_BG,
                        bordercolor=SCROLLBAR_BG,
                        arrowcolor=TEXT_MUTED,
                        lightcolor=SCROLLBAR_FG,
                        darkcolor=SCROLLBAR_FG)
        style.map("Vertical.TScrollbar",
                  background=[("active", ACCENT)])

        # Best-effort theming of stock tk dialogs (messagebox, etc.)
        # Tk's option database affects widgets created afterwards.
        self.option_add("*Dialog.msg.font", "Segoe\\ UI 10")
        self.option_add("*Dialog.msg.background", BG_CARD)
        self.option_add("*Dialog.msg.foreground", TEXT_DARK)
        self.option_add("*Dialog.background", BG_CARD)
        self.option_add("*Button.background", BG_CARD)
        self.option_add("*Button.foreground", TEXT_DARK)

        self.configure(bg=BG_SIDEBAR)

    def _build_layout(self):
        self.sidebar = tk.Frame(self, bg=BG_SIDEBAR, width=215)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.content = tk.Frame(self, bg=BG_MAIN)
        self.content.pack(side="right", fill="both", expand=True)

        self.status_bar = tk.Label(
            self.content, text="Welcome to Smart Resume Builder",
            font=FONT_SMALL, fg=TEXT_MUTED, bg=BORDER_COLOR,
            anchor="w", padx=10, pady=4)
        self.status_bar.pack(side="bottom", fill="x")

        self.page_frame = tk.Frame(self.content, bg=BG_MAIN)
        self.page_frame.pack(fill="both", expand=True)

    def _build_sidebar(self):
        logo = tk.Frame(self.sidebar, bg=LOGO_BG, pady=18)
        logo.pack(fill="x")
        tk.Label(logo, text="📄", font=("Segoe UI", 22),
                 bg=LOGO_BG, fg=TEXT_LIGHT).pack()
        tk.Label(logo, text="Resume Builder",
                 font=("Segoe UI", 12, "bold"),
                 bg=LOGO_BG, fg=TEXT_LIGHT).pack()
        tk.Label(logo, text="Smart Edition",
                 font=("Segoe UI", 8),
                 bg=LOGO_BG, fg=SIDEBAR_TEXT).pack()

        ttk.Separator(self.sidebar, orient="horizontal").pack(fill="x")

        nav_items = [
            ("Personal Info",   "👤"),
            ("Work Experience", "💼"),
            ("Education",       "🎓"),
            ("Skills",          "🛠"),
            ("Projects",        "📂"),
            ("Extra",           "🏆"),
            ("Preview",         "👁"),
            ("Analysis",        "📊"),
            ("Save / Load",     "💾"),
        ]

        self.nav_buttons = {}
        for label, icon in nav_items:
            btn = tk.Button(
                self.sidebar,
                text=f"  {icon}  {label}",
                font=FONT_BODY,
                bg=BG_SIDEBAR, fg=SIDEBAR_TEXT,
                activebackground=ACCENT, activeforeground=SIDEBAR_ACTIVE_TEXT,
                relief="flat", anchor="w", padx=10, pady=9,
                bd=0, cursor="hand2",
                command=lambda l=label: self._switch_page(l))
            btn.pack(fill="x")
            btn.bind("<Enter>", lambda e, b=btn, l=label: self._nav_hover(b, l, True))
            btn.bind("<Leave>", lambda e, b=btn, l=label: self._nav_hover(b, l, False))
            self.nav_buttons[label] = btn

        tk.Frame(self.sidebar, bg=BG_SIDEBAR).pack(fill="both", expand=True)

        # ---- Theme toggle ----
        ttk.Separator(self.sidebar, orient="horizontal").pack(fill="x")
        is_dark = CURRENT_THEME == "dark"
        toggle_text = "  ☀  Light Mode" if is_dark else "  🌙  Dark Mode"
        self.theme_btn = tk.Button(
            self.sidebar, text=toggle_text, font=FONT_BODY,
            bg=BG_SIDEBAR, fg=SIDEBAR_TEXT,
            activebackground=ACCENT, activeforeground=SIDEBAR_ACTIVE_TEXT,
            relief="flat", anchor="w", padx=10, pady=9,
            bd=0, cursor="hand2", command=self._toggle_theme)
        self.theme_btn.pack(fill="x")
        self.theme_btn.bind("<Enter>", lambda e: self.theme_btn.config(bg=NAV_HOVER))
        self.theme_btn.bind("<Leave>", lambda e: self.theme_btn.config(bg=BG_SIDEBAR))

        tk.Label(self.sidebar, text="v1.0.0",
                 font=("Segoe UI", 8), fg=TEXT_MUTED,
                 bg=BG_SIDEBAR).pack(pady=8)

    def _nav_hover(self, btn, label, entering):
        if label == self._current_page:
            return  # don't override the active highlight
        btn.config(bg=NAV_HOVER if entering else BG_SIDEBAR)

    def _build_pages(self):
        def status(msg):
            self.status_bar.config(text=f"  {msg}")

        self.pages = {
            "Personal Info":   PersonalInfoPage(
                self.page_frame, self.builder, status),
            "Work Experience": WorkExperiencePage(
                self.page_frame, self.builder, status),
            "Education":       EducationPage(
                self.page_frame, self.builder, status),
            "Skills":          SkillsPage(
                self.page_frame, self.builder, status),
            "Projects":        ProjectsPage(
                self.page_frame, self.builder, status),
            "Extra":           ExtraPage(
                self.page_frame, self.builder, status),
            "Preview":         PreviewPage(
                self.page_frame, self.builder, status),
            "Analysis":        AnalysisPage(
                self.page_frame, self.builder, status),
            "Save / Load":     DataPage(
                self.page_frame, self.builder, status,
                self._refresh_all),
        }
        for page in self.pages.values():
            page.place(relx=0, rely=0, relwidth=1, relheight=1)

    def _switch_page(self, name):
        if name in self.pages:
            self._current_page = name
            self.pages[name].refresh()
            self.pages[name].lift()
        for label, btn in self.nav_buttons.items():
            btn.config(bg=ACCENT if label == name else BG_SIDEBAR,
                       fg=SIDEBAR_ACTIVE_TEXT if label == name else SIDEBAR_TEXT)

    def _refresh_all(self):
        for page in self.pages.values():
            page.refresh()

    # --------------------------------------------------------
    # Theme switching: swap the palette, then rebuild the whole
    # UI so every widget is re-created with the new colors.
    # --------------------------------------------------------
    def _toggle_theme(self):
        new_theme = "dark" if CURRENT_THEME == "light" else "light"
        apply_theme(new_theme)

        current_page = self._current_page
        status_text = self.status_bar.cget("text")

        # Flush any unsaved in-page state to the builder before destroying widgets.
        for page in self.pages.values():
            if hasattr(page, "_flush"):
                page._flush()

        self.sidebar.destroy()
        self.content.destroy()

        self._configure_ttk_style()
        self._build_layout()
        self._build_sidebar()
        self._build_pages()
        self._switch_page(current_page)
        self.status_bar.config(text=status_text)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    app = App()
    app.mainloop()