import hashlib, json, sys
from pathlib import Path

def need(value, message):
    if not value: raise ValueError(message)
def pin(raw): return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def enc(value): return (json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode()
def read(path, expected=None):
    raw=Path(path).read_bytes()
    if expected is not None:
        need(pin(raw)=={k:expected[k] for k in ("bytes","sha256")},"full input pin")
    return raw
def bp(value): return {k:value[k] for k in ("bytes","sha256")}
def parse(raw): return json.loads(raw)
def rel(value):
    p=Path(value)
    need(type(value) is str and value and not p.is_absolute() and ".." not in p.parts
         and "\\" not in value and p.as_posix()==value,"canonical relative path")
    return p
def put(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:f.write(raw)
    need(read(path)==raw,"exact output")
    return dict(path=str(path),**pin(raw))

G=Path("/home/qq/HeptaTorch-work/r47-ci15-artifact-readback-cast-v1")
OUT=Path("/home/qq/HeptaTorch-work/r47-ci15-actual-receipts-readback-cast-v1")
OUT.mkdir(parents=True,exist_ok=False)
put(OUT/"VERIFY_ACTUAL_RECORDS.py",sys.orig_argv[-1].encode())
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
     and not sys.flags.optimize,"isolated readonly metadata checker")
report_pin={"bytes":693206,"sha256":"20059c48e73dd51a1eecb2fd53087bc4b9b019f71edc259417077dddcb6bd35b"}
R=parse(read(G/"REPORT.json",report_pin))
F=parse(read(R["selected"]["FINAL_REPORT.json"]["path"],R["selected"]["FINAL_REPORT.json"]))
C=parse(read(R["selected"]["INPUTS.json"]["path"],R["selected"]["INPUTS.json"]))
P=parse(read(R["selected"]["ci13/INPUTS.json"]["path"],R["selected"]["ci13/INPUTS.json"]))
frozen=parse(read(R["selected"]["capacity/STATIC_SOURCE_INDEX.json"]["path"],R["selected"]["capacity/STATIC_SOURCE_INDEX.json"]))
archive=parse(read(R["actual_records"]["path"],R["actual_records"]))
rows={row["member"]:bp(row) for row in R["members"]}
records={}
for name,row in archive["records"].items():
    raw=row["whole_utf8"].encode()
    need(bp(row)==pin(raw)==rows[name],"nested complete original record")
    records[name]=raw
need(len(records)==105,"exact 105 original source records")
identity={"run_id":"52158840773","run_attempt":"1",
          "commit":"a2a6e58e6d682e1f047d64a0f6122dab4fe7813d",
          "workflow":"Cast source leaf and capacity integration",
          "repository":"TrillionniumFoundation/HeptaTorch"}
need(F["identity"]==identity and F["status"]==
     "PASS_NEW_CI_ORIGINAL13_AND_LEAF_CAPACITY_SOURCE_ONLY","exact successful CI15 identity")
need(C["limits"]==P["limits"]==frozen["limits"] and len(C["limits"])==14,
     "original fourteen resource limits")
need(P["stage_count"]==13 and len(P["stages"])==13
     and C["stage_count"]==15 and C["original_stage_count"]==13 and len(C["stages"])==2,
     "original thirteen plus two stage declarations")
need(sum(x["timeout_seconds"] for x in P["stages"])==2640
     and sum(x["timeout_seconds"] for x in C["stages"])==360
     and C["stage_budget_sum_seconds"]==3000,"unchanged stage resource budgets")
declarations=P["stages"]+C["stages"]
need(len(F["stages"])==15 and [s["name"] for s in F["stages"]]==
     [s["name"] for s in declarations]
     and all(s["status"]=="PASS" for s in F["stages"]),"actual complete ordered fifteen")
original_output=Path(F["artifacts"]["path"]).parent

def record(reference):
    member=Path(reference["path"]).relative_to(original_output).as_posix()
    need(member in records and pin(records[member])==bp(reference),"full exact record reference")
    return parse(records[member])
def member_ref(reference):
    member=Path(reference["path"]).relative_to(original_output).as_posix()
    need(member in records and pin(records[member])==bp(reference),"full exact stream reference")
    return member

facts=[]
for n,(declaration,stage) in enumerate(zip(declarations,F["stages"])):
    plan=record(stage["control"])
    scope=original_output/"ci13" if n<13 else original_output
    repository=Path(plan["cwd"])
    command=["/usr/bin/python3","-I","-S","-B",str(repository/rel(declaration["script"]))]
    for arg in declaration["arguments"]:
        if type(arg) is str:
            need(arg.startswith("--"),"literal option")
            command.append(arg)
        elif set(arg)=={"sha256_of_output"}:
            path=(scope/rel(arg["sha256_of_output"])).relative_to(original_output).as_posix()
            command.append(rows[path]["sha256"])
        else:
            need(set(arg)=={"root","path"} and arg["root"] in ("repository","output"),
                 "explicit original argument roots")
            base=repository if arg["root"]=="repository" else scope
            command.append(str(base/rel(arg["path"])))
    seconds,memory=declaration["timeout_seconds"],declaration["memory_max_bytes"]
    need(plan["argv"]==command and plan["name"]==declaration["name"]
         and plan["timeout_seconds"]==seconds and plan["memory_max_bytes"]==memory
         and plan["dependencies"]==declaration["dependencies"] and plan["stdin"] is None
         and plan["new_CI_execution"] is True and plan["original_job_restarted"] is False,
         "exact original stage command, stdin, resources and dependencies")
    if n<13:
        script_pin=P["repository_inputs"][declaration["script"]]
    else:
        package=C["leaf"] if n==13 else C["compression"]
        script_name=Path(declaration["script"]).relative_to(Path(package["namespace"])).as_posix()
        script_pin=package["files"][script_name]
    need(plan["script"]["path"]==command[4] and bp(plan["script"])==bp(script_pin),
         "exact original stage script identity")
    actual=record(stage["receipt"])
    need(actual["schema"]=="github-actions.actual-bounded-stage.r47.v1"
         and actual["command"]==command and actual["cwd"]==str(repository)
         and actual["timeout_seconds"]==seconds and actual["memory_max_bytes"]==memory
         and actual["stdin"] is None and actual["identity"]==identity,
         "exact original receipt declaration")
    need(actual["exit_code"]==0 and actual["output_complete"] is True
         and actual["supervisor_timeout"] is False and actual["error"] is None
         and actual["new_CI_execution"] is True
         and actual["original_ai395_readback"] is False,"actual clean successful stage")
    observed=record(actual["observed_cgroup"])
    request_path=Path(stage["receipt"]["path"]).parent/"REQUEST.json"
    request_member=request_path.relative_to(original_output).as_posix()
    need(pin(records[request_member])==bp(observed["request"])
         and str(request_path)==observed["request"]["path"],"exact observer request binding")
    request=parse(records[request_member])
    need(request["command"]==command and request["cwd"]==str(repository)
         and request["timeout_seconds"]==seconds and request["memory_max_bytes"]==memory
         and request["env"]=={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"},
         "exact original bounded request and environment")
    need(observed["unit"]==request["unit"]==actual["unit"]
         and observed["actual_command"]==command and observed["memory_max"]==str(memory)
         and observed["runtime_max_seconds"]==seconds and observed["cwd"]==str(repository)
         and observed["uid"]==request["uid"] and observed["gid"]==request["gid"],
         "actual pre-exec effective cgroup and identity")
    properties=observed["systemd_properties"]
    need(properties["MemoryMax"]==str(memory)
         and properties["ControlGroup"]==observed["cgroup_path"]
         and properties["Nice"]=="0" and properties["CPUQuotaPerSecUSec"]=="infinity",
         "actual effective memory, CPU and scheduling properties")
    launch=record(actual["launch"])
    need(launch["stdin"] is None and launch["cwd"]==str(repository)
         and launch["identity"]==identity
         and launch["environment"]=={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8"},
         "actual original launcher")
    streams={key:member_ref(actual[key]) for key in ("stdout","stderr")}
    facts.append({"name":declaration["name"],"receipt":stage["receipt"],
                  "script":plan["script"],"command":command,"cwd":str(repository),
                  "timeout_seconds":seconds,"memory_max_bytes":memory,
                  "effective_memory_max":observed["memory_max"],
                  "effective_runtime_max_seconds":observed["runtime_max_seconds"],
                  "unit":actual["unit"],"exit_code":0,"streams":streams})
result={"schema":"r47.ci15.actual-fifteen-receipt-readback.v1",
        "status":"PASS_EXACT_FIFTEEN_RECORDED_SOURCE_RECEIPTS_ONLY",
        "identity":identity,"archive":R["archive"],"complete_artifact_report":dict(path=str(G/"REPORT.json"),**report_pin),
        "actual_records":R["actual_records"],"complete_records":105,"source_stages":15,
        "stage_budget_sum_seconds":3000,"all14_limits":C["limits"],"stages":facts,
        "full_commands_resources_environments_scripts_and_effective_cgroups_checked":True,
        "new_source_execution":False,"new_CI_execution":False,
        "compiler_executed":False,"native_executed":False,"old_job_restarted":False}
p=put(OUT/"REPORT.json",enc(result))
print(json.dumps({"report":p,"status":result["status"],"stages":15,"records":105},sort_keys=True))
