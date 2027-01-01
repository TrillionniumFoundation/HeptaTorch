#!/usr/bin/env python3
"""Exercise the exact resource predicate with synthetic observations; no cgroup or native admission."""
import argparse, ast, copy, hashlib, json, os, sys, time, types
from pathlib import Path

PROTOCOL={"bytes":11527,"sha256":"2ca14a1736e2a01a4aab26ef73142fadeedef049ba320d6fcf745c5d253abc1b"}
def need(ok,why):
    if not ok:raise AssertionError(why)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--protocol",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    a=p.parse_args();need(not a.output.exists(),"fresh report")
    raw=a.protocol.read_bytes();need(pin(raw)==PROTOCOL,"complete fixed protocol")
    ast.parse(raw);module=types.ModuleType("_exact_sgd_preparation_protocol");module.__file__=str(a.protocol)
    exec(compile(raw,str(a.protocol),"exec",dont_inherit=True,optimize=0),module.__dict__)
    blocked=[]
    def audit(event,args):
        if event.startswith(("subprocess.","socket."))or event in("os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp","os.exec"):
            blocked.append(event);raise RuntimeError("pure resource fixture forbids process or network")
    sys.addaudithook(audit)
    start=time.monotonic();saved={k:os.environ.get(k)for k in("GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT")}
    os.environ["GITHUB_RUN_ID"]="1";os.environ["GITHUB_RUN_ATTEMPT"]="1"
    root="/sys/fs/cgroup/system.slice/hepta-empty-sgd-zero-preparation-1-1.service"
    base={"pid":os.getpid(),"path":root,"unified_path":"/system.slice/hepta-empty-sgd-zero-preparation-1-1.service",
      "identity":{"device":1,"inode":2},"nice":19,"memory.max":"2147483648\n","memory.current":"1\n","memory.peak":"2\n",
      "memory.events":"low 0\nhigh 0\nmax 0\noom 0\noom_kill 0\noom_group_kill 0\n",
      "cpu.max":"max 100000\n","cpu.stat":"usage_usec 1000\nuser_usec 800\nsystem_usec 200\n",
      "members":[os.getpid()],"groups":[{"relative_path":".","pids":[os.getpid()]}]}
    rows=[]
    def case(name,change=None,expected=False,change_reference=None):
        reference=copy.deepcopy(base);observed=copy.deepcopy(base)
        if change:change(observed)
        if change_reference:change_reference(reference)
        error=None;result=None
        try:result=module.check_resources(reference,observed,idle=True)
        except (AssertionError,ValueError,KeyError,TypeError)as e:error={"type":type(e).__name__,"message":str(e)}
        need((error is None)==expected,"wrong resource fixture outcome: "+name)
        rows.append({"name":name,"reference":reference,"observed":observed,"expected_pass":expected,"actual_pass":error is None,"error":error,"result":result})
    try:
        case("same-complete-resource-observation",expected=True)
        case("exact-120-second-CPU-boundary",lambda x:x.update({"cpu.stat":"usage_usec 120000000\nuser_usec 100000000\nsystem_usec 20000000\n"}),expected=True)
        case("one-microsecond-over-CPU-budget",lambda x:x.update({"cpu.stat":"usage_usec 120000001\nuser_usec 100000001\nsystem_usec 20000000\n"}))
        case("reference-already-over-CPU-budget",lambda x:x.update({"cpu.stat":"usage_usec 120000002\nuser_usec 100000002\nsystem_usec 20000000\n"}),change_reference=lambda x:x.update({"cpu.stat":"usage_usec 120000001\nuser_usec 100000001\nsystem_usec 20000000\n"}))
        case("CPU-counter-decreased",lambda x:x.update({"cpu.stat":"usage_usec 999\nuser_usec 799\nsystem_usec 200\n"}))
        case("missing-CPU-stat",lambda x:x.pop("cpu.stat"))
        case("missing-usage-counter",lambda x:x.update({"cpu.stat":"user_usec 800\nsystem_usec 200\n"}))
        case("duplicate-usage-counter",lambda x:x.update({"cpu.stat":x["cpu.stat"]+"usage_usec 1000\n"}))
        case("negative-usage-counter",lambda x:x.update({"cpu.stat":"usage_usec -1\nuser_usec 800\nsystem_usec 200\n"}))
        case("fractional-usage-counter",lambda x:x.update({"cpu.stat":"usage_usec 1000.0\nuser_usec 800\nsystem_usec 200\n"}))
        case("extra-counter-token",lambda x:x.update({"cpu.stat":"usage_usec 1000 unexpected\nuser_usec 800\nsystem_usec 200\n"}))
        case("missing-system-counter",lambda x:x.update({"cpu.stat":"usage_usec 1000\nuser_usec 800\n"}))
        case("non-numeric-reference-counter",change_reference=lambda x:x.update({"cpu.stat":"usage_usec unknown\nuser_usec 800\nsystem_usec 200\n"}))
        case("enlarged-memory-max",lambda x:x.update({"memory.max":"4294967296\n"}))
        case("increased-memory-event",lambda x:x.update({"memory.events":x["memory.events"].replace("max 0","max 1")}))
        case("different-cgroup-identity",lambda x:x.update({"identity":{"device":1,"inode":3}}))
        case("changed-nice",lambda x:x.update({"nice":0}))
        case("changed-CPU-quota",lambda x:x.update({"cpu.max":"100000 100000\n"}))
        case("live-owned-descendant",lambda x:x.update({"members":[os.getpid(),999999],"groups":[{"relative_path":".","pids":[os.getpid(),999999]}]}))
        case("wrong-service-name",lambda x:x.update({"path":root+"-other"}))
    finally:
        for key,value in saved.items():
            if value is None:os.environ.pop(key,None)
            else:os.environ[key]=value
    need(not blocked and a.protocol.read_bytes()==raw,"fixed protocol unchanged and no process/network")
    report={"schema":"heptatorch.empty-sgd-zero-native.actual-resource-predicate-fixtures.v1",
      "status":"PASS_ALL20_EXACT_RESOURCE_PREDICATE_FIXTURES","controller":pin(Path(__file__).read_bytes()),"protocol":PROTOCOL,
      "elapsed_seconds":time.monotonic()-start,"complete_cases":rows,"positive_cases":2,"refused_cases":18,
      "fixture_observations_are_synthetic":True,"cgroup_read_or_created":False,"actual_resource_enforcement_claimed":False,
      "periodic_CPU_observation_is_not_a_hard_CPU_limit":True,"native_executed":False,"model_executed":False,
      "blocked_process_or_network_attempts":blocked,"full_SOURCE_admission":False,"Core_gate_grant_issued":False}
    a.output.parent.mkdir(parents=True,exist_ok=True);encoded=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
    with a.output.open("xb")as f:f.write(encoded)
    need(a.output.read_bytes()==encoded,"complete report readback")
    print(json.dumps({"status":report["status"],"report":pin(encoded),"positive_cases":2,"refused_cases":18,"elapsed_seconds":report["elapsed_seconds"]},sort_keys=True))
if __name__=="__main__":main()
