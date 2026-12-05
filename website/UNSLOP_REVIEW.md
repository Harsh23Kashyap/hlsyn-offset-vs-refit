# Unslop review

Guide: Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (SKILL.md and references/signs.md). Screens reviewed as images: qa/screenshots/desktop-home.png and qa/screenshots/phone-text-250.png (two crops). The tablet 200% screenshot was not opened (screenshot budget of 3); the QA overflow and narrow-column checks passed for it.

## Direction

- Product: a study page for one question about HLS performance predictors, with a bench for each held-out kernel.
- Character: exact, quiet, report-like.
- World: an HLS synthesis report; copper from board traces.
- Moment: the per-kernel d chart.
- Signature: copper trace bars, only in the chart.

## Signs checked (from signs.md)

| Group | Found | Fix |
|---|---|---|
| Surfaces and color | none: one warm grey ramp, one copper accent, no gradients, glows or blobs | none needed |
| Type | none: weights 400 and 500, sentence case, tabular Menlo figures, no italic | none needed |
| Icons | none: no emoji or icons | none needed |
| Spacing | on the 4px grid after the QA fixes; v18 group label sat tight against the trmm-opt row above it | added 12px before each chart group after the first |
| Copy | none: no exclamation marks, no hype, labels without periods | none needed |
| Components | numeric table headers were left aligned over right-aligned figures, so columns read as misaligned | right-aligned every numeric column header |
| Charts | one series, neutral bars, one copper highlight for the selected kernel, muted grid and mono labels | none needed |
| Landing and hero | split hero with one primary action; no badges or social proof | none needed |
| Motion | none on load; playback is user-started and finite | none needed |
| Template look | none: Charter, Avenir Next and Menlo chosen for the report world, not defaults | none needed |

## Enlarged text

At 250% on the phone, the result block's rem padding squeezed the finding into a narrow column; padding is now fixed at 4px by 16px. Headings, the hero, the paper section and the bench read in one column without overflow.

## QA runs

First run: 35 passed, 5 failed (status text squeezed, phone 250% select overflow, bench heading squeezed, layout shift on both Lighthouse presets). After fixes: 40 passed, 0 failed. Final run after this review is recorded in qa/qa-report.json; earlier reports are in qa/history/.
