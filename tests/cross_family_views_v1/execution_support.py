#!/usr/bin/env python3
"""Independent88 action counts and complete producer/raw file custody."""
import stat
from pathlib import Path
import cases,support
PRODUCERS=("support.py","cases.py","snapshot.py","reference.py","recipes.jsonl","model.py","custody.py",
 "reference_binding.py","gradient_observer.py","observer223.py","scope.py","gate.py","artifact_adapter.py",
 "build_binding.py","execution_support.py","execution_adapter.py","qualify.py","read_record.py","run.py",
 "frozen/model221.py","frozen/gate221.py","frozen/observer221.py","frozen/artifact_reader.py",
 "frozen/qualify221.py","frozen/read_record221.py","frozen/run221.py")
REFERENCE_FILES=("reference-observations.jsonl","reference-report.json","reference-recipes.jsonl")
def producer_inventory():
    return{name:support.identity(support.HERE/name)for name in PRODUCERS}
def file_record(path):
    p=Path(path);before=p.lstat();row=support.identity(p);after=p.lstat()
    fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    support.need(stat.S_ISREG(after.st_mode)and after.st_nlink==1 and fields(before)==fields(after),"whole stable single-link raw file")
    return dict(**row,mode=stat.S_IMODE(after.st_mode),physical_metadata=list(fields(after)))
def expected_counts(rows):
    names=("snapshots","backwards","late_rollbacks","private_leaf_backwards","private_chain_backwards","gradients_created","clears",
        "domain_refusals","format_refusals","tensors_retired","views_created","create_rollbacks","create_refusals",
        "private_intermediates_retained","chain_holds_reclaimed","legacy_family_refusals")
    total=dict.fromkeys(names,0)
    support.need([r["spec"]for r in rows]==cases.rows(),"whole independent original88 input denominator")
    for row in rows:
        s=row["spec"];yes=s["implementation_domain"]=="supported";views=len(s["views"]);plan=cases.plan(s)
        backs=sum(e["action"]=="backward"for e in plan);grads=2 if yes else 0
        add=dict(backwards=backs,late_rollbacks=backs,private_leaf_backwards=(1+int(len(s["roots"])==2))if yes else 0,
            private_chain_backwards=int(yes),gradients_created=grads,clears=int(yes),domain_refusals=int(not yes),
            format_refusals=3,legacy_family_refusals=4,tensors_retired=views+2+grads+int(s["refusal"]=="stale_view_version"),
            views_created=views,create_rollbacks=views,create_refusals=3+2*int(s["topology"]=="alternating8"),
            private_intermediates_retained=views-len(s["roots"]),chain_holds_reclaimed=views)
        for event in row["events"]:
            if not yes and event["label"].startswith("grad"):continue
            total["snapshots"]+=sum(yes or not n.startswith("grad")for n in event["images"])
        for n,value in add.items():total[n]+=value
    support.need(total["domain_refusals"]==8 and total["format_refusals"]==264 and total["legacy_family_refusals"]==352
        and total["backwards"]==500 and total["private_chain_backwards"]==80 and total["create_refusals"]==304
        and total["views_created"]==total["create_rollbacks"]==total["chain_holds_reclaimed"]==352,
        "entire frozen88 scope and all edge/domain/boundary denominators")
    return total
def complete_counts(counts,children,rows):
    support.need(dict(counts)==expected_counts(rows),"all exact independent numerical ownership and rollback counts")
    support.need(len(children)==88 and[x["geometry_index"]for x in children]==list(range(88)),"every complete original88 input")
    support.need(sum(x["final"]["automatic_backward_executed"]for x in children)==80,"all80 actual mixed backward cases")
    return dict(frames=sum(x["frames"]for x in children),owner_observations=sum(x["owner_observations"]for x in children),
        ordered_events=sum(x["final"]["ordered_events"]for x in children),fields=17*counts["snapshots"])
