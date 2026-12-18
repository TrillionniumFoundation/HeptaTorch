import sys,tty,json,base64,gzip,hashlib,ast
from pathlib import Path
tty.setraw(sys.stdin.fileno())
print("READY",flush=True)
p=json.loads(sys.stdin.buffer.readline())
R=Path("/tmp/HeptaTorch-I64-resource-domain-source-v1")
assert not R.exists()
R.mkdir();P=R/"package";P.mkdir()
def pin(b):
 if isinstance(b,str):b=b.encode()
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(v):return json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n"
files=dict(p["original"])
old_packed=base64.b64decode(files["resource-audit-pins.json.gz.base64"].strip(),validate=True)
old_raw=gzip.decompress(old_packed)
assert pin(old_raw)==dict(bytes=606483,sha256="c0f55643e372453e4952137a3e1e5ca724505295162c2714b5a709a6c4ae1645")
old=json.loads(old_raw);now=p["current"]
assert len(old["actual_functions"])==3397 and len(now["actual_functions"])==3395
assert now["canonical_functions"]==old["canonical_functions"] and len(now["canonical_functions"])==800
actual=now["actual_functions"]
changed=[n for n in sorted(actual) if n in old["actual_functions"] and actual[n]!=old["actual_functions"][n]]
removed=sorted(set(old["actual_functions"])-set(actual));added=sorted(set(actual)-set(old["actual_functions"]))
assert len(changed)==6 and len(removed)==2 and not added
assert sorted(x["name"] for x in p["delta"]["changes"])==changed
assert sorted(x["name"] for x in p["delta"]["removed"])==removed
new_raw=dump(now).encode();new_packed=gzip.compress(new_raw,compresslevel=9,mtime=0)
files["basis-resource-audit-pins-r151.json.gz.base64"]=files["resource-audit-pins.json.gz.base64"]
files["resource-audit-pins.json.gz.base64"]=base64.b64encode(new_packed).decode()+"\n"
files["complete-current-function-delta.json"]=dump(p["delta"])
files["complete-current-pins.json"]=new_raw.decode()
old_domain=files["resource_audit_domain.py"];files["basis-resource-audit-domain-r151.py"]=old_domain
edits=[
 ("ACTUAL_SOURCE = \"a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569\"","ACTUAL_SOURCE = \"0e4a67dba2cbf163ac71139f55416422391246b6e2251418c3321308bfdcd2ad\""),
 ("PINS_SHA = \"c0f55643e372453e4952137a3e1e5ca724505295162c2714b5a709a6c4ae1645\"","PINS_SHA = "+repr(pin(new_raw)["sha256"])),
 ("PINS_ARCHIVE_SHA = \"79bca748e3d9f51b59bea23331d64bda6ae5c30d16efc8d37d66332672b3b990\"","PINS_ARCHIVE_SHA = "+repr(pin(new_packed)["sha256"])),
 ("PINS_BYTES = 606483","PINS_BYTES = "+str(len(new_raw)))]
new_domain=old_domain
for a,b in edits:
 assert new_domain.count(a)==1
 new_domain=new_domain.replace(a,b,1)
back=new_domain
for a,b in reversed(edits):
 assert back.count(b)==1
 back=back.replace(b,a,1)
assert back==old_domain
files["resource_audit_domain.py"]=new_domain
files["actual-census-domain-inverse.json"]=dump(dict(original=pin(old_domain),derived=pin(new_domain),edits=[dict(before=a,after=b,count=1) for a,b in edits],old_pin_archive=pin(old_packed),new_pin_archive=pin(new_packed),old_pin_raw=pin(old_raw),new_pin_raw=pin(new_raw),all_original_predicate_definitions_byte_identical=True))
oldrun=files["run.py"];files["basis-run-r151.py"]=oldrun
bind_code='''    admission_path=Path("/tmp/HeptaTorch-fma3395-int64-argument-source-v3/source/source-admission.json")
    admission_raw=read(admission_path,dict(bytes=3418130,sha256="c4fc87b85d472b829b58debad75e26ed001cae5405103daa085fe19045fdffd0"))
    admission=json.loads(admission_raw)
    if admission["source"]!=request["actual"] or admission["functions"]!=3395 or not admission["all_complete_inputs_unchanged"] or not admission["all3395_function_SSA_checked"] or not admission["parent_producer_reexecuted"]:
        raise ValueError("entire actual current source producer admission")
    provenance={row["function"]:row["after"] for row in admission["whole_function_provenance"]}
    if provenance!={name:pin(raw) for name,raw in actual.items()}:
        raise ValueError("every actual body equals complete physically bound producer")
    journal=json.loads(read(HERE/"actual-census-domain-inverse.json",request["inputs"]["actual-census-domain-inverse.json"]))
    derived=read(HERE/"resource_audit_domain.py",journal["derived"])
    original=read(HERE/"basis-resource-audit-domain-r151.py",journal["original"])
    restored=derived.decode()
    for edit in reversed(journal["edits"]):
        if restored.count(edit["after"])!=edit["count"]:
            raise ValueError("whole original resource predicate inverse cardinality")
        restored=restored.replace(edit["after"],edit["before"])
    if restored.encode()!=original:
        raise ValueError("whole original41762 resource predicate inverse")
    prior_archive=base64.b64decode(read(HERE/"basis-resource-audit-pins-r151.json.gz.base64",request["inputs"]["basis-resource-audit-pins-r151.json.gz.base64"]).strip(),validate=True)
    if pin(prior_archive)!=journal["old_pin_archive"]:
        raise ValueError("whole original resource pin archive")
    prior=json.loads(gzip.decompress(prior_archive))
    current=json.loads(gzip.decompress(read(HERE/"resource-audit-pins.json.gz",request["inputs"]["resource-audit-pins.json.gz"])))
    delta=json.loads(read(HERE/"complete-current-function-delta.json",request["inputs"]["complete-current-function-delta.json"]))
    changed=[dict(name=n,before=prior["actual_functions"][n],after=current["actual_functions"][n]) for n in sorted(current["actual_functions"]) if n in prior["actual_functions"] and prior["actual_functions"][n]!=current["actual_functions"][n]]
    removed=[dict(name=n,before=prior["actual_functions"][n]) for n in sorted(set(prior["actual_functions"])-set(current["actual_functions"]))]
    if current["actual_functions"]!=provenance or current["canonical_functions"]!=prior["canonical_functions"] or sorted(changed,key=lambda r:r["name"])!=sorted(delta["changes"],key=lambda r:r["name"]) or removed!=sorted(delta["removed"],key=lambda r:r["name"]) or set(current["actual_functions"])-set(prior["actual_functions"]):
        raise ValueError("whole old3397 to actual3395 complete census difference")
    driver_journal=json.loads(read(HERE/"run-I64-inverse.json",request["inputs"]["run-I64-inverse.json"]))
    driver=read(HERE/"run.py",driver_journal["derived"])
    basis_driver=read(HERE/"basis-run-r151.py",driver_journal["original"])
    inverse_driver=driver.decode()
    for edit in reversed(driver_journal["edits"]):
        if inverse_driver.count(edit["after"])!=edit["count"]:
            raise ValueError("whole original resource driver inverse cardinality")
        inverse_driver=inverse_driver.replace(edit["after"],edit["before"])
    if inverse_driver.encode()!=basis_driver:
        raise ValueError("whole original resource driver inverse")
'''
run_edits=[
 ("if len(actual) != 3397 or len(old) != 800:","if len(actual) != 3395 or len(old) != 800:"),
 ("heptatorch.original3397.resource-audit-successor-execution.r151.v2","heptatorch.actual3395-I64.resource-audit-complete-domain.v1"),
 ("    start = time.monotonic()\n",bind_code+"    start = time.monotonic()\n")]
