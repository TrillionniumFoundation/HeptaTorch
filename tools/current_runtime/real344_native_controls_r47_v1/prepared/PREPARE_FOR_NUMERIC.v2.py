"""Prepare exact original344 controls and non-runnable request templates; never execute a worker."""
import argparse,ast,copy,hashlib,json,os,stat,sys
from collections import Counter
from pathlib import Path

def need(ok,label):
    if not ok:
        raise AssertionError(label)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def enc(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def identity(row):
    return {k:row[k] for k in ("bytes","sha256")}

watched={}
def read(row):
    path=Path(row["path"])
    need(path.is_absolute() and not any(p.is_symlink() for p in (path,*path.parents)),"absolute nonsymlink input")
    physical=lambda s:tuple(getattr(s,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns"))
    with path.open("rb") as stream:
        before=os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"regular input "+str(path))
        raw=stream.read()
        need(physical(before)==physical(os.fstat(stream.fileno()))==physical(path.stat()),"stable input "+str(path))
    need(pin(raw)==identity(row),"input identity "+str(path))
    watched[str(path)]={k:row[k] for k in ("path","bytes","sha256")}
    return raw

def put(path,value):
    raw=value if isinstance(value,bytes) else enc(value)
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    need(not path.exists() and not any(p.is_symlink() for p in(path,*path.parents)),"fresh output "+str(path))
    with path.open("xb") as stream:
        stream.write(raw);stream.flush();os.fsync(stream.fileno())
    result={"path":str(path),**pin(raw)}
    need(read(result)==raw,"full output readback")
    return result

def inverse_check(document,before,after,label):
    need(document["whole_before_utf8"].encode()==before and document["whole_after_utf8"].encode()==after,label+" whole endpoints")
    need(identity(document["before"])==pin(before) and identity(document["after"])==pin(after),label+" endpoint hashes")
    current=before.decode()
    for number,change in enumerate(document["exact_edits"]):
        need(current.count(change["before"])==1,label+" unique forward "+str(number))
        current=current.replace(change["before"],change["after"],1)
    need(current.encode()==after,label+" forward exact")
    for number,change in enumerate(reversed(document["exact_edits"])):
        need(current.count(change["after"])==1,label+" unique reverse "+str(number))
        current=current.replace(change["after"],change["before"],1)
    need(current.encode()==before,label+" reverse exact")
    return {"before":pin(before),"after":pin(after),"edits":len(document["exact_edits"]),"full_forward":True,"full_reverse":True}

def definition(raw,name):
    nodes=[n for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==name]
    need(len(nodes)==1,"unique definition "+name)
    n=nodes[0]
    return b"".join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])

def no_execution(event,args):
    if event=="subprocess.Popen" or event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):
        raise RuntimeError("preparation permits no subprocess or network execution")
    if event=="import" and (args[0] in ("torch","numpy") or str(args[0]).startswith(("torch.","numpy."))):
        raise RuntimeError("preparation permits no external numerical fallback")

