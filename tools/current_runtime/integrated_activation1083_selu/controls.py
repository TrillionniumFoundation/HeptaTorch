#!/usr/bin/env python3
"""Native SELU ownership, saved input, rollback, release and real OOM gates.

Reference observations and native predicates are separate so the pure reader
reexecutes every numerical, metadata and lifetime predicate without Torch.
"""
import json
import math
from pathlib import Path
import resource
import struct

_state = None
_counters = None

def configure(state, counters):
    global _state, _counters
    _state, _counters = state, counters

def specifications():
    rows = []
    for label, shape, istr, gstr, extent in (
        ("overlap",(33,3),(0,1),(1,33),3),
        ("dense-singleton",(2,1,3),(1,100,2),(1,100,2),6),
        ("empty",(2,0),(1,2),(1,2),4)):
        for mode in ("repeat","release-root-first","release-view-first",
                     "saved-version","output-version","late-error"):
            rows.append(dict(index=len(rows),name=label,shape=list(shape),
                input_strides=list(istr),seed_strides=list(gstr),extent=extent,
                mode=mode,direct=False))
    for label,shape in (("scalar",()),("tail17",(17,)),("empty",(0,))):
        rows.append(dict(index=len(rows),name="direct-"+label,shape=list(shape),
            input_strides=[] if not shape else [1],seed_strides=[] if not shape else [1],
            extent=math.prod(shape),mode="repeat",direct=True))
    for dtype,width in ((1,1),(2,8),(4,8),(5,2),(6,2)):
        rows.append(dict(index=len(rows),name="bounded-dtype-"+str(dtype),dtype=dtype,
                         width=width,mode="dtype"))
    assert len(rows)==26
    return rows

def observe_lifecycle(torch, strict):
    rows=[]
    for spec in specifications():
        if spec["mode"]=="dtype":
            rows.append(dict(spec=spec,expected_status=7))
            continue
        shape=spec["shape"];extent=spec["extent"]
        raw=struct.pack("<f",0.5)*extent
        root=strict.tensor(torch,raw)
        if spec["direct"]:root=root.reshape(shape)
        root.requires_grad_()
        view=root if spec["direct"] else torch.as_strided(
            root,shape,spec["input_strides"],0)
        view.retain_grad()
        seed_extent=extent if spec["direct"] else (
            4 if math.prod(shape)==0 else 1+sum((n-1)*s for n,s in zip(shape,spec["seed_strides"])))
        seed_raw=struct.pack("<f",2.0)*seed_extent
        seed_root=strict.tensor(torch,seed_raw)
        seed=seed_root.reshape(shape) if spec["direct"] else torch.as_strided(
            seed_root,shape,spec["seed_strides"],0)
        target=torch.nn.functional.selu(view)
        saved=target.grad_fn._saved_self
        assert saved.untyped_storage()._cdata==view.untyped_storage()._cdata
        result=dict(spec=spec,source_hex=raw.hex(),seed_root_hex=seed_raw.hex(),
            input_before=strict.snapshot(view),root_before=strict.snapshot(root),
            seed=strict.snapshot(seed),output_before=strict.snapshot(target),
            saved_input=strict.snapshot(saved),saved_input_shares_storage=True,rounds=[])
        if spec["mode"]=="saved-version":
            with torch.no_grad():root.add_(1)
            refusal=None
            try:target.backward(seed,retain_graph=True)
            except RuntimeError as exc:refusal=str(exc)
            assert refusal is not None and root.grad is None and view.grad is None
            result["saved_version_error"]=refusal
            old_target=target
            target=torch.nn.functional.selu(view)
            result["recovery_output"]=strict.snapshot(target)
            refusal_after_refresh=None
            try:old_target.backward(seed,retain_graph=True)
            except RuntimeError as exc:refusal_after_refresh=str(exc)
            assert refusal_after_refresh is not None and root.grad is None and view.grad is None
            result["old_saved_version_error_after_refresh"]=refusal_after_refresh
        elif spec["mode"]=="output-version":
            with torch.no_grad():target.add_(1)
            result["mutated_output"]=strict.snapshot(target)
        first_root=first_retained=None
        for number in range(2 if spec["mode"]=="repeat" else 1):
            target.backward(seed,retain_graph=True)
            result["rounds"].append(dict(round=number+1,
                root_gradient=strict.snapshot(root.grad),retained_gradient=strict.snapshot(view.grad),
                same_root_object=first_root is root.grad,same_retained_object=first_retained is view.grad,
                first_root_after=None if first_root is None else strict.snapshot(first_root),
                first_retained_after=None if first_retained is None else strict.snapshot(first_retained)))
            if first_root is None:first_root=root.grad
            if first_retained is None:first_retained=view.grad
        result.update(input_after=strict.snapshot(view),root_after=strict.snapshot(root),
                      seed_after=strict.snapshot(seed))
        rows.append(result)
    return rows

