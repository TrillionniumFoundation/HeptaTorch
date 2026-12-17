"""Complete original Sum32 fixture and worker source preparation."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import binding
import derive
derive.execute('source.py', globals())