def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"-I -S -B and assertions")
    parser=argparse.ArgumentParser()
    parser.add_argument("--inputs",required=True)
    parser.add_argument("--inputs-sha256",required=True)
    a=parser.parse_args()
    ip=Path(a.inputs).absolute()
    input_raw=read({"path":str(ip),"bytes":ip.stat().st_size,"sha256":a.inputs_sha256})
    q=json.loads(input_raw)
    need(q["schema"]=="r47.original344.preparation-inputs.v1","preparation schema")
    need(q["compiler_executed"] is False and q["native_executed"] is False and q["launch_ready"] is False,"metadata-only declaration")
    need(q["role_order"]==["canonical","matching"],"fixed role order")
    sys.addaudithook(no_execution)
    out=Path(q["output"])
    need(out.is_absolute() and not any(p.is_symlink() for p in(out,*out.parents)),"safe output")
    out.mkdir(parents=True,exist_ok=False)
    put(out/"PREPARATION_INPUTS.json",input_raw)
    controls=Path(q["controls_directory"])
    need(ip.parent==controls,"control directory")
    worker=read(q["worker"]);old196=read(q["old196_worker"])
    parent=json.loads(read(q["parent_inverse"]));layer=json.loads(read(q["layer_inverse"]));combined=json.loads(read(q["combined_inverse"]))
    old318=parent["whole_before_utf8"].encode()
    need(pin(old318)=={"bytes":29306,"sha256":"f9b5c6b16150d4a929f886c90785907472c52edd2fe6ace92689d9bae9e6f14e"},"original frozen worker")
    controls_proof={
        "parent318_to196":inverse_check(parent,old318,old196,"318-to196"),
        "original196_to344":inverse_check(layer,old196,worker,"196-to344"),
        "original318_to344":inverse_check(combined,old318,worker,"318-to344")}
    need(combined["exact_edits"]==parent["exact_edits"]+layer["exact_edits"],"literal control-chain concatenation")
    need(len(parent["exact_edits"])==17 and len(layer["exact_edits"])==11 and len(combined["exact_edits"])==28,"fixed control edits")
    need(parent["original_functions"]==layer["original_functions"]==combined["original_functions"],"original function identities")
    need(len(parent["original_functions"])==14,"fourteen original functions")
    actual_function_pins={}
    for name,expected in parent["original_functions"].items():
        values=[definition(raw,name) for raw in(old318,old196,worker)]
        need(values[0]==values[1]==values[2] and pin(values[0])==expected,"unchanged original function "+name)
        actual_function_pins[name]=pin(values[0])
    for label,raw in(("original318",old318),("original196",old196),("original344",worker)):
        compile(ast.parse(raw,filename=label),label,"exec")
    control_ast=ast.parse(worker)
    need(not any(isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in("eval","input") for n in ast.walk(control_ast)),"no dynamic preparation input")
    controls_proof.update(original_functions=actual_function_pins,all14_unchanged=True,Python_AST_compile=True,worker_executed=False)
    tail=worker[worker.index(b"try:\n for case_index,(c,want)"):]
    need(pin(tail)==identity(combined["current_observation_tail"]),"complete observation tail")
    old_tail=old318[old318.index(b"try:\n for case_index,(c,want)"):]
    need(pin(old_tail)==identity(combined["original_observation_tail"]),"original observation tail")
    original_execution=q["original_execution"]
    original_launch=q["original_launch"]
    resources={"timeout_seconds":1200,"memory_max_bytes":4294967296,"cwd":"/home/qq/HeptaTorch-work","env":{"PYTHONHASHSEED":"0"},"batch_size":128,"native_timeout_seconds":30,"replay_timeout_seconds":10}
    need(original_execution["original_resources"]==resources==layer["original_resources"],"original resources unchanged")
    need(json.loads(original_launch["stdin"])==original_execution,"original launch stdin")
    for key in("timeout_seconds","memory_max_bytes","cwd","env"):
        need(original_launch[key]==resources[key],"original launch "+key)
    need(original_launch["args"]==["-I","-S","-B",original_execution["worker"]["path"]],"original launch argv")
    rebindings=original_execution["read_rebindings"]
    for original_path,row in rebindings.items():
        need(row["original"]["path"]==original_path and identity(row["original"])==identity(row["current"]),"same-byte original relocation")
    def original_read(row):
        mapping=rebindings.get(row["path"])
        if mapping is None:
            return read(row)
        need({k:row[k] for k in("path","bytes","sha256")}==mapping["original"],"exact original locator")
        return read(mapping["current"])
    frozen_request_raw=original_read(original_execution["original_request"])
    frozen_request=json.loads(frozen_request_raw)
    need(pin(frozen_request_raw)=={"bytes":67821,"sha256":"3ca08e3e066c1c0334948471cc6669f94874a6e35493953b3bc61c46c066fe58"},"frozen original request")
    need(original_read(original_execution["original_worker"])==old318,"recorded original worker bytes")
    need(original_read(frozen_request["worker"])==old318,"original request worker identity")
    plan=json.loads(original_read(frozen_request["plan"]))
    reference=json.loads(original_read(frozen_request["reference"]))
    need(reference["status"]=="PASS_FIXED_TORCH_CAST_AUTOGRAD_OBSERVATIONS_ONLY","original reference status")
    need(reference["controller"]==frozen_request["reference_controller"] and reference["common"]==frozen_request["common"] and reference["plan"]==frozen_request["plan"],"reference inputs")
    need(len(reference["eleven_checks"])==11 and all(reference["eleven_checks"].values()) and not reference["native_executed"],"original reference checks")
    expected=json.loads(original_read(reference["observations"]))
    need(len(plan["cases"])==len(expected)==plan["counts"]["cases"]==3043,"whole original3043")
    need([r["case_id"] for r in expected]==[c["id"] for c in plan["cases"]]==list(range(3043)),"whole original case identities")
    fixed=json.loads(read(q["population"]))
    census=json.loads(read(q["census"]))["exact_cluster"]
    projected=json.loads(read(q["reference_projection"]))
    need(fixed["schema"]=="r47.real344.original-population.v1" and fixed["population_unchanged"] is True,"fixed original344 population")
    need(fixed["plan"]==frozen_request["plan"],"original plan identity")
    ids=fixed["original_case_ids"]
    need(len(ids)==len(set(ids))==344 and ids==sorted(ids)==census["case_ids"],"exact census344 identities")
    need(census["count"]==344 and census["name"]=="float32_64_to_status7","exact census344 group")
    cases=[plan["cases"][i] for i in ids];wanted=[expected[i] for i in ids]
    need(cases==fixed["cases"] and [c["id"] for c in cases]==[r["case_id"] for r in wanted]==ids,"whole selected case/reference equality")
    need(all(c["source"] in("float32","float64") and c["requires_grad"] is True and 1<=len(c["base_shape"])<=6 for c in cases),"fixed tracked real-source ranks")
    low=[c["id"] for c in cases if len(c["base_shape"])<=4]
    high=[c["id"] for c in cases if len(c["base_shape"]) in(5,6)]
    need(len(low)==224 and len(high)==120 and low==fixed["low224_ids"] and high==fixed["high120_ids"],"exact low224/high120 partition")
    need(all(r["kind"]=="value" for r in wanted),"reference values")
    need(len(projected["rows"])==344 and [row["case"]["id"] for row in projected["rows"]]==ids,"complete reference projection")
    witnesses=[]
    for case,want,row in zip(cases,wanted,projected["rows"]):
        need(row["case"]==case and row["expected"]==want,"whole projected case/reference "+str(case["id"]))
        need(pin(enc(want))==census["observation_identities"][str(case["id"])]["expected"],"original observed reference identity "+str(case["id"]))
        witnesses.append({"case_id":case["id"],"case":pin(enc(case)),"whole_reference_observation":pin(enc(want))})
    source_index=json.loads(read(q["source_index"]))
    handoff=json.loads(read(q["source_handoff"]))
    need(handoff["source_index"]==q["source_index"],"fixed source handoff")
    need(identity(q["source_index"])=={"bytes":37315,"sha256":"7f8557622802f924098f5339b9ac6d6c0826083cea0bd9c01609ea8f8beae238"},"fixed source endpoint")
    need(source_index["actual_cold"] is None and source_index["actual_native"] is None,"source evidence remains source-only")
    need([len(source_index[k]) for k in("source82","client14","canonical_client14")]==[82,14,14],"full source/client index membership")
    json.loads(read(q["source_package_manifest"]))
    selection={
        "schema":"r47.real344.original-selection.v1","original_population":q["population"],"original_failure_census":q["census"],
        "complete_reference_projection":q["reference_projection"],"parent_plan":frozen_request["plan"],
        "parent_reference_report":frozen_request["reference"],"reference_observations":reference["observations"],
        "parent_count":3043,"selected_count":344,"original_case_ids":ids,"low224_ids":low,"high120_ids":high,
        "selected_cases_identity":pin(enc(cases)),"selected_reference_identity":pin(enc(wanted)),
        "reference_rerun":False,"whole_original_reference_read":True,"reference_numeric_or_diagnostic_normalization":False,
        "original_order_preserved":True,"source_index":q["source_index"],"native_executed":False}
    selection_pin=put(out/"ORIGINAL344_SELECTION.json",selection)
    proof_pin=put(out/"CONTROL_AND_POPULATION_PROOF.json",{
        "schema":"r47.real344.control-population-proof.v1","control":controls_proof,
        "original_resources":resources,"selection":selection_pin,"all344_reference_rows":witnesses,
        "distribution":{"source":dict(Counter(c["source"] for c in cases)),"rank":dict(Counter(str(len(c["base_shape"])) for c in cases)),"target":dict(Counter(c["target"] for c in cases))},
        "original_reference_complete_read":reference["observations"],"source_index":q["source_index"],"source_handoff":q["source_handoff"],
        "native_executed":False,"Torch_executed":False,"compiler_executed":False})
    template_rows={}
    for role in q["role_order"]:
        original_role_raw=read(q["role_requests"][role])
        original_role=json.loads(original_role_raw)
        need(original_role["client_kind"]==role,"original role")
        stable=lambda obj:{k:v for k,v in obj.items() if k not in("client_kind","output","purpose")}
        need(stable(original_role)==stable(original_execution),"only original role locators change")
        new=copy.deepcopy(original_role)
        del new["original196_selection"]
        new.update(schema="r47.real344-complex-original344-native-request.v1",client_kind=role,
                   worker=q["worker"],controller_inverse=q["combined_inverse"],
                   original344_selection=selection_pin,current_binding=None,endpoint=None,
                   output=str(out.parent/"native-v1"/role),ready=False,
                   purpose="Frozen original344 tracked real-source cast cases on the uniquely bound new7f855 source/native, "+role+" role; no inherited qualification")
        need(new["original_resources"]==resources,"role resources")
        request_pin=put(out/role/"REQUEST.template.json",new)
        declaration={
            "schema":"r47.real344.native-launch-declaration.v1","ready":False,"task_kind":"native344",
            "host":"ai395","command":[original_launch["executable"],"-I","-S","-B",q["worker"]["path"]],
            "cwd":resources["cwd"],"env":resources["env"],"timeout_seconds":1200,"memory_max_bytes":4294967296,
            "nice":0,"cpu_quota_percent":None,"unit":None,"idempotency_key":None,"stdin":None,
            "request_template":request_pin,"expected_source_index":q["source_index"],"controller":q["worker"],
            "operator_adapter":None,"binding":None,"native":None,
            "requirements":["Numeric freezes the complete new7f855 source/original65 binding and actual native pin.",
                            "Numeric fills both null endpoint/current_binding pins and records the whole request change.",
                            "Numeric uses the existing real600/1200 resource observer with explicit native344 task-kind support.",
                            "Each role retains the complete128-case batches,30-second native/10-second replay and allOwner/wire checks.",
                            "The declaration does not dispatch a process and cannot reuse any historical native result."]}
        declaration_pin=put(out/role/"LAUNCH.declaration.json",declaration)
        changed=sorted(k for k in set(original_role)|set(new) if original_role.get(k)!=new.get(k))
        inverse_pin=put(out/role/"REQUEST_FULL_INVERSE.json",{
            "schema":"r47.real344.request-template-inverse.v1","before":q["role_requests"][role],"after":request_pin,
            "whole_before_utf8":original_role_raw.decode(),"whole_after_utf8":enc(new).decode(),
            "changed_keys":changed,"preserved_keys":sorted(k for k in original_role if k in new and original_role[k]==new[k]),
            "pending_fields":{"current_binding":None,"endpoint":None,"ready":False},"native_executed":False})
        template_rows[role]={"request":request_pin,"declaration":declaration_pin,"full_inverse":inverse_pin}
    for row in list(watched.values()):
        read(row)
    dependencies=put(out/"INPUTS_FULL_READ.json",{"schema":"r47.real344.preparation-inputs-read.v1","files":watched.copy(),"all_complete_bytes_read":True})
    report={
        "schema":"r47.real344.native-preparation-report.v1","status":"PASS_ORIGINAL344_CONTROLS_AND_NONRUNNABLE_DECLARATIONS_ONLY",
        "worker":q["worker"],"combined_inverse":q["combined_inverse"],"layer_inverse":q["layer_inverse"],
        "original14_function_identities":actual_function_pins,"original_resources":resources,"population":selection_pin,
        "control_and_population_proof":proof_pin,"templates":template_rows,"source_index":q["source_index"],
        "source_handoff":q["source_handoff"],"permanent_source_package_manifest":q["source_package_manifest"],
        "complete_inputs":dependencies,"original344_count":344,"low224_count":224,"high120_count":120,
        "original_case_order_preserved":True,"Python_AST_compile":True,"reference_rerun":False,
        "complete_original_reference_read":True,"compiler_executed":False,"native_executed":False,"Torch_executed":False,
        "launch_ready":False,"new_native_result":None,"no_existing_task_restarted":True}
    rp=put(out/"REPORT.json",report)
    hp=put(out/"HANDOFF.json",{"status":report["status"],"report":rp,"worker":q["worker"],"population":selection_pin,"templates":template_rows,"native":None,"launch_ready":False})
    print(json.dumps({"status":report["status"],"handoff":hp,"report":rp,"counts":{"cases":344,"low":224,"high":120}},sort_keys=True),flush=True)
    return 0

if __name__=="__main__":
    raise SystemExit(main())
