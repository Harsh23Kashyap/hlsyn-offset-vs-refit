# UI spec: HLSyn offset versus refit adaptation

## Audience and job

A reader who knows high-level synthesis or ML for EDA, likely the lab itself, with five minutes. Job: see what HLSyn set out to measure, what we reproduced, what our one extension tested, and check a single held-out kernel's numbers for themselves.

## Direction (from the research object)

- Product: a study page for one question about HLS performance predictors, with a bench to inspect one held-out kernel at a time.
- Character: exact, quiet, report-like.
- World: the synthesis report an HLS tool prints after a run: fixed-width figure columns, ruled tables, the kernel name at the top, latency and resource use in plain rows. The accent is the copper of the FPGA board traces these designs run on.
- Moments: one. The per-kernel d chart, where each of the 12 held-out kernels is a copper trace from the zero line.
- Signature: copper trace bars. Used only in the chart and the bench's d readout.

## Type pairing

Charter for headings and running text (installed on macOS, falls back to Georgia and serif). Avenir Next for labels and controls (falls back to system sans). Menlo for every figure and kernel name, with tabular figures, the way a synthesis report sets them. Sizes: 15, 17, 20, 26, 36 px steps; weights 400 and 500 only.

## Palette with contrast

Neutrals are a warm grey ramp, close to report paper, not tinted enough to read as brown. One accent, copper #985830, used for the selected kernel, the primary button and the key figure. Full pairs with ratios are in palette.json and checked by prt contrast. Dark scheme uses the same ramp inverted with a lighter copper #e3a47c.

## Spacing

4 px grid. Page edge 24 (phone 16), section gap 48, inside a card 20, label to value 8. Tables use 8 by 12 cell padding.

## Layout archetype

Synthesis report split. First screen: left column holds the question, the finding with its denominator, the control result and one saved kernel readout with the Inspect action; right column holds the chart. Below, report sections as disclosures: the paper, our reproduction, our extension, the bench, methods and limits, evidence, sources and licenses. Everything stacks into one column under 60rem and at 200% and 250% text.

## Signature visualisation

Horizontal bars, one row per held-out kernel (6 v20, 6 v18), length = d in log2 PERF RMSE, drawn from a zero line. Bars right of zero mean refit won. Neutral grey for every kernel except the selected one, which is copper. Kernel names in Menlo at the left, d value at the bar end. The chart is SVG with a text table fallback inside the same figure.

## Control states

Kernel select (native select, 44 px), compare select, Inspect, Play through kernels, Pause, Export record. Hover: surface step. Focus: 3 px outline in the text colour. Disabled: muted text, no pointer. Selected chart row: copper bar plus bold-free label colour change.

## Motion

None on load. One user-started playback steps the bench through the 12 kernels at 1.2 s each, stops after the last, pauses on Pause or a hidden tab. Under reduced motion the Play button is hidden and the full table is the static path.

## Copy tone

Plain and specific. Each heading names its own setting (paper, our reproduction on v20 and v18, our extension). Every number carries its denominator and unit. No exclamation marks, no hype, sentence case.

## References used

1. Vitis HLS csynth report layout (fixed-width figure columns): decided Menlo tabular figures and ruled tables for every number.
2. Unslop by Damir Sokolovsky (CC BY 4.0), SKILL.md and signs.md: decided one accent, one moment, quiet chrome, no uppercase tracked labels.
3. Edward Tufte's dot and bar charts with a zero reference line: decided a single horizontal bar chart from zero rather than paired dots.
4. The HLSyn paper's Table 5 (transductive, zero-shot, adaptation columns): decided the reproduction table keeps the paper's three settings in the same order.
