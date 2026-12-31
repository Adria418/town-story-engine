"""trade_town, variant "gone" (see trade_town.py)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("trade_town_base_gone", os.path.join(os.path.dirname(__file__), "trade_town.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)
_m.VARIANT = "gone"


def build(rng, lk):
    _m.build(rng, lk)
