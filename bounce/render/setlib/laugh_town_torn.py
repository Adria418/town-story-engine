"""laugh_town with the circus tent open with its roof ripped (see laugh_town.py)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("laugh_town_base_torn", os.path.join(os.path.dirname(__file__), "laugh_town.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)
_m.VARIANT = "torn"


def build(rng, lk):
    _m.build(rng, lk)
