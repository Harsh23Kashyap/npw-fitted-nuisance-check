"""Shared paths for the package scripts."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
TOOLKIT = os.path.join(ROOT, "toolkit")
POOL_DIR = os.path.join(ROOT, "cache", "datasets", "npw-a398bed-reduced-pool")
RELEASED = os.path.join(ROOT, "cache", "code", "NPW-a398bed-tree", "checkpoints", "eval", "Simulation",
                        "n=100000_p=20", "pi=0.5", "minProba=0.0_maxProba=0.9_skew=1.0")
for p in (os.path.join(PKG, "src"), TOOLKIT):
    if p not in sys.path:
        sys.path.insert(0, p)
