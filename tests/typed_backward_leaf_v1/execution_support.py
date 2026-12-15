#!/usr/bin/env python3
"""Immutable producer inventories, physical raw file records, and exact136 execution plans."""
import stat
from pathlib import Path
import support
PRODUCERS=("support.py","cases.py","snapshot.py","reference.py","collect.py","recipes.jsonl","model.py","reference_binding.py","observer220.py","gate.py","build_binding.py","execution_support.py","qualify.py","read_record.py","run.py")
REFERENCE_FILES=("reference-observations.jsonl","reference-report.json","reference-recipes.jsonl")
def producer_inventory():return{name:support.identity(support.HERE/name)for name in PRODUCERS}
def file_record(path):
    p=Path(path);before=p.lstat();row=support.identity(p);after=p.lstat()
    fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    support.need(stat.S_ISREG(after.st_mode)and after.st_nlink==1 and fields(before)==fields(after),"complete stable single-link raw file")
    return dict(**row,mode=stat.S_IMODE(after.st_mode),physical_metadata=list(fields(after)))
def expected_counts(rows):
    total=dict(snapshots=0,backwards=0,late_rollbacks=0,private_leaf_backwards=0,gradients_created=0,clears=0,domain_refusals=0,format_refusals=408,tensors_retired=0)
    for row in rows:
        spec=row["spec"];positive=spec["implementation_domain"]=="supported"
        if positive:
            n=3+int(spec["clear_grad"])+int(spec["private_leaf_backward"])
            total["backwards"]+=n;total["late_rollbacks"]+=n
            total["private_leaf_backwards"]+=int(spec["private_leaf_backward"])
            g=1+int(spec["clear_grad"]);total["gradients_created"]+=g
            total["clears"]+=int(spec["clear_grad"]);total["tensors_retired"]+=3+g
            total["snapshots"]+=sum(len(x["images"])for x in row["stages"]+row["release"])
        else:
            total["domain_refusals"]+=1;total["tensors_retired"]+=3
            total["snapshots"]+=sum(sum(n in("base","view","seed")for n in x["images"])
                for x in row["stages"]+row["release"]if not x.get("released","").startswith("grad"))
    support.need(total["backwards"]==total["late_rollbacks"]==460 and total["gradients_created"]==160
                 and total["clears"]==40 and total["private_leaf_backwards"]==60 and total["tensors_retired"]==568
                 and total["domain_refusals"]==16,"whole declared rank5-64 both dtype denominator")
    return total
def complete_counts(counts,children,rows):
    support.need(dict(counts)==expected_counts(rows),"all planned backward, metadata, rollback, release counts")
    support.need(len(children)==136 and [x["geometry_index"]for x in children]==list(range(136)),"every one of136 original rows")
    support.need(sum(x["final"]["automatic_backward_executed"]for x in children)==120,"all120 actual backward children")
    return dict(frames=sum(x["frames"]for x in children),owner_observations=sum(x["owner_observations"]for x in children),
        ordered_events=sum(x["final"]["ordered_events"]for x in children),fields=17*counts["snapshots"])
