# src

hlsyn_small.py loads the HLSyn tarball (sha256 checked), builds 7 source counts and 36 pragma features, and fits one gradient-boosted tree per target. It also holds the transductive, zero-shot, refit and offset settings. Sealed in results/freeze.json. DATA_TAR is this laptop's path; change it in a copy on another machine.
