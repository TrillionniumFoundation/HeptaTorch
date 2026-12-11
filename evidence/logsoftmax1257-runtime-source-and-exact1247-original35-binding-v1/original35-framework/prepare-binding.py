#!/usr/bin/env python3
"""Bind completed SOURCE9b6b and cold9992 to the unchanged original35 controller."""
import hashlib, importlib.util, json, os, stat, sys, traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch"; T=R/"tools/current_runtime"
Q=T/"original35_activation1247_exact_execution_v2"
OUT=B/"exact1247-original35-actual-binding-v1"
MATERIAL=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/original35-exact1247-actual-binding-material-v1.json")
MATERIAL_SHA="573708469d38a6207c7e0f7f3102c996b58f6bae4f859053caed1b7620c38efb"
CONTROLLER_SHA="1d39c46ea6de531478875ca65461ffaec531c0ef91df51a93f899475b5c142d8"
CONTRACT_SHA="2af75550db0183c9a3060e01e6dfeead0a0d3f6aca3340acb24303f7f016b648"
WATCH={}
def need(v,m):
    if not v: raise AssertionError(m)
def sha(b): return hashlib.sha256(b).hexdigest()
def enc(v): return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
    path=Path(path); a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"regular single-link original: "+str(path))
    raw=path.read_bytes(); z=path.lstat()
    keys=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")
    need(tuple(getattr(a,k) for k in keys)==tuple(getattr(z,k) for k in keys) and len(raw)==a.st_size,"stable whole original")
    need(pin is None or sha(raw)==pin,"complete original SHA: "+str(path))
    row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode))
    need(str(path) not in WATCH or WATCH[str(path)]==row,"one immutable role")
    WATCH[str(path)]=row
    return raw
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f: f.write(raw)
    path.chmod(0o600)
    need(read(path,sha(raw))==raw,"complete created bytes")
def object_of(v):
    if isinstance(v,dict) and "content" in v:
        need(v.get("isError") is False and len(v["content"])==1 and v["content"][0]["type"]=="text","original H result")
        return json.loads(v["content"][0]["text"])
    return v
def exact_terminal(t,job):
    need(t["job_id"]==job and t["state"]=="succeeded" and type(t["exit_code"]) is int and t["exit_code"]==0
         and t["output_complete"] is t["output_durable"] is t["terminal_publication_confirmed"] is True
         and t["timed_out"] is t["cancelled"] is t["automatic_retry"] is False,"one actual successful original process")
