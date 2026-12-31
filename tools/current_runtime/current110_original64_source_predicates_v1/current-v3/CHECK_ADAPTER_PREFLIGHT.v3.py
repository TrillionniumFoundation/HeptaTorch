#!/usr/bin/env python3
import hashlib,json,pathlib,resource,signal,sys,time,types
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
signal.signal(signal.SIGALRM,lambda *args:(_ for _ in ()).throw(TimeoutError("selfcheck wall15")))
signal.alarm(15)
started=time.monotonic_ns()
root=pathlib.Path(__file__).parent
p=root/"CHECK_CURRENT64_ORIGINAL_SOURCE_GATES.v3.py"
raw=p.read_bytes()
assert len(raw)==48582 and hashlib.sha256(raw).hexdigest()=="cf23441e0aa4ded43ea7093165988fc37cb432190d38ec4bc4b53e6f517951f4"
G=types.ModuleType("current64_exact_builder_adapter_selfcheck");G.__file__=str(p)
exec(compile(raw,str(p),"exec"),G.__dict__)
controls={name:G.whole(root/"controls"/name,pin) for name,pin in G.CONTROL_PINS.items()}
B=G.module(controls["ACTIVE_BUILDER.py"],"current64_selfcheck_active",root/"controls/ACTIVE_BUILDER.py")
positive=G.builder_relations(controls,B,root/"controls")
assert len(positive["relations"])==2
reject=[]
for label,name,a,b in (
    ("active_changed_limit","ACTIVE_BUILDER.py",b'"objects": 64',b'"objects": 65'),
    ("source_changed_linker","SOURCE_BUILDER.py",b"63ccc847",b"63ccc846"),
    ("owner_replacement_missing","ACTIVE_BUILDER.py",G.NEW_OWNER["sha256"].encode(),G.OLD_OWNER["sha256"].encode())):
    assert controls[name].count(a)==1
    bad=dict(controls);bad[name]=bad[name].replace(a,b,1)
    try:G.builder_relations(bad,B,root/"controls")
    except AssertionError as e:reject.append(dict(name=label,rejected=True,reason=str(e)))
    else:raise AssertionError("source inverse mutation accepted")
D=G.module(controls["SSA_DECLARATION_UNIQUENESS.py"],"original_declarations",root/"controls/SSA_DECLARATION_UNIQUENESS.py")
C=G.module(controls["CFG_EQUIVALENCE.py"],"original_cfg",root/"controls/CFG_EQUIVALENCE.py")
decl=D.negative_controls()
cfg=C.negative_controls(G.document(controls["SPEC.original.json"]))
assert decl["negative_controls"]==5 and decl["positive_controls"]==3 and cfg["count"]==5 and len(cfg["independent_CFG_controls"])==2
report=dict(schema="heptatorch.current64.prelaunch-exact-adapter-selfcheck.v1",
 status="PASS_TWO_COMPLETE_BUILDER_INVERSES_AND_ORIGINAL_REFUSALS",
 controller=G.pin(raw),controls={n:G.pin(b) for n,b in controls.items()},
 complete_builder_relation=positive,builder_inverse_refusals=reject,
 original_declaration_controls=decl,original_CFG_controls=cfg,
 actual_source_only_component_started=False,full_CURRENT64_checked=False,
 SOURCE_executed=False,native_executed=False,Core_gate_grant_issued=False,
 limits=dict(CPU_seconds=10,wall_seconds=15,address_space_bytes=268435456),
 aggregate_cgroup_qualified=False,elapsed_ns=time.monotonic_ns()-started)
out=root/"LOCAL_PREFLIGHT_V3.json"
with out.open("xb") as f:f.write(G.canonical(report))
saved=out.read_bytes();assert G.document(saved)==report
print(json.dumps(dict(status=report["status"],report=G.pin(saved),elapsed_ns=report["elapsed_ns"],
 actual_source_only_component_started=False,SOURCE_executed=False),sort_keys=True))
