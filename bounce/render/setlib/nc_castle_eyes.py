"""nc_castle, variant "eyes": the silhouette Milos in the dark room all face the door, red eyes on."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("nc_castle_base_eyes", os.path.join(os.path.dirname(__file__), "nc_castle.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)
_m.VARIANT = "eyes"


def build(rng, lk):
    _m.build(rng, lk)
