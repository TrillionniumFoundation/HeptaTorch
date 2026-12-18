import ast,hashlib,json,runpy,sys,time,traceback,types
from pathlib import Path
H=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
report=dict(schema="heptatorch.fma3395.int64.local-source-preflight.v2",status="FAIL",native_executed=False,Torch_executed=False,full_candidate_source_admitted=False)
started=time.monotonic()
try:
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"isolated source check")
 lock_raw=(H/"source-lock.json").read_bytes();lock=json.loads(lock_raw)
 for n,want in lock["files"].items():
  raw=(H/n).read_bytes();need(pin(raw)==want,"whole immutable source "+n)
  if n.endswith(".py"):compile(raw,str(H/n),"exec",dont_inherit=True,optimize=0)
 inverse=json.loads((H/"compose-scope-inverse.json").read_bytes())
 old_source=(H/"basis-compose-v1.py").read_bytes();new_source=(H/"compose.py").read_bytes()
 need(pin(old_source)==inverse["original"] and pin(new_source)==inverse["derived"],"two complete composer versions")
 fixed=old_source.decode()
 for edit in inverse["edits"]:
  need(fixed.count(edit["before"])==1,"whole scope edit unique");fixed=fixed.replace(edit["before"],edit["after"],1)
 need(fixed.encode()==new_source,"entire scope forward")
 for edit in reversed(inverse["edits"]):
  need(fixed.count(edit["after"])==1,"whole scope inverse unique");fixed=fixed.replace(edit["after"],edit["before"],1)
 need(fixed.encode()==old_source,"entire scope inverse")
 loaded=runpy.run_path(str(H/"compose.py"),run_name="current_int64_source_preflight")
 G=loaded["module"](H/"graft.py","test_int64_full_graft")
 previous,replacement=G.bodies()
 tree=ast.parse((H/"compose.py").read_bytes())
 need("functions" in G.__dict__,"complete graft parser")
 captured=json.loads((H/"captured-current170.json").read_bytes())
 before={n:b.encode() for n,b in captured["bodies"].items()};after=dict(before)
 before[G.NAME]=previous;after[G.NAME]=replacement
 scope,section,helper_proof=loaded["original_kernel_helpers"]()
 scope.update(HERE=H,old=before,current=after)
 exec(compile(section,"whole-kernel-section","exec",dont_inherit=True,optimize=0),scope)
 reader_pins={n:pin(after[n]) for n in sorted(scope["reader_closure"])}
 boundary=loaded["module"](H/"boundary_domain.py","test_int64_original_boundary")
 partition=loaded["module"](H/"fe_partition.py","test_int64_original_partition")
 proof=boundary.prove(after,before,partition,reader_pins)
 need(proof["cases"]==14 and proof["leaves"]==22,"complete original boundary census")
 raw=(H/"compose.py").read_text()
 start=raw.index(" target=G.NAME;body=after[target];controls=[]\n")
 end=raw.index(" static_controls=[]\n",start)
 import textwrap
 block=textwrap.dedent(raw[start:end])
 control_scope=dict(G=G,after=after,before=before,partition=partition,reader_pins=reader_pins,boundary=boundary,need=need,pin=pin)
 exec(compile(block,"whole-original-six-controls","exec",dont_inherit=True,optimize=0),control_scope)
 need(len(control_scope["controls"])==6,"all original controls executed")
 for n,want in lock["files"].items():need(pin((H/n).read_bytes())==want,"all source bytes unchanged "+n)
 need((H/"source-lock.json").read_bytes()==lock_raw,"lock unchanged")
 report.update(status="PASS_FROZEN_SOURCE_AND_CAPTURED170_KERNEL_BOUNDARY_ONLY",files=lock["files"],whole_graft_region_inverse=True,
  complete_kernel_proof=helper_proof,captured171_body_input=pin((H/"captured-current170.json").read_bytes()),
  original_capture=captured["original_capture"],whole_kernel=pin(scope["kernel"]),admission_closure=len(scope["actual_closure"]),
  no_allocation_before_both_full_kernel_admissions=True,dominators=sorted(scope["dom"]["allocate"]),
  full_unsigned_boundary=proof,behavior_controls=control_scope["controls"],whole_behavior_controller_section=pin(block.encode()),
  all_complete_inputs_unchanged=True,whole_physical_parent_reexecution_pending=True,
  target_body_scope="Full fixed r150 original/replacement bodies; actual current3395 target membership remains the H source gate obligation.")
except BaseException:report["error"]=traceback.format_exc()
report["elapsed_seconds"]=time.monotonic()-started
(H/"local-source-preflight.json").write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
print(json.dumps({k:report[k] for k in ("status","elapsed_seconds","error") if k in report},sort_keys=True),flush=True)
raise SystemExit(report["status"].startswith("FAIL"))
