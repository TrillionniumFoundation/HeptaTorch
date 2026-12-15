#!/usr/bin/env python3
"""Exact148 plans, complete producers and every raw physical evidence identity."""
import stat
from pathlib import Path
import support,cases
PRODUCERS=("support.py","cases.py","snapshot.py","reference.py","collect.py","recipes.jsonl","model.py","reference_binding.py","gradient_observer.py","observer221.py","gate.py","build_binding.py","execution_support.py","qualify.py","read_record.py","run.py","validate_reference.py")
REFERENCE_FILES=("reference-observations.jsonl","reference-report.json","reference-recipes.jsonl")
def producer_inventory():return{name:support.identity(support.HERE/name)for name in PRODUCERS}
def file_record(path):
    p=Path(path);before=p.lstat();row=support.identity(p);after=p.lstat()
    fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    support.need(stat.S_ISREG(after.st_mode)and after.st_nlink==1 and fields(before)==fields(after),"whole stable single-link raw file")
    return dict(**row,mode=stat.S_IMODE(after.st_mode),physical_metadata=list(fields(after)))
def expected_counts(rows):
    names=("snapshots","backwards","late_rollbacks","private_leaf_backwards","private_chain_backwards","gradients_created","clears","domain_refusals","format_refusals","tensors_retired","views_created","create_rollbacks","create_refusals","private_intermediates_retained","chain_holds_reclaimed")
    total=dict.fromkeys(names,0)
    support.need([r["spec"]for r in rows]==cases.rows(),"whole independent148 input denominator")
    for row in rows:
        s=row["spec"];yes=s["implementation_domain"]=="supported";depth=len(s["views"])
        b=5+int(s["clear_grad"])if yes else 0;g=1+int(s["clear_grad"])if yes else 0
        add=dict(backwards=b,late_rollbacks=b,private_leaf_backwards=(1+int(s["base_first"]))if yes else 0,
            private_chain_backwards=int(yes),gradients_created=g,clears=int(yes and s["clear_grad"]),
            domain_refusals=int(not yes),format_refusals=3,tensors_retired=depth+2+g+int(s["refusal"]=="stale_view_version"),
            views_created=depth,create_rollbacks=depth,create_refusals=3+int(depth==64),
            private_intermediates_retained=depth-1,chain_holds_reclaimed=depth)
        for event in row["events"]:
            if not yes and event["label"].startswith("grad"):continue
            total["snapshots"]+=sum(yes or not n.startswith("grad")for n in event["images"])
        for n,v in add.items():total[n]+=v
    support.need(total["domain_refusals"]==16 and total["format_refusals"]==444
        and total["private_chain_backwards"]==132 and total["views_created"]==total["create_rollbacks"]==total["chain_holds_reclaimed"],"whole fixed148 scope and per-edge denominators")
    return total
def complete_counts(counts,children,rows):
    support.need(dict(counts)==expected_counts(rows),"all exact backward, metadata, ownership and rollback counts")
    support.need(len(children)==148 and[x["geometry_index"]for x in children]==list(range(148)),"every complete148 input")
    support.need(sum(x["final"]["automatic_backward_executed"]for x in children)==132,"all132 real multilevel backwards")
    return dict(frames=sum(x["frames"]for x in children),owner_observations=sum(x["owner_observations"]for x in children),
        ordered_events=sum(x["final"]["ordered_events"]for x in children),fields=17*counts["snapshots"])
