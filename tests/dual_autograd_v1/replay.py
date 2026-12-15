#!/usr/bin/env python3
"""Replay the original complete218 raw gate on the fixed dual2154 capture."""
from pathlib import Path
import json,sys,types
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE))
import binding

ORIGINAL="tests/typed_chain2077_recovery_v1/replay_current.py"
ORIGINAL_SHA="6b8ee4ce73ffb60601c68ed4910cc277027b9dfce47e797e122eca57c0d806f6"
EDITS=(
    (b'choices=("recovered2077","layout2096")',b'choices=("dual2154",)'),
    (b"binding['objects']==38 and binding['artifacts']==120",b"binding['objects']==39 and binding['artifacts']==123"),
    (b'objects=38,artifacts=120,complete_current_build=build_proof',b'objects=39,artifacts=123,complete_current_build=build_proof'),
    (b'coordinator=archive.load_module("typed_chain2077_current_coordinator",HERE/"run.py")',b'coordinator=DUAL_COORDINATOR'),
)


def main():
    path=ROOT/ORIGINAL;original=binding.read(path)
    binding.need(binding.identity(original)["sha256"]==ORIGINAL_SHA,"whole frozen current replay coordinator")
    derived=original
    for before,after in EDITS:
        binding.need(derived.count(before)==1,"one complete explicit scope edit")
        derived=derived.replace(before,after,1)
    inverse=derived
    for before,after in reversed(EDITS):
        binding.need(inverse.count(after)==1,"one complete explicit scope inverse")
        inverse=inverse.replace(after,before,1)
    binding.need(inverse==original and binding.read(path)==original,"complete frozen replay coordinator inverse")
    scope=dict(schema="heptatorch.dual-autograd.replay-coordinator-inverse.v1",
        original=binding.identity(original),derived=binding.identity(derived),complete_original_inverse=True,
        edits=[dict(before=a.decode(),after=b.decode(),count=1)for a,b in EDITS],
        original_numeric_Owner_lifetime_raw_capture_and_population_predicates_unchanged=True)
    coordinator=types.ModuleType("fixed_dual2154_replay_coordinator")
    coordinator.PROFILES=binding.PROFILES

    def selected_build(repository,build,profile,inputs):
        proof,artifact_inverse,binary=binding.bind_build(repository,build,profile,inputs)
        inputs.read(HERE/"replay.py")
        inputs.read(path,dict(sha256=ORIGINAL_SHA))
        return proof,dict(artifact_inverse,dual_replay_selection_inverse=scope),binary

    def dump(destination,value):
        with destination.open("x",encoding="utf-8")as stream:
            stream.write(json.dumps(value,sort_keys=True,indent=2)+"\n")

    coordinator.bind_build=selected_build;coordinator.dump=dump
    module=types.ModuleType("original_current_replay_with_dual_selection")
    module.__file__=str(path);module.__dict__["DUAL_COORDINATOR"]=coordinator
    exec(compile(derived,str(path)+":explicit-dual2154-selection","exec",dont_inherit=True,optimize=0),module.__dict__)
    module.main()


if __name__=="__main__":main()
