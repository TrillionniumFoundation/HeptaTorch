#!/usr/bin/env python3
"""Complete original Sum32 source preparation with explicit exact2537 admission."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import derive
_body, WHOLE_SOURCE_INVERSE = derive.derive("source.py")
exec(compile(_body, __file__, "exec", dont_inherit=True, optimize=0), globals())
