#!/usr/bin/env python3
"""Independent complete92 action counts, whole producer and physical raw custody."""
import stat
from pathlib import Path
import cases,support
PRODUCERS=("support.py","cases.py","snapshot.py","reference.py","recipes.jsonl","model.py","custody.py",
 "collect_exact.py","reference_binding.py","gradient_observer.py","observer223.py","observer224.py","scope.py","gate.py","artifact_adapter.py",
 "build_binding.py","execution_support.py","execution_adapter.py","qualify.py","read_record.py","run.py",
 "frozen/model221.py","frozen/gate221.py","frozen/observer221.py","frozen/artifact_reader.py",
 "frozen/qualify221.py","frozen/read_record221.py","frozen/run221.py","frozen/build_binding_v2.py",
 "frozen/build_binding_v3.py","frozen/artifact_adapter2230.py","frozen/reference_binding2230.py","frozen/build_binding2280.py")
REFERENCE_FILES=("reference-observations.jsonl","reference-report.json","reference-recipes.jsonl")
def producer_inventory():
    return{name:support.identity(support.HERE/name)for name in PRODUCERS}
def file_record(path):
    p=Path(path);before=p.lstat();row=support.identity(p);after=p.lstat()
    fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    support.need(stat.S_ISREG(after.st_mode)and after.st_nlink==1 and fields(before)==fields(after),"whole stable single-link raw file")
    return dict(**row,mode=stat.S_IMODE(after.st_mode),physical_metadata=list(fields(after)))
def planned_snapshots(spec):
    # Only the frozen recipe and original full action schedule define this
    # independent cardinality. Native reports and observed images are not used.
    leaves=cases.leaf_roles(spec)
    names=leaves+[g["role"]for g in spec["views"]]+["seed"]
    if spec["refusal"]!="forward_overflow":names.append("sum")
    live=dict.fromkeys(names,True);binding=dict.fromkeys(leaves,None);epoch=0;total=0
    for action in cases.plan(spec):
        if action["action"]=="backward":
            targets=leaves if action["root"]=="sum"else[cases.leaf_of(spec,action["root"])]
            for leaf in targets:
                if binding[leaf]is None:
                    name=cases.gradient_role(epoch,leaf);binding[leaf]=name;live[name]=True
        elif action["action"]=="clear":
            binding=dict.fromkeys(leaves,None);epoch+=1
        elif action["action"]in("release","release-if-present"):
            live.pop(action["label"],None)
        total+=len(live)
    support.need(not live,"all independently planned visible roles end")
    return total
def expected_counts(rows):
    names=("snapshots","backwards","late_rollbacks","private_leaf_backwards","private_chain_backwards","gradients_created",
        "clears","clear_rollbacks","domain_refusals","format_refusals","legacy_family_refusals","tensors_retired",
        "views_created","create_rollbacks","create_refusals","private_intermediates_retained","private_leaves_retained",
        "chain_holds_reclaimed","adds_created","add_create_rollbacks","add_holds_reclaimed","add_role_refusals")
    total=dict.fromkeys(names,0)
    support.need([r["spec"]for r in rows]==cases.rows(),"entire independent original92 input denominator")
    for row in rows:
        s=row["spec"];yes=s["implementation_domain"]=="supported";views=len(s["views"]);leaves=len(s["leaves"])
        add_present=int(s["refusal"]!="forward_overflow")
        backs=7 if yes else int(s["refusal"]=="late_second_leaf_overflow")
        grads=2*leaves if yes else int(s["refusal"]=="late_second_leaf_overflow")
        expected=dict(snapshots=planned_snapshots(s),backwards=backs,late_rollbacks=backs,
            private_leaf_backwards=int(yes),private_chain_backwards=2*int(yes),gradients_created=grads,
            clears=int(yes),clear_rollbacks=int(yes),domain_refusals=int(not yes),format_refusals=3,legacy_family_refusals=5,
            tensors_retired=views+leaves+add_present+1+grads+int(s["refusal"]=="stale_left"),
            views_created=views,create_rollbacks=views,create_refusals=2+2*int(s["topology"]=="common-tail8"),
            private_intermediates_retained=views if add_present else views-len({s["left"],s["right"]}),
            private_leaves_retained=leaves*add_present,chain_holds_reclaimed=views,
            adds_created=add_present,add_create_rollbacks=add_present,add_holds_reclaimed=add_present,add_role_refusals=3*add_present)
        support.need(sum(e["action"]=="backward"for e in cases.plan(s))==backs,"entire exact original backward action count")
        for name,value in expected.items():total[name]+=value
    support.need(total["backwards"]==452 and total["domain_refusals"]==28 and total["format_refusals"]==276
        and total["legacy_family_refusals"]==460 and total["private_leaf_backwards"]==64
        and total["private_chain_backwards"]==128 and total["clears"]==total["clear_rollbacks"]==64,
        "whole92 supported64/refused28 and all predetermined successful backward events")
    return total
def complete_counts(counts,children,rows):
    support.need(dict(counts)==expected_counts(rows),"all exact independent numerical ownership and rollback counts")
    support.need(len(children)==92 and[x["geometry_index"]for x in children]==list(range(92)),"every complete original92 input")
    support.need(sum(x["final"]["automatic_backward_executed"]for x in children)==64,"all64 actual complete supported Add cases")
    return dict(frames=sum(x["frames"]for x in children),owner_observations=sum(x["owner_observations"]for x in children),
        ordered_events=sum(x["final"]["ordered_events"]for x in children),fields=17*counts["snapshots"])