def execute_lifecycle(state,native,expected,counters):
    ctx,strict,project=state["ctx"],state["strict"],state["project"]
    wire,prod,life,memory,old=(ctx[k] for k in ("wire","prod","life","Memory","old"))
    need=project.need
    check=state["check_result"]
    results=[]
    need([row["spec"] for row in expected]==specifications(),"all26 frozen lifecycle input roles")
    for row in expected:
        spec=row["spec"];index=spec["index"];mode=spec["mode"]
        native.phase="selu-control-%02d-%s-create"%(index,mode)
        first=native.frames+1;baseline=life.counts(native.owner(),memory)
        if mode=="dtype":
            value=prod.create(wire,native,spec["dtype"],(2,),bytes(2*spec["width"]),0)
            before=native.owner()
            native.error([(3,65555,value)],7)
            need(native.owner()==before,"bounded non-F32 refusal rolls back complete Owner")
            strict.release(native,value)
            terminal=life.counts(native.owner(),memory);life.assert_results(baseline,terminal,0)
            results.append(dict(index=index,mode=mode,first_frame=first,last_frame=native.frames,
                                expected_status=7,terminal_counts=terminal))
            continue
        shape=spec["shape"];source=bytes.fromhex(row["source_hex"])
        rootshape=shape if spec["direct"] else (spec["extent"],)
        root=prod.create(wire,native,0,rootshape,source,1)
        root_meta=prod.meta(wire,native,root)
        view=root if spec["direct"] else native.run([old.view_packet(
            wire,root,shape,spec["input_strides"],0)])[0]["value"]
        strict.check_tensor(ctx,native,view,row["input_before"])
        need(native.run([(93,view)])[0]["value"]==1,"actual retained input gradient")
        target=native.run([(3,65555,view)])[0]["value"]
        actual_output=check(state,native,target,row["output_before"],"control-forward",counters,(root_meta,))
        need(actual_output["graph_operation"]==76 and actual_output["graph_parents"][0]!=0
             and actual_output["graph_parents"][1]==0,"one native SELU parent edge")
        seed_raw=bytes.fromhex(row["seed_root_hex"])
        seed_root=prod.create(wire,native,0,shape if spec["direct"] else (len(seed_raw)//4,),seed_raw,0)
        seed=seed_root if spec["direct"] else native.run([old.view_packet(
            wire,seed_root,shape,spec["seed_strides"],0)])[0]["value"]
        seed_meta=prod.meta(wire,native,seed)
        strict.check_tensor(ctx,native,seed,row["seed"])
        root_live=view_live=True
        outputs=[target];publications=[];rounds=[]
        if mode=="release-root-first":
            strict.release(native,root);root_live=False
            native.error([(13,root)],1)
        elif mode=="release-view-first":
            strict.release(native,view);view_live=False
            native.error([(13,view)],1)
        elif mode=="saved-version":
            need(native.run([(95,root,0x3f800000)])[0]["value"]==root,
                 "actual saved-input alias mutation")
            before=native.owner()
            native.error([(29,target,seed)],6)
            need(native.owner()==before and prod.meta(wire,native,root)["version"]==1,
                 "saved-version refusal rolls back all gradient, cache and ownership bytes")
            target=native.run([(3,65555,view)])[0]["value"];outputs.append(target)
            check(state,native,target,row["recovery_output"],"saved-refusal-recovery-forward",counters)
            need(bool(row["old_saved_version_error_after_refresh"]),
                 "actual Torch old SavedTensor still rejects after same-view new forward")
            before=native.owner()
            native.error([(29,outputs[0],seed)],6)
            need(native.owner()==before,
                 "refreshed parent history preserves old SavedTensor refusal and complete Owner rollback")
        elif mode=="output-version":
            need(native.run([(95,target,0x3f800000)])[0]["value"]==target,
                 "actual output mutation allowed because SELU saves only the input")
            check(state,native,target,row["mutated_output"],"mutated-output",counters)
        elif mode=="late-error":
            for packet in ([(3,65555,view),(13,0)],[(29,target,seed),(13,0)]):
                before=native.owner()
                native.error(packet,1)
                need(native.owner()==before,"late packet error rolls back the complete allocated forward or backward")
        first_root_handle=first_retained_handle=None
        first_root_meta=first_retained_meta=None
        for round_row in row["rounds"]:
            native.phase="selu-control-%02d-%s-round%d"%(index,mode,round_row["round"])
            need(native.run([(29,target,seed)])[0]["value"]==1,"actual lifecycle backward and recovery")
            actual_round=dict(round=round_row["round"])
            if root_live:
                raw_gradient=native.run([(11,root)])[0]
                need(raw_gradient["value"]==spec["extent"],"entire lifecycle root cotangent")
                state["compare"](raw_gradient["payload"],
                    bytes.fromhex(round_row["root_gradient"]["logical_hex"]),"control-root-gradient",counters)
                handle=native.run([(91,root)])[0]["value"];publications.append(handle)
                result=check(state,native,handle,round_row["root_gradient"],"control-root",counters,(root_meta,seed_meta))
                actual_round["root_gradient"]=result
                if first_root_handle is None:first_root_handle,first_root_meta=handle,result["metadata"]
                else:
                    need(round_row["same_root_object"] and handle==first_root_handle
                         and all(result["metadata"][k]==first_root_meta[k] for k in ("storage_id","version_id")),
                         "second backward mutates the same real leaf gradient Storage and Version")
                    check(state,native,first_root_handle,round_row["first_root_after"],"first-root-alias",counters)
            if view_live:
                handle=native.run([(91,view)])[0]["value"];publications.append(handle)
                result=check(state,native,handle,round_row["retained_gradient"],"control-retained",counters,(root_meta,seed_meta))
                actual_round["retained_gradient"]=result
                if first_retained_handle is None:first_retained_handle,first_retained_meta=handle,result["metadata"]
                else:
                    need((handle==first_retained_handle)==round_row["same_retained_object"],
                         "retained-gradient public handle follows the actual Torch object lifetime")
                    check(state,native,first_retained_handle,round_row["first_retained_after"],
                          "first-retained-alias",counters)
            rounds.append(actual_round)
        if root_live:strict.check_tensor(ctx,native,root,row["root_after"])
        if view_live:strict.check_tensor(ctx,native,view,row["input_after"])
        strict.check_tensor(ctx,native,seed,row["seed_after"])
        need(row["saved_input_shares_storage"] and row["saved_input"]==row["input_before"],
             "the real reference SavedTensor preserves complete input layout, bytes and Version")
        if spec["direct"]:
            need(len(row["rounds"])==2 and [r["root_gradient"]["version"] for r in row["rounds"]]==[0,1],
                 "single-contribution direct-leaf first and repeated accumulation Versions")
            before=native.owner()
            native.error([(41,first_root_handle),(41,first_root_handle)],1)
            need(native.owner()==before,"duplicate publication release is one rejected atomic transaction")
            check(state,native,first_root_handle,row["rounds"][-1]["root_gradient"],
                  "root-alias-after-duplicate-release-refusal",counters)
        releases=publications+outputs+[seed]
        if seed_root!=seed:releases.append(seed_root)
        if view_live and view!=root:releases.append(view)
        if root_live:releases.append(root)
        strict.release(native,*dict.fromkeys(releases))
        native.error([(3,65555,view)],1)
        terminal=life.counts(native.owner(),memory);life.assert_results(baseline,terminal,0)
        results.append(dict(index=index,mode=mode,first_frame=first,last_frame=native.frames,
                            rounds=rounds,terminal_counts=terminal))
    need(len(results)==26,"all26 actual lifetime and bounded dtype cases")
    return results

def lifecycle(torch,native,ctx,output):
    strict=_state["strict"]
    expected=observe_lifecycle(torch,strict)
    strict.dump(output/"lifecycle-reference.json",expected)
    actual=execute_lifecycle(_state,native,expected,_counters)
    strict.dump(output/"lifecycle.json",actual)
    return actual

def resource_reference(torch,strict):
    shape,strides,extent=(64,128),(256,1),16256
    source=struct.pack("<f",0.5)*extent
    root=strict.tensor(torch,source).requires_grad_()
    view=torch.as_strided(root,shape,strides,0)
    target=torch.nn.functional.selu(view)
    seed_raw=struct.pack("<f",1.0)*math.prod(shape)
    seed=strict.tensor(torch,seed_raw).reshape(shape)
    target.backward(seed)
    return dict(shape=list(shape),strides=list(strides),extent=extent,source_hex=source.hex(),
        forward=strict.snapshot(target),seed_raw_hex=seed_raw.hex(),seed=strict.snapshot(seed),
        root_gradient=strict.snapshot(root.grad),input=strict.snapshot(view))

def resource_create(state,native,expected):
    ctx=state["ctx"];wire,prod,life,memory,old=(ctx[k] for k in ("wire","prod","life","Memory","old"))
    baseline=life.counts(native.owner(),memory)
    native.phase="selu-forward-resource-create"
    root=prod.create(wire,native,0,(expected["extent"],),bytes.fromhex(expected["source_hex"]),1)
    view=native.run([old.view_packet(wire,root,expected["shape"],expected["strides"],0)])[0]["value"]
    return root,view,baseline

def resource_pressure(state,native,packet,expected_attempt=None):
    wire=state["ctx"]["wire"];need=state["project"].need
    held=[];refusal=None;native.phase="selu-forward-resource-pressure"
    for attempt in range(1,129):
        before=native.owner()
        status,records=wire.parse(native.exchange(packet))
        if status:
            need(status==3 and records==[] and native.owner()==before,
                 "real OOM status3 returns no records and restores the complete Owner")
            refusal=dict(attempt=attempt,frame=native.frames,status=status);break
        need(len(records)==1 and records[0]["opcode"]==3,"actual successful pressure allocation")
        held.append(records[0]["value"])
    need(refusal is not None and (expected_attempt is None or refusal["attempt"]==expected_attempt),
         "bounded physical pressure reaches the exact recorded native allocation refusal")
    return held,refusal

def resource_recover(state,native,expected,root,view,baseline,held,counters):
    ctx,strict,project=state["ctx"],state["strict"],state["project"]
    wire,prod,life,memory=(ctx[k] for k in ("wire","prod","life","Memory"))
    native.phase="selu-forward-resource-recovery"
    target=native.run([(3,65555,view)])[0]["value"]
    state["check_result"](state,native,target,expected["forward"],"resource-forward",counters)
    seed=prod.create(wire,native,0,expected["shape"],bytes.fromhex(expected["seed_raw_hex"]),0)
    strict.check_tensor(ctx,native,seed,expected["seed"])
    project.need(native.run([(29,target,seed)])[0]["value"]==1,"backward after real allocation refusal")
    actual=native.run([(11,root)])[0]
    project.need(actual["value"]==expected["extent"],"complete OOM recovery root cotangent")
    state["compare"](actual["payload"],bytes.fromhex(expected["root_gradient"]["logical_hex"]),
                     "resource-root-gradient",counters)
    grad=native.run([(91,root)])[0]["value"]
    state["check_result"](state,native,grad,expected["root_gradient"],"resource-root-metadata",counters)
    strict.check_tensor(ctx,native,view,expected["input"])
    native.phase="selu-forward-resource-release"
    strict.release(native,*held,grad,target,seed,view,root)
    terminal=life.counts(native.owner(),memory);life.assert_results(baseline,terminal,0)
    return terminal

def forward_resource(torch,native,ctx,output):
    state=_state;strict=state["strict"];need=state["project"].need
    expected=resource_reference(torch,strict);strict.dump(output/"resource-reference.json",expected)
    root,view,baseline=resource_create(state,native,expected)
    packet=ctx["wire"].packet([(3,65555,view)])
    before_limits=Path("/proc/%d/limits"%native.pid).read_bytes()
    before_status=Path("/proc/%d/status"%native.pid).read_bytes()
    (output/"resource-limits-before.txt").write_bytes(before_limits)
    (output/"resource-status-before.txt").write_bytes(before_status)
    original_limit=resource.prlimit(native.pid,resource.RLIMIT_AS)
    restricted=strict.vm_size(native.pid)+65536
    try:
        resource.prlimit(native.pid,resource.RLIMIT_AS,(restricted,original_limit[1]))
        (output/"resource-limits-restricted.txt").write_bytes(Path("/proc/%d/limits"%native.pid).read_bytes())
        held,refusal=resource_pressure(state,native,packet)
    finally:resource.prlimit(native.pid,resource.RLIMIT_AS,original_limit)
    after_limits=Path("/proc/%d/limits"%native.pid).read_bytes()
    (output/"resource-limits-after.txt").write_bytes(after_limits)
    need(after_limits==before_limits,"actual native address-space limit restored exactly")
    terminal=resource_recover(state,native,expected,root,view,baseline,held,_counters)
    result=dict(**refusal,request_sha256=strict.sha(packet),native_limit_bytes=restricted,
        successful_pressure_allocations=len(held),recovery_forward_succeeded=True,
        recovery_backward_succeeded=True,terminal_counts=terminal)
    strict.dump(output/"resource.json",result)
    return result

def replay_resource(state,native,expected,result,counters):
    root,view,baseline=resource_create(state,native,expected)
    packet=state["ctx"]["wire"].packet([(3,65555,view)])
    held,refusal=resource_pressure(state,native,packet,result["attempt"])
    terminal=resource_recover(state,native,expected,root,view,baseline,held,counters)
    state["project"].need(all(result[k]==v for k,v in refusal.items())
        and result["request_sha256"]==state["strict"].sha(packet)
        and result["successful_pressure_allocations"]==len(held)
        and result["recovery_forward_succeeded"] is True
        and result["recovery_backward_succeeded"] is True
        and result["terminal_counts"]==terminal,"all original OOM, recovery and cleanup results")
