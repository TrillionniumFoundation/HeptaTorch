"""Fixed additive recipes; original 731-case prefix remains independently executed."""
import copy
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("smallint_fixed_complete_producer", HERE / "fixtures.py")
producer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(producer)
complete = producer.prepare(HERE.parents[1])
for name in ("DTYPES", "WIDTHS", "ACTIONS", "digest", "snapshot", "make", "source", "custom", "LENGTHS", "GEOMETRIES"):
    globals()[name] = getattr(complete, name)
def cases():
    return copy.deepcopy(complete.added)
