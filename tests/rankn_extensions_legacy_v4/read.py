#!/usr/bin/env python3
"""Execute every original Sum32 complete-frame Owner replay predicate."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import derive
_body, WHOLE_READER_INVERSE = derive.derive("read.py")
exec(compile(_body, __file__, "exec", dont_inherit=True, optimize=0), globals())
