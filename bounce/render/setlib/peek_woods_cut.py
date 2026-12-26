"""peek_woods, variant "cut" (see peek_woods.py): Milo's cabin with its +y side wall taken away, for the camera."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("peek_woods_base_cut", os.path.join(os.path.dirname(__file__), "peek_woods.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)
_m.VARIANT = "cut"


def build(rng, lk):
    _m.build(rng, lk)
