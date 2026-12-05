"""Make the sealed tests run outside this laptop without editing sealed files.

src/hlsyn_small.py and scripts/run_eval.py are sealed with absolute paths. This file adds the
batch toolkit (../../toolkit) to sys.path and, when the sealed DATA_TAR does not exist or
HLSYN_DATA_TAR is set, points hlsyn_small.load at the package copy of the dataset.
"""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(PKG, "..", "..", "toolkit"))
sys.path.insert(0, os.path.join(PKG, "src"))

import hlsyn_small  # noqa: E402

_tar = os.environ.get("HLSYN_DATA_TAR")
if not _tar and not os.path.exists(hlsyn_small.DATA_TAR):
    _tar = os.path.join(PKG, "data", "HLSyn_data.tar.gz")
if _tar:
    hlsyn_small.DATA_TAR = _tar
    _defaults = list(hlsyn_small.load.__defaults__)
    _defaults[1] = _tar
    hlsyn_small.load.__defaults__ = tuple(_defaults)
