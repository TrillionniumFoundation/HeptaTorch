#!/usr/bin/env python3
"""Fresh actual Torch retention and backward observations for every layout240 recipe."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("layout240_reference_derivation", HERE / "derive.py")
derivation = importlib.util.module_from_spec(spec)
spec.loader.exec_module(derivation)
old = derivation.load(derivation.OLD + "reference.py", "layout240_original_actual_collector")
source, DERIVATION = derivation.specialize(old.source, [
    ("heptatorch.common2671.retained-coexistence.", "heptatorch.common2699.retained-layout240.", 2),
    ('and len(rows) == fixed["cases"] == 8', 'and len(rows) == fixed["cases"] == 240', 1),
    ('and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 40',
     'and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 1200', 1),
], "complete actual reference lifecycle")
scope = dict(__name__="layout240_actual_reference", __file__=str(Path(__file__).resolve()), collect=old.collect)
exec(compile(source, str(HERE / "derived-reference.py"), "exec", dont_inherit=True, optimize=0), scope)
main = scope["main"]

if __name__ == "__main__":
    main()
