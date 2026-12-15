#!/usr/bin/env python3
"""Author strict whole-F32 checked conversion bounds for typed add alpha."""
from pathlib import Path
import hashlib
import importlib.util

HERE = Path(__file__).resolve().parent
AUTHOR = HERE.parent / "typed_owned_sgd_v1" / "emit.py"
AUTHOR_SHA = "6012453db666db371c626a7265666c9e69b1f3cbdd42b5014beb1f043ecfe75a"
raw = AUTHOR.read_bytes()
assert hashlib.sha256(raw).hexdigest() == AUTHOR_SHA
spec = importlib.util.spec_from_file_location("checked_alpha_hia_author", AUTHOR)
author = importlib.util.module_from_spec(spec)
exec(compile(raw, str(AUTHOR), "exec", dont_inherit=True, optimize=0), author.__dict__)


def build():
    f = author.F("checked_alpha", ["u64", "u64"])
    word, dtype = f.args
    whole = f.cmp("le", word, f.c(4294967295))
    magnitude = f.call("absf", word)
    half = f.both(f.cmp("eq", dtype, f.c(5)),
                  f.cmp("le", magnitude, f.c(0x477fe000)))
    bfloat = f.both(f.cmp("eq", dtype, f.c(6)),
                    f.cmp("le", magnitude, f.c(0x7f7f0000)))
    valid = f.both(whole, f.either(half, bfloat))
    f.ret(f.val("u64", "select", valid, f.c(1), f.c(0)))
    return f.finish()


if __name__ == "__main__":
    (HERE / "kernels.hepta").write_text(build(), encoding="ascii")

