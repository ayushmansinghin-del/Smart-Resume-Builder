# Smart Resume Builder

A desktop resume builder built with Python and Tkinter as a first-year BTech project at NIET. It provides a multi-page GUI for entering resume data across nine sections, scoring resume completeness, matching skills to career roles, and exporting the resume to HTML and PDF.

---

## Project Motivation

This project was built to practise and demonstrate:

- **Object-Oriented Programming** — each resume section is modelled as its own class
- **GUI development** — building a multi-page desktop application with Tkinter
- **File handling** — reading and writing JSON, HTML, and PDF files
- **Data persistence** — saving and restoring user data between sessions
- **Exception handling** — gracefully managing missing files, invalid input, and export errors

---

## Features

- **9 resume sections** — Personal Info, Work Experience, Education, Skills, Projects, Certifications, Languages, Achievements, and a Summary page
- **Resume scoring** — completeness score out of 105 with a per-section checklist and improvement suggestions
- **Career suggestions** — rule-based role matching from your entered skill set (keyword-based, not ML)
- **Export** — HTML file and PDF (via reportlab or fpdf2); plain-text preview is shown in-app
- **JSON save / load** — persist resume data to a file and reload it in a later session
- **Light and dark themes** — toggle without losing in-progress input
- **Reset** — clear all data to start a fresh resume

---

## Screenshots

**Main Resume Builder Interface**
![Main Interface](screenshots/main-builder.png)

**Resume Analysis Dashboard**
![Analysis Dashboard](screenshots/analysis-dashboard.png)

**Resume Preview and Export**
![Preview Export](screenshots/preview-export.png)

---

## Technologies Used

- **Python 3.9+**
- **Tkinter** — standard library GUI toolkit (no install needed)
- **reportlab** / **fpdf2** — optional PDF generation
- **json** — resume data persistence (standard library)
- **OOP** — data models (`Person`, `Education`, `WorkExperience`, `Project`) with separate UI page classes

---

## Installation

1. Make sure Python 3.9 or newer is installed.
2. Clone or download this repository.
3. Install the optional PDF dependency:

```bash
pip install reportlab
```

> **tkinter** is bundled with the standard Python installer on Windows and most Linux distributions.  
> On Ubuntu / Debian you may need:
> ```bash
> sudo apt install python3-tk
> ```

---

## Running the Application

```bash
python resume.py
```

No additional setup required. The application opens directly.

---

## Project Structure

```
Smart-Resume-Builder/
├── resume.py          # Entire application (single-file)
├── requirements.txt   # Python dependencies
├── LICENSE
├── README.md
├── .gitignore
└── screenshots/
    ├── main-builder.png
    ├── analysis-dashboard.png
    └── preview-export.png
```

---

## Current Limitations

- Single-file architecture — all logic, UI, and data models live in `resume.py`
- PDF layout is basic; complex or very long text may not render perfectly
- Career suggestions are rule-based keyword matching, not machine learning
- No undo / redo support within a session
- The resume preview is read-only; editing is done section by section

---

## Future Improvements

- Multiple resume templates
- Export to DOCX format
- Drag-and-drop section reordering
- Spell-check integration
- Cloud save / sync

---

## Concepts Demonstrated

Object-Oriented Programming · Tkinter GUI · File I/O (JSON, HTML, PDF) · Exception Handling · Data Modelling · Theme switching

---

## License

MIT — see [LICENSE](LICENSE).
