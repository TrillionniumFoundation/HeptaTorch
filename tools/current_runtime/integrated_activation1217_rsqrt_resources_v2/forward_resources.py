#!/usr/bin/env python3
"""Rsqrt forward pressure with two fixed recovery seed layouts; original lifecycle routines are outside this supplement."""
import math
from pathlib import Path
import resource
import struct

_state = None
_counters = None


def configure(state, counters):
    global _state, _counters
    _state, _counters = state, counters


def resource_reference(torch,strict,seed_layout):
    shape,strides,extent=(64,128),(256,1),16256
    source=struct.pack("<f",0.5)*extent
    root=strict.tensor(torch,source).requires_grad_()
    view=torch.as_strided(root,shape,strides,0)
    target=torch.rsqrt(view)
    output_shape=shape
    seed_raw=struct.pack("<f",1.0)*math.prod(output_shape)
    assert seed_layout in ("C","F"),"two fixed Rsqrt seed layouts"
    seed_strides=(shape[1],1) if seed_layout=="C" else (1,shape[0])
    seed=torch.as_strided(strict.tensor(torch,seed_raw),output_shape,seed_strides,0)
    target.backward(seed)
    return dict(seed_layout=seed_layout,shape=list(shape),output_shape=list(output_shape),strides=list(strides),extent=extent,source_hex=source.hex(),
        forward=strict.snapshot(target),seed_raw_hex=seed_raw.hex(),seed_strides=list(seed_strides),seed=strict.snapshot(seed),
        root_gradient=strict.snapshot(root.grad),input=strict.snapshot(view))

def resource_create(state,native,expected):
    ctx=state["ctx"];wire,prod,life,memory,old=(ctx[k] for k in ("wire","prod","life","Memory","old"))
    baseline=life.counts(native.owner(),memory)
    native.phase="rsqrt-preserve-forward-resource-create"
    root=prod.create(wire,native,0,(expected["extent"],),bytes.fromhex(expected["source_hex"]),1)
    view=native.run([old.view_packet(wire,root,expected["shape"],expected["strides"],0)])[0]["value"]
    return root,view,baseline

def resource_pressure(state,native,packet,expected_attempt=None):
    wire=state["ctx"]["wire"];need=state["project"].need
    held=[];refusal=None;native.phase="rsqrt-preserve-forward-resource-pressure"
    for attempt in range(1,129):
        before=native.owner()
        status,records=wire.parse(native.exchange(packet))
        if status:
            need(status==3 and records==[] and native.owner()==before,
                 "real OOM status3 returns no records and restores the complete Owner")
            refusal=dict(attempt=attempt,frame=native.frames,status=status);break
        need(len(records)==1 and records[0]["opcode"]==3,"actual successful pressure allocation")
        held.append(records[0]["value"])
    need(bool(held) and refusal is not None and (expected_attempt is None or refusal["attempt"]==expected_attempt),
         "bounded physical pressure reaches the exact recorded native allocation refusal")
    return held,refusal

def resource_recover(state,native,expected,root,view,baseline,held,counters):
    ctx,strict,project=state["ctx"],state["strict"],state["project"]
    wire,prod,life,memory=(ctx[k] for k in ("wire","prod","life","Memory"))
    native.phase="rsqrt-preserve-forward-resource-recovery"
    target=native.run([state["gate"].command(view)])[0]["value"]
    state["check_result"](state,native,target,expected["forward"],"resource-forward",counters)
    seed_root=prod.create(wire,native,0,[math.prod(expected["output_shape"])],bytes.fromhex(expected["seed_raw_hex"]),0)
    seed=native.run([ctx["old"].view_packet(wire,seed_root,expected["output_shape"],expected["seed_strides"],0)])[0]["value"]
    strict.check_tensor(ctx,native,seed,expected["seed"])
    project.need(native.run([(29,target,seed)])[0]["value"]==1,"backward after real allocation refusal")
    actual=native.run([(11,root)])[0]
    project.need(actual["value"]==expected["extent"],"complete OOM recovery root cotangent")
    state["compare"](actual["payload"],bytes.fromhex(expected["root_gradient"]["logical_hex"]),
                     "resource-root-gradient",counters)
    grad=native.run([(91,root)])[0]["value"]
    state["check_result"](state,native,grad,expected["root_gradient"],"resource-root-metadata",counters)
    strict.check_tensor(ctx,native,view,expected["input"])
    native.phase="rsqrt-preserve-forward-resource-release"
    strict.release(native,*held,grad,target,seed,seed_root,view,root)
    terminal=life.counts(native.owner(),memory);life.assert_results(baseline,terminal,0)
    return terminal

def forward_resource(torch,native,ctx,output,seed_layout):
    state=_state;strict=state["strict"];need=state["project"].need
    expected=resource_reference(torch,strict,seed_layout);strict.dump(output/"resource-reference.json",expected)
    root,view,baseline=resource_create(state,native,expected)
    packet=ctx["wire"].packet([state["gate"].command(view)])
    before_limits=Path("/proc/%d/limits"%native.pid).read_bytes()
    before_status=Path("/proc/%d/status"%native.pid).read_bytes()
    (output/"resource-limits-before.txt").write_bytes(before_limits)
    (output/"resource-status-before.txt").write_bytes(before_status)
    original_limit=resource.prlimit(native.pid,resource.RLIMIT_AS)
    restricted=state["resource_capacity"].capture(native,output,"resource",before_limits,before_status,original_limit)["native_limit_bytes"]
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
        successful_pressure_allocations=len(held),seed_layout=seed_layout,recovery_forward_succeeded=True,
        recovery_backward_succeeded=True,terminal_counts=terminal)
    strict.dump(output/"resource.json",result)
    return result

def replay_resource(state,native,expected,result,counters):
    root,view,baseline=resource_create(state,native,expected)
    packet=state["ctx"]["wire"].packet([state["gate"].command(view)])
    held,refusal=resource_pressure(state,native,packet,result["attempt"])
    terminal=resource_recover(state,native,expected,root,view,baseline,held,counters)
    state["project"].need(all(result[k]==v for k,v in refusal.items())
        and result["request_sha256"]==state["strict"].sha(packet)
        and result["successful_pressure_allocations"]==len(held)
        and result["recovery_forward_succeeded"] is True
        and result["recovery_backward_succeeded"] is True
        and result["terminal_counts"]==terminal,"all original OOM, recovery and cleanup results")