def main():
    need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and Path.cwd()==R and "torch" not in sys.modules,"original pure interpreter")
    need(not OUT.exists(),"fresh actual binding output")
    material=json.loads(read(MATERIAL,MATERIAL_SHA))
    binding_raw=material["binding_json"].encode()
    need(sha(binding_raw)==material["binding_sha256"],"complete proposed binding")
    binding=json.loads(binding_raw)
    raw=read(Q/"run.py",CONTROLLER_SHA)
    spec=importlib.util.spec_from_file_location("original35_exact1247_unchanged_execution",Q/"run.py")
    run=importlib.util.module_from_spec(spec);sys.modules[spec.name]=run
    exec(compile(raw,str(Q/"run.py"),"exec",dont_inherit=True,optimize=0),run.__dict__)
    run.admit_execution_binding(binding)
    run.EXECUTION_BINDING=binding;run.JOB=binding["cold_job_id"]
    own=json.loads(read(Q/"source-contract.json",CONTRACT_SHA))
    for name,pin in own["inputs"].items(): read(Q/name,pin)
    for name,pin in own["dependencies"].items(): read(name,pin)
    cold=Path(binding["cold_root"])
    terminal_raw=read(cold/"root-actual-terminal-v1.json",binding["cold_terminal_sha256"])
    terminal=json.loads(terminal_raw)
    run.terminal_admission(terminal);exact_terminal(terminal,binding["cold_job_id"])
    logs_raw=read(cold/"root-actual-output-v1.json","56974bd2c719cb5233a550773cba8eddbcef1e925cd83adca43db96f614d07ed")
    logs=json.loads(logs_raw)
    need(logs["job_id"]==binding["cold_job_id"],"same actual H output")
    for name in ("stdout","stderr"):
        row=logs[name]; data=bytes.fromhex(row["bytes_hex"])
        need(row["offset"]==0 and row["next_offset"]==row["size"]==len(data) and row["eof"] is True
             and row["text"].encode()==data and terminal["log_synced"][name] is True
             and terminal["log_truncated"][name] is False and terminal["log_errors"][name] is None
             and terminal["log_bytes"][name]["seen"]==terminal["log_bytes"][name]["stored"]==len(data),"complete original cold output")
    need(logs["stderr"]["size"]==0 and logs["stdout"]["size"]==5424,"actual cold stream lengths")
    chain=json.loads(read(cold/"chain.json",binding["chain_sha256"]));run.chain_admission(chain)
    for k in ("native_sha256","pair_report_sha256","build_sha256"):need(chain[k]==binding[k],"actual chain role "+k)
    controls=json.loads(read(cold/"two-cold/source-controls.json",binding["source_controls_sha256"]))
    need(controls["status"]=="PASS_SOURCE_CONTROLS_ONLY" and controls["corrupted_candidates"]==1030
         and controls["production_refusals"]==2060 and controls["inherited111_executions"]==1,"actual full source controls")
    pair=json.loads(read(cold/"two-cold/report.json",binding["pair_report_sha256"]))
    need(pair["status"]=="PASS_TWO_COLD_BUILDS_ONLY" and pair["source_sha256"]==binding["source_sha256"]
         and pair["functions"]==1247 and pair["units"]==25 and pair["native_sha256"]==binding["native_sha256"]
         and pair["build_sha256"]==binding["build_sha256"] and pair["objects_reused"] is False
         and pair["native_runtime_executed"] is pair["Torch_executed"] is False,"actual pair, no numerical transfer")
    for i,pin in enumerate(binding["build_sha256"],1):
        directory=cold/"two-cold"/("native-"+str(i))
        built=json.loads(read(directory/"build.json",pin))
        need(built["source_sha256"]==binding["source_sha256"] and built["native_sha256"]==binding["native_sha256"],"actual full image identity")
        read(directory/"heptatorch",binding["native_sha256"])
    prep_source=B/"exact1247-original76-preparation-source-controls-v2"
    prep_raw=read(prep_source/"report.json",binding["preparation_source_report_sha256"])
    prep_authority_raw=read(prep_source/"authoritative-terminal-and-output.json",binding["preparation_source_terminal_sha256"])
    run.preparation_source_admission(json.loads(prep_raw),json.loads(prep_authority_raw))
    role_raw=material["tool_roles_original_authority_json"].encode()
    need(sha(role_raw)==material["tool_roles_original_authority_sha256"],"complete original read-only extraction authority")
    role_auth=json.loads(role_raw);rt=object_of(role_auth["status"]);ro=object_of(role_auth["complete_output"])
    exact_terminal(rt,"1a26695ebcf-10ced-a6e6")
    need(ro["job_id"]==rt["job_id"] and ro["stdout"]["eof"] is ro["stderr"]["eof"] is True and ro["stderr"]["size"]==0,"complete role extraction")
    role=json.loads(ro["stdout"]["text"])
    original=read(role["source"],role["sha256"])
    need(len(original)==role["bytes"] and role["native_executed"] is False,"entire old source report read, no old PASS transfer")
    old=json.loads(original)
    expected_argv=old["stages"][3]["argv"]
    need(all(x["argv"]==expected_argv for x in role["matches"]),"exact original argv matches")
    for option,key in (("--tool-build","tool_build"),("--expected-tool-build-sha256","tool_build_sha256"),("--stack-build","stack_build")):
        need(expected_argv.count(option)==1 and expected_argv[expected_argv.index(option)+1]==binding[key],"exact original tool role "+key)
    tool=Path(binding["tool_build"]);tb=json.loads(read(tool/"build.json",binding["tool_build_sha256"]))
    need(tb["status"]=="PASS_NATIVE_ENTROPY_LINKER_BUILD_ONLY" and tb["runtime_qualified"] is False,"original tool-only build")
    for spelling,row in tb["inputs"].items():
        raw=read(spelling,row["sha256"]);need(len(raw)==row["bytes"] and WATCH[spelling]["mode"]==row["mode"],"all original tool inputs")
    for name,row in tb["products"].items():
        p=tool/name;raw=read(p,row["sha256"]);need(len(raw)==row["bytes"] and WATCH[str(p)]["mode"]==row["mode"],"all original tool products")
    need(Path(binding["stack_build"]).is_dir() and not Path(binding["stack_build"]).is_symlink(),"actual original stack build directory")
    aliases=[(cold/"root-actual-terminal-v1.json",cold/"authoritative-terminal.json",terminal_raw),
             (prep_source/"report.json",run.PREP_CONTROLS/"report.json",prep_raw),
             (prep_source/"authoritative-terminal-and-output.json",run.PREP_CONTROLS/"authoritative-terminal-and-output.json",prep_authority_raw)]
    for source,destination,raw in aliases:
        need(source!=destination and source.is_file(),"distinct compatibility destination")
        if destination.exists():need(read(destination,sha(raw))==raw,"already present identical receipt only")
    for spelling,row in list(WATCH.items()):need(read(spelling,row["sha256"])==Path(spelling).read_bytes(),"all bound originals unchanged before publication")
    OUT.mkdir()
    rows=[]
    for source,destination,raw in aliases:
        existed=destination.exists()
        if not existed:write(destination,raw)
        need(read(source,sha(raw))==read(destination,sha(raw))==raw,"entire authoritative bytes equal")
        rows.append(dict(source=str(source),destination=str(destination),bytes=len(raw),sha256=sha(raw),
                         copied_original_bytes_without_parse_rewrite=True,preexisting_identical=existed))
    write(OUT/"execution-binding.json",binding_raw)
    write(OUT/"original-tool-role-extraction-authority.json",role_raw)
    result=dict(schema="heptatorch.original35.exact1247.actual-binding-preparation.v1",
        status="PASS_ACTUAL_RECEIPT_BYTES_AND_FIXED_ORIGINAL35_EXECUTION_BINDING_ONLY",
        source_sha256=binding["source_sha256"],native_sha256=binding["native_sha256"],cold_job_id=binding["cold_job_id"],
        controller=str(Q/"run.py"),controller_sha256=CONTROLLER_SHA,source_contract_sha256=CONTRACT_SHA,
        execution_binding=str(OUT/"execution-binding.json"),execution_binding_sha256=sha(binding_raw),
        compatibility_copies=rows,complete_original_tool_report_sha256=role["sha256"],
        source_inputs=WATCH,original_controller_and_all_frozen_inputs_unchanged=True,
        original_group_count=35,original_cases=16365,original76_cases=76,F64_cases=1124,F64_sessions=1175,
        new_cold_started=False,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
    write(OUT/"report.json",enc(result))
    print(json.dumps({k:v for k,v in result.items() if k!="source_inputs"},sort_keys=True),flush=True)
if __name__=="__main__":
    try:main()
    except BaseException:
        if OUT.exists() and not (OUT/"failure.json").exists():write(OUT/"failure.json",enc(dict(status="FAIL_ACTUAL_BINDING_PREPARATION",traceback=traceback.format_exc(),source_inputs=WATCH,native_executed=False)))
        raise
