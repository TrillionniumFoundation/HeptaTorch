#!/usr/bin/env python3
"""Execute the complete original paired cold producer with an explicit Int32 source stage."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
path = HERE / "derive.py"
spec = importlib.util.spec_from_file_location("triidx32_fill_complete_builder_derivation", path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
body, BUILDER_DERIVATION = helper.derive()
exec(compile(body, str(HERE / "build.py") + ":whole-original-source-inverse",
             "exec", dont_inherit=True, optimize=0), globals())