newrun=oldrun
for a,b in run_edits:
 assert newrun.count(a)==1
 newrun=newrun.replace(a,b,1)
back=newrun
for a,b in reversed(run_edits):
 assert back.count(b)==1
 back=back.replace(b,a,1)
assert back==oldrun
files["run.py"]=newrun
files["run-I64-inverse.json"]=dump(dict(original=pin(oldrun),derived=pin(newrun),edits=[dict(before=a,after=b,count=1) for a,b in run_edits]))
files["README.md"]="# Complete original r151 resource domain on actual I643395\n\nAll original r151 predicate functions, including both Saved/Tensor lookup block inverses, five complete readonly roots, scalar continuations, scans, original family dispatch, full Owner preconditions and eight corruption controls are preserved. The actual physical source, complete source admission and every3395 body are checked. The old3397 pin manifest remains intact; the complete6 changed/2 removed/3389 unchanged census is explicit. No partial capture is substituted for the source.\n\nThe run request requires full_original_resource_audit=true, so it calls the entire base.prove, not only successor.prove. This source proof does not execute or qualify the original7 resource recipes,35 numerical gates, native, Torch or arbitrary malformed geometry. Every future original Owner snapshot must still pass both the original verifier and the additional whole8-table/84-word resource domain certificate.\n"
for n,s in files.items():
 if n.endswith(".py"):compile(s,str(P/n),"exec",dont_inherit=True,optimize=0)
 (P/n).write_bytes(s.encode())
(P/"resource-audit-pins.json.gz").write_bytes(new_packed)
(P/"basis-resource-audit-pins-r151.json.gz").write_bytes(old_packed)
request=json.loads(p["original"]["request-v3.json"])
request.update(schema="heptatorch.actual3395-I64.complete-resource-request.v1",actual_path="/tmp/HeptaTorch-fma3395-int64-argument-source-v3/source/aggregate.hepta",actual=p["delta"]["source"],pair_root="/tmp/HeptaTorch-fma3395-int64-dispatch-domain-v2/proof/original-source-packet",full_original_resource_audit=True,negative_controls=True)
for row in request["pair_parts"]:row["path"]=Path(row["path"]).name
request["inputs"]={n:pin(s) for n,s in files.items()}
request["inputs"]["resource-audit-pins.json.gz"]=pin(new_packed)
request["inputs"]["basis-resource-audit-pins-r151.json.gz"]=pin(old_packed)
report=dict(status="PASS_COMPLETE_ORIGINAL_RESOURCE_SOURCE_INVERSES_AND_COMPILE",files=len(files),old_functions=3397,current_functions=3395,unchanged_functions=3389,changed_functions=6,removed_functions=2,whole_original_domain_inverse=True,whole_original_run_inverse=True,all_original_predicate_functions_unchanged=True,old_pins=pin(old_raw),current_pins=pin(new_raw),full_original_resource_audit=True,negative_controls_will_be_run=8,native_executed=False,Torch_executed=False)
(R/"request.json").write_text(dump(request));(R/"preflight.json").write_text(dump(report))
capsule=dict(schema="heptatorch.complete-original-r151-I64-source-capsule.v1",files=files,pins={n:pin(s) for n,s in files.items()},binary={"resource-audit-pins.json.gz":dict(base64=base64.b64encode(new_packed).decode(),**pin(new_packed)),"basis-resource-audit-pins-r151.json.gz":dict(base64=base64.b64encode(old_packed).decode(),**pin(old_packed))},request=request)
(R/"source-capsule.json").write_text(dump(capsule))
print(dump(report),flush=True)
