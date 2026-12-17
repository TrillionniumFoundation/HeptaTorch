"""Execute all original Sum32 cases on the independently bound current image."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import binding
import derive
derive.execute('worker.py', globals())
