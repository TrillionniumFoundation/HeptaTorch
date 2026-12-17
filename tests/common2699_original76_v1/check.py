"""Source-only complete inverse, five getter sites, and original76 import check."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import derive
derive.execute('check', globals())
