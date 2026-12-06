#!/usr/bin/env python3
"""Execute bound original observers with only exact composition admission extended."""
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("integration_projection", HERE / "project.py")
integration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(integration)

RUNTIME = HERE.parent
SIGN = RUNTIME / "opt_in_sign_frac_autograd"
UNARY = RUNTIME / "opt_in_unary_strided"
SQUARE = RUNTIME / "opt_in_square_strided"
RECIPROCAL = RUNTIME / "opt_in_reciprocal_autograd"


class Admission:
    @staticmethod
    def verify(parent, candidate):
        return integration.verify(parent, candidate)


def original_observer(name):
    if name.startswith("reciprocal-"):
        directory = "opt_in_reciprocal_autograd"
        filename = {"reciprocal-autograd": "qualify", "reciprocal-strided": "strided",
                    "reciprocal-seed-layouts": "seed_layouts"}[name]
    elif name in ("square", "square-seed-layouts"):
        directory = "opt_in_square_strided"
        filename = "qualify" if name == "square" else "seed_layouts"
    else:
        directory = "opt_in_unary_strided" if name == "unary" else "opt_in_sign_frac_autograd"
        filename = "qualify" if name == "unary" else name
    observer = integration.load(directory + "/" + filename + ".py")
    original_load = observer.load

    def source_admission(path, *args, **kwargs):
        if Path(path) in (SQUARE / "project.py", RECIPROCAL / "project.py"):
            # Preserve the original parent projector used by the square
            # observer's actual predecessor-success/refusal comparison.
            projection = original_load(path, *args, **kwargs)
            integration.pinned(str(Path(path).relative_to(RUNTIME)))
            projection.verify = integration.verify
            return projection
        if Path(path) in (SIGN / "project.py", UNARY / "project.py"):
            integration.pinned(str(Path(path).relative_to(RUNTIME)))
            return Admission()
        return original_load(path, *args, **kwargs)

    observer.load = source_admission
    observer.main()


def half_transpose():
    relative = "opt_in_half_abs_transpose/qualify.py"
    raw = integration.pinned(relative)
    old = b"source=projection.project(a.parent_source.read_bytes())\n"
    new = b"source=integration_half_projection(a.parent_source.read_bytes())\n"
    integration.need(raw.count(old) == 1, "transpose source-admission site differs")
    adapted = raw.replace(old, new, 1)
    integration.need(adapted.replace(new, old, 1) == raw, "observer inverse differs")
    # All commands, numerical/geometry/ownership checks, previous-image
    # refusals, resource limits, and actual output observations remain intact.
    context = {"__name__": "__main__", "__file__": str(RUNTIME / relative),
               "integration_half_projection": integration.from_half_rank2}
    exec(compile(adapted, str(RUNTIME / relative), "exec"), context)


def main():
    if sys.flags.optimize or len(sys.argv) < 2:
        raise ValueError("an explicit observer and enabled assertions are required")
    name = sys.argv.pop(1)
    if name == "half-transpose":
        half_transpose()
    elif name in ("unary", "qualify", "mixed", "retain", "seed_layouts",
                  "square", "square-seed-layouts", "reciprocal-autograd",
                  "reciprocal-strided", "reciprocal-seed-layouts"):
        original_observer(name)
    else:
        raise ValueError("unknown integration observer: " + name)


if __name__ == "__main__":
    main()
