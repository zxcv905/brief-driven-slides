---
name: brief-driven-slides
description: Organize scientific presentations for a specified audience, time limit and slide budget with evidence-linked narrative priorities, per-slide timing, substantive speaker notes, Q&A/evidence gaps, editable PPTX, real PDF and per-slide review. Use for 受众与时间受限的学术演讲, conference talk planning, short research presentations, slide-count reduction and audience-adapted scientific decks.
---

Read the scientific material and the delivery brief. The native Agent selects and phrases content for the stated audience; deterministic code checks the time/slide constraints, uses actual layouts, writes notes, renders and validates. Do not infer audience, duration or scientific claims from filenames or case IDs.

## Workflow

1. Read `/input/case.json`, `/input/task.md`, all attachments and resources. Preserve `case_id`, `output_contract`, audience, duration, slide-count bounds, language, dimensions and filenames. Use immutable `/input`, separate `/app/work` and `/app/output`, and the installed Skill path (normally `/skills/weekly-skill`).
2. Run `python /skills/weekly-skill/run.py prepare --case /input/case.json --work /app/work --out /app/output`. Inspect actual paper/source pages and any template inventory. Missing text extraction requires native visual inspection, not omission.
3. Read [rules/ir.md](rules/ir.md). Write `/app/work/presentation_ir.json` with audience expertise, `duration_minutes`, `slide_count`, stable slide roles, one key message per slide, evidence-linked bullets, notes and positive `duration_seconds`. Prioritize the question, necessary method context, core reported result and bounded conclusion; move secondary detail to notes or Q&A. Include an explicit `qa`/`backup` slide with evidence gaps. Do not invent content merely to fill time.
4. Run `python /skills/weekly-skill/run.py build --case /input/case.json --ir /app/work/presentation_ir.json --work /app/work --out /app/output`. The audit rejects missing audience/timing, slide-count violations, total time above budget, missing notes or missing Q&A. It emits real PPTX/PDF/previews and `timing` in the result.
5. Open the contact sheet and every full-size slide. Check narrative order, audience-appropriate terminology, key-message prominence, values/units, readable density and whether the Q&A slide addresses genuine evidence gaps. Follow [rules/review.md](rules/review.md) and write `/app/work/review.json` with current artifact hashes and per-page observations.
6. Run `python /skills/weekly-skill/run.py verify --case /input/case.json --work /app/work --out /app/output --review /app/work/review.json`. Reallocate content/time explicitly when the brief is violated; rebuild and re-review. Return editable PPTX, PDF, previews, timing and `result.json`, or an honest partial with the exact blocker.

No runtime network installation. Development timing checks are plans, not measured speaking performance or official Harness results.
