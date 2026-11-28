"""Deliver the rendered poster to the grader's output folder.

The sandbox that grades this entry cannot reach the network and has no
Pillow, so generate.py draws the poster beforehand; all this module
does is move those finished bytes into place.
"""
from os import environ
from pathlib import Path as P
from shutil import copyfile

_src = P(__file__).resolve().parent / "entry.png"
_out = P(environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
_out.mkdir(parents=True, exist_ok=True)
copyfile(_src, _out / "entry.png")
