# Substance

## What an expert learns

For a small tree model on the released HLSyn labels, refitting with 10 designs of a new kernel beat a constant per-kernel offset on 10 of 12 held-out kernels (p = 0.039), even though 0.629 of the zero-shot error was a level shift, so the 10 designs also carry within-kernel pragma information that an offset discards.

## Strongest objection

The model is one gradient-boosted tree per target on 43 hand-made features, and refit at sample weight 20 is not the paper's fine-tuning. A GNN or transformer encoder that already ranks designs well within an unseen kernel could leave only a level shift to fix, in which case offset might match refit there. That case is unrun.

## Auditor verdict

Accept. All 13 claims in claims.json resolve to their evidence (10 JSON pointers into results/ files and 3 text claims checked against PROTOCOL.md, BASELINE_FIDELITY.md and the paper text); the primary result (10 of 12, p = 0.039) is recomputed by an independent validator (174 of 174 checks) and reproduced by a byte-identical rerun. The strongest objection above is stated on the site and in the email, and the encoder case is listed as unrun. Not thin: the extension is a sealed, pre-registered test with a stated control, not a rerun of the paper.
