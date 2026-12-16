#!/usr/bin/env python3
"""Execute the entire original Sum32 native driver on exact2537."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import derive
_body, WHOLE_WORKER_INVERSE = derive.derive("worker.py")
exec(compile(_body, __file__, "exec", dont_inherit=True, optimize=0), globals())
