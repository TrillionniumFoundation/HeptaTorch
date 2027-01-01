import hashlib,json,stat,sys,zipfile
from pathlib import Path
p=Path(sys.argv[1]);raw=p.read_bytes()
assert len(raw)==11469 and hashlib.sha256(raw).hexdigest()=="9dae62f13f50ce5517fc5e376cbf4de1802c262af4c418cda54f4706f0fb7e0e"
with zipfile.ZipFile(p) as z: members={x.filename:z.read(x)for x in z.infolist()}
assert len(members)==14
inventory=json.loads(members["COMPLETE_OUTPUT_INVENTORY.json"])
assert inventory["file_count"]==13 and len(inventory["files"])==13
assert {x["name"]for x in inventory["files"]}==set(members)-{"COMPLETE_OUTPUT_INVENTORY.json"}
for x in inventory["files"]:
    b=members[x["name"]];assert len(b)==x["bytes"] and hashlib.sha256(b).hexdigest()==x["sha256"] and x["whole_EOF"] is True
    f=x["nine_fields"];assert len(f)==9 and all(type(y)is int for y in f)and stat.S_ISREG(f[2])and f[6]==len(b)
assert sum(x["bytes"]for x in inventory["files"])==inventory["total_bytes"]==21906
generation=json.loads(members["GENERATION.json"]);request=json.loads(members["UNIT_REQUEST.json"]);wait=json.loads(members["UNIT_WAIT.json"]);capture=json.loads(members["TERMINAL_CAPTURE.json"]);failure=json.loads(members["actual/FAILURE.json"]);pre=json.loads(members["PRE_UNIT.json"])
unit="heptatorch-current4483-finite-owner-53062821796-1.service"
assert all(x["unit"]==unit for x in(request,wait,capture,pre))
assert all(x["head"]=="b9a872a3533cccbbec79c74fc2f64aaba35e6681"and x["run_id"]=="53062821796"and x["attempt"]=="1"for x in(generation,request,failure))
assert wait["exit_code"]==1 and wait["wait_returned"]is True and wait["stdout_EOF_after_wait"]is True and wait["stderr_EOF_after_wait"]is True and wait["retry_started"]is False
assert members["UNIT.stdout"]==b""and json.loads(members["UNIT.stderr"])["status"]==failure["status"]=="FAIL_FRESH_ACTIONS_CURRENT4483_FINITE_OWNER_COMPONENT"
assert failure["component_return_code"]is None and len(failure["complete_current_entities_observed"])==2
assert "origin,origin_rows=bind_delivery" in failure["traceback"]and "No such file or directory: 'COMPLETE_DELIVERY.json'"in failure["traceback"]
assert failure["observations"][0]["properties"]["InvocationID"]==capture["manager_properties"]["InvocationID"]
assert capture["manager_properties"]["ExecMainStatus"]=="1"and capture["manager_properties"]["Result"]=="exit-code"and capture["manager_properties"]["MainPID"]=="0"
assert request["CPU_seconds"]==90 and request["wall_seconds"]==120 and request["address_space_bytes"]==request["aggregate_memory_bytes"]==2147483648
assert capture["unit_stdout_EOF_after_wait"]is True and capture["unit_stderr_EOF_after_wait"]is True
assert failure["Core_gate_grant_issued"]is False and failure["full_SOURCE_admission"]is None and failure["native_executed"]is False
print(json.dumps({"schema":"heptatorch.finite-owner53062821796.actual-complete-failure-role-join.v1","status":"PASS_COMPLETE_FAILURE_IDENTITY_AND_ORIGINAL_INVENTORY","members":14,"inventory_paths":13,"decoded_bytes":sum(map(len,members.values())),"original_inventory_bytes":21906,"fixed_head":request["head"],"run_id":request["run_id"],"unit":unit,"InvocationID":capture["manager_properties"]["InvocationID"],"unit_wait_exit_code":1,"model_population_started":False,"missing_original_origin_ledger":True,"full_SOURCE_admission":None,"native_executed":False},sort_keys=True))
