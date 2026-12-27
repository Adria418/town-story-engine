"""peek_woods, variant "frost_still" (see peek_woods.py)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("peek_woods_base_frost_still", os.path.join(os.path.dirname(__file__), "peek_woods.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)
_m.VARIANT = "frost_still"


def build(rng, lk):
    _m.build(rng, lk)
