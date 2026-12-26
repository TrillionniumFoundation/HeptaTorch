import sys,json,pathlib,hashlib
q=json.loads(sys.stdin.buffer.read());out=pathlib.Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 f=pathlib.Path(p["path"]);assert f.is_file() and not f.is_symlink()
 b=f.read_bytes();assert pin(b)=={k:p[k] for k in ("bytes","sha256")}
 return json.loads(b)
def write(name,v):
 b=(json.dumps(v,sort_keys=True,indent=2)+"\n").encode();p=out/name
 with p.open("xb") as f:f.write(b)
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
a,r,b,p=(read(q[k]) for k in ("native","reference","baseline","proposal"))
assert a["status"]=="COMPLETE_ACTUAL_DIAGNOSIS" and r["status"]=="PASS_COMPLETE_FIXED_REFERENCE_OBSERVATION"
assert len(a["events"])==len(r["events"])==len(b["events"])==12
assert a["client14"]==p["after"] and a["native"]==p["native"] and a["source"]==p["source"]
assert not r["native_executed"] and not r["original_upstream_methods_executed"]
rows=[];removed=("before","after","frame_start","frame_end")
for before,native,reference in zip(b["events"],a["events"],r["events"]):
 assert before["label"]==native["label"]==reference["label"]
 assert all(k in native and k in before for k in removed)
 observed={k:v for k,v in native.items() if k not in removed}
 prior={k:v for k,v in before.items() if k not in removed}
 equal=observed==reference
 fields=sorted(k for k in set(observed)|set(reference) if observed.get(k)!=reference.get(k) or (k in observed)!=(k in reference))
 assert before["constructor_status"]=="EXCEPTION"
 if native["mode"] in ("tensor_requires","bytes_requires"):
  assert equal and native["constructor_status"]=="RETURN" and native["metadata"]["requires_grad"] is True
 else:
  assert native["mode"]=="requires_method" and not equal
  assert native["constructor_status"]=="EXCEPTION" and native["exception"]["native_status"]==7
  assert reference["constructor_status"]=="RETURN"
 rows.append(dict(label=native["label"],mode=native["mode"],matched=equal,different_fields=fields,
                  baseline=prior,candidate=observed,reference=reference))
assert sum(x["matched"] for x in rows)==8
report=dict(schema="heptatorch.complex-factory-client-bridge.exact-contract-comparison.v1",
 status="PASS_EIGHT_FACTORY_CONTRACTS_WITH_FOUR_NATIVE90_BLOCKERS",inputs={k:q[k] for k in ("native","reference","baseline","proposal")},
 rows=rows,original_population=12,baseline_constructor_failures=12,matched_factory_contracts=8,
 remaining_requires_grad_method_failures=4,removed_native_audit_fields=list(removed),
 original_all_field_values_and_errors_preserved=True,custom_tolerance=False,upstream_test_method_execution=False,
 SOURCE_or_cold_executed_now=False,native_or_Torch_executed_now=False,all17_closed=False)
rp=write("REPORT.json",report);print(json.dumps(dict(report=rp,status=report["status"],matches=8,blocked=4),sort_keys=True))
