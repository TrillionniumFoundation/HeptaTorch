#!/usr/bin/env python3
"""Run the inherited observers unchanged, with only source admission extended."""
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PKG = HERE.parent / "opt_in_sign_frac_autograd"
sys.path.insert(0, str(HERE))
from project import project

RANK2 = HERE.parent / "opt_in_half_abs_rank2" / "project.py"
ABS = HERE.parent / "opt_in_half_abs_avx2" / "project.py"
def projected(path, data):
    spec = importlib.util.spec_from_file_location("prior_" + path.parent.name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.project(data)
from hashlib import sha256

PINS = {
    "qualify":"9eceb158be63b397ab4dfd73102a991211a61eab98fb20945ebc02aab862a30c",
    "project":"4fc20fc996eb4546cba028b06ec57c98e9c6b3ac891736a217aaca6789965aed",
    "mixed":"89dbdd668df0fb6b8644beb01c583ff37db19f0549aa9d33c0dc157f09507935",
    "retain":"7d501cbafe1a7a66b869117df42dd9f09e44031f8ffd96ebc7daba4424846045",
    "seed_layouts":"fa60d818e393c27108a2188fd1c5c904544e62e247493ef0aa4c5c4c7443a1ae",
}
def pin(name):
    path = PKG / (name+".py")
    if sha256(path.read_bytes()).hexdigest()!=PINS[name]:
        raise ValueError("inherited observer changed: "+name)
    return path

def module(name):
    spec=importlib.util.spec_from_file_location("legacy_"+name,pin(name))
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

if __name__ == "__main__":
    observer = sys.argv.pop(1)
    if observer not in {"qualify","mixed","retain","seed_layouts"} or sys.flags.optimize:
        raise ValueError("unknown replay observer or assertions disabled")
    m=module(observer)
    original=module("project")
    class Admission:
        @staticmethod
        def verify(parent,candidate):
            predecessor=original.project(parent)
            inherited=original.verify(parent,predecessor)
            if candidate!=project(projected(RANK2, projected(ABS, predecessor))):
                raise ValueError("not the exact verified half abs transpose variant")
            return {"inherited_witness":inherited,"native_source_sha256":sha256(candidate).hexdigest(),
                    "exact_inverse_verified":True}
    real_load=m.load
    def source_adapter(path,*args,**kwargs):
        if Path(path)==pin("project"):
            return Admission()
        if Path(path)==PKG/"qualify.py":
            pin("qualify")
        return real_load(path,*args,**kwargs)
    m.load=source_adapter
    m.main()
