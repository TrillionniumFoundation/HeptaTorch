#!/usr/bin/env python3
"""Run the unchanged 218 native 44-case gate with explicit dual2154 selection."""
import argparse
from pathlib import Path
import sys
import types
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE))
import binding

ORIGINAL="tests/typed_chain2077_recovery_v1/run.py"
ORIGINAL_SHA="0c919cf3a280821b8727645601bde19f6d9bdd117e97e78d4714fd098ba54855"


def main():
    path=ROOT/ORIGINAL
    original=binding.read(path)
    binding.need(binding.identity(original)["sha256"]==ORIGINAL_SHA,"entire frozen native 44-case runner")
    start=original.index(b"PROFILES={\n")
    end=original.index(b"\n}\n",start)+3
    old_profiles=original[start:end]
    new_profiles=("PROFILES="+repr(binding.PROFILES)+"\n").encode()
    first=original.index(b"def bind_build(")
    last=original.index(b"\ndef main():",first)
    old_binding=original[first:last]
    new_binding=b"def bind_build(repository,build,profile,inputs):\n    return DUAL_BUILD_BINDER(repository,build,profile,inputs)\n"
    derived=original.replace(old_profiles,new_profiles,1).replace(old_binding,new_binding,1)
    inverse=derived.replace(new_binding,old_binding,1).replace(new_profiles,old_profiles,1)
    binding.need(inverse==original and binding.read(path)==original,"whole frozen runner source inverse")
    scope=dict(schema="heptatorch.dual-autograd.native44-selection-inverse.v1",
        original=binding.identity(original),derived=binding.identity(derived),complete_original_inverse=True,
        changed_regions=["explicit image profile","complete selected artifact binding"],
        original_native_numerical_Owner_lifecycle_and_population_predicates_unchanged=True)

    def selected_build(repository,build,profile,inputs):
        proof,artifact_inverse,binary=binding.bind_build(repository,build,profile,inputs)
        inputs.read(HERE/"chain44.py")
        inputs.read(path,dict(sha256=ORIGINAL_SHA))
        return proof,dict(artifact_inverse,explicit_native44_scope_adapter=scope),binary

    module=types.ModuleType("dual_autograd_original_native44")
    module.__file__=str(path)
    module.__dict__["DUAL_BUILD_BINDER"]=selected_build
    exec(compile(derived,str(path)+":explicit-dual2154-selection","exec",dont_inherit=True,optimize=0),module.__dict__)
    module.main()


if __name__=="__main__":
    main()
