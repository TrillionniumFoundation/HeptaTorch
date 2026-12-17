"""Re-execute the complete original two-endpoint Owner reader on captured frames."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import binding
import derive
derive.execute('read.py', globals())
