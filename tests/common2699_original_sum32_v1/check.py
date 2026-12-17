"""Check full original32 source, getter and reader wiring without tensor execution."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import derive
derive.execute('check.py', globals())
