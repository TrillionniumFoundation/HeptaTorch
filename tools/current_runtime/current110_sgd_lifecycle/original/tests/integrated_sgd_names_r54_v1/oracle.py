"""Load complete pinned upstream optimizer modules on an identified CPU backend."""
import hashlib
import importlib.util
from pathlib import Path
import sys
import sysconfig
import types

REPO = Path(__file__).resolve().parents[2]
UPSTREAM = REPO / "tools/current_runtime/integrated_sgd_names_r54_v1/upstream"
PINS = {
    "optimizer.py": {"bytes": 52695, "sha256": "4b0ecf48fa034f60e6ac1e5055846bbc907ec63c2f174b1bb81472354593075b"},
    "sgd.py": {"bytes": 20307, "sha256": "a187e9eded4e5b6ac269b8000fe18688b84a8bad53be9daa670f73ab5456fd08"},
    "LICENSE": {"bytes": 3464, "sha256": "bd018feef8825e88181c84eb7e3aa4eafb8f08a20d9fd6ef948569610c4a3e43"},
}


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def load(torch_site):
    root = Path(torch_site).resolve()
    for name, pin in PINS.items():
        if identity((UPSTREAM / name).read_bytes()) != pin:
            raise ValueError("pinned complete upstream source changed: " + name)
    sys.path.insert(0, sysconfig.get_paths()["purelib"])
    sys.path.insert(0, str(root))
    import torch
    if not Path(torch.__file__).resolve().is_relative_to(root):
        raise ValueError("the selected existing Torch installation was not imported")
    if torch.__version__ != "2.10.0+cpu" or torch.version.git_version != "449b1768410104d3ed79d3bcfe4ba1d65c7f22c0":
        raise ValueError("the identified existing numerical backend changed")
    torch.set_num_threads(1)
    package = types.ModuleType("_heptatorch_frozen_optim_r54")
    package.__path__ = [str(UPSTREAM)]
    sys.modules[package.__name__] = package
    for leaf in ("optimizer", "sgd"):
        name = package.__name__ + "." + leaf
        spec = importlib.util.spec_from_file_location(name, UPSTREAM / (leaf + ".py"))
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
        setattr(package, leaf, module)
    provenance = {
        "python_optimizer_revision": "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457",
        "complete_python_modules_executed_unchanged": True,
        "complete_source_files": PINS,
        "torch_backend_version": torch.__version__,
        "torch_backend_git_version": torch.version.git_version,
        "torch_backend_path": str(Path(torch.__file__).resolve()),
        "frozen_revision_native_wheel_executed": False,
        "reference_scope": "complete frozen SGD and Optimizer Python modules on the identified existing CPU tensor backend",
    }
    return torch, package.sgd.SGD, provenance
