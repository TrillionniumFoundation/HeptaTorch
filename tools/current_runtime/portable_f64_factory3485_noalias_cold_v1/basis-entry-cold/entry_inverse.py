"""Exact complete ordered-cold predecessor and entry-consumer source inverse."""
from pathlib import Path

OLD_LOCK={"bytes":2500,"sha256":"89f7ce834da659844c4ea4998d39c5d4a0745a205394bac4cedc75d87cd624dd"}
CHANGED={"custody.py","derivation.py","build.py","binding.py","custody-inverse.json","producer-inverses.json"}


def verify(K,directory):
    directory=Path(directory)
    basis=directory/"basis-ordered-cold"
    raw=K.read(basis/"inputs.json",OLD_LOCK,0o644)[0]
    lock=K.parse_json(raw)
    K.need(set(K.census(basis))==set(lock["files"])|{"inputs.json"},"all fifteen original ordered cold files")
    original={}
    for name,pin in lock["files"].items():
        original[name]=K.read(basis/name,pin,0o644)[0]
    D=K.load(basis/"derivation.py","entry3485_complete_original_ordered_derivation")
    previous=D.verify_outer(K,basis)
    T=D.basis().basis()
    proof=K.parse_json(K.read(directory/"entry-consumer-inverse.json",mode=0o644)[0])
    K.need(set(proof)=={"schema","files","historical_execution_transferred"} and proof["schema"]=="heptatorch.entry3485.complete-ordered-cold-source-inverse.v1" and proof["historical_execution_transferred"] is False,"explicit complete source-only inverse")
    K.need(set(proof["files"])==CHANGED,"all six changed original cold inputs")
    for name in sorted(CHANGED):
        row=proof["files"][name]
        K.need(set(row)=={"inverse","changed_functions","unchanged_functions"},"complete inverse and retained-function record")
        after=K.read(directory/name,mode=0o644)[0]
        inverse=row["inverse"]
        recovered=after
        for stage in reversed(inverse["stages"]):
            before,derived=stage["before"].encode(),stage["after"].encode()
            K.need(type(stage["count"]) is int and stage["count"]>0 and len(stage["output_positions"])==stage["count"],"exact changed source population")
            positions=stage["output_positions"]
            K.need(all(type(p) is int and p>=0 for p in positions) and positions==sorted(set(positions)),"exact ordered source offsets")
            for at in reversed(positions):
                K.need(recovered[at:at+len(derived)]==derived,"whole original source edit at fixed output offset")
                recovered=recovered[:at]+before+recovered[at+len(derived):]
        K.need(recovered==original[name],"entire fixed ordered-cold predecessor restored")
        forward,recomputed=T.transform(original[name],[(s["before"],s["after"],s["count"]) for s in inverse["stages"]])
        K.need(forward==after and K.same(recomputed,inverse),"all forward and inverse positions independently reproduced")
        if name.endswith(".py"):
            a,b=T.definitions(original[name]),T.definitions(after)
            K.need(set(a)==set(b),"every original complete function preserved")
            changed=sorted(n for n in a if a[n]!=b[n])
            K.need(row["changed_functions"]==changed and row["unchanged_functions"]==sorted(set(a)-set(changed)),"exact complete changed and unchanged function sets")
        else:
            K.need(row["changed_functions"]==[] and row["unchanged_functions"]==[],"JSON source inputs have no function claims")
    for name in set(lock["files"])-CHANGED:
        K.need(K.read(directory/name,lock["files"][name],0o644)[0]==original[name],"all other original ordered cold input bytes unchanged")
    return dict(complete_original_ordered_source_inverses=previous,complete_entry_consumer_inverse=proof,historical_execution_transferred=False)
