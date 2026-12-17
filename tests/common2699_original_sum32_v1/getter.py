"""Complete original two-call explicit getter and independent pure regeneration."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import derive
derive.execute('getter.py', globals())
