# Brief-Driven-Slides

Offline audience/time-constrained scientific presentation Skill. It combines native evidence-linked narrative planning with deterministic slide/time validation, editable PPTX generation, speaker notes, real PDF and per-slide rendering.

```bash
python run.py prepare --case /input/case.json --work /app/work --out /app/output
python run.py build --case /input/case.json --ir /app/work/presentation_ir.json --work /app/work --out /app/output
python run.py verify --case /input/case.json --work /app/work --out /app/output --review /app/work/review.json
```

The audit requires audience role, positive duration, per-slide times, total planned time within budget, slide-count bounds, substantive notes and a Q&A/backup page. It records planned seconds against the brief. The bundled example is a synthetic 4-minute, 6-slide talk for cross-disciplinary researchers.

Host requirements: Python 3, `python-pptx` 1.x/lxml/Pillow, Matplotlib/fontTools, LibreOffice and Poppler. Paths are configurable; production normally uses `/input`, `/app/work`, `/app/output`. No runtime installation or network access.

Time allocation is a transparent plan, not a measured rehearsal. Native review must still assess scientific wording and actual slides. Arbitrary animations, automatic rehearsal and audience research are not claimed.
