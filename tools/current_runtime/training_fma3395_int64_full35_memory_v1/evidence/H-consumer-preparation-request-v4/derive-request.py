#!/usr/bin/env python3
"""Create one unchanged-budget attempt with bounded immutable input retention."""
import ast
import hashlib
import json
from pathlib import Path

BASE = Path('/tmp/HeptaTorch-I64-full35-consumer-v1')
WORK = Path(__file__).resolve().parent
OUT = WORK / 'H-consumer-preparation-request-v4'
OUT.mkdir(exist_ok=False)
MEMORY_NS = 'tools/current_runtime/training_fma3395_int64_full35_memory_v1'
def enc(value): return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False)+'\n').encode()
def pin(raw): return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def write(name, raw):
    with (OUT/name).open('xb') as stream: stream.write(raw)
    assert (OUT/name).read_bytes() == raw

old=(BASE/'H-consumer-preparation-request-v3/run_preparation_I64_v3.py').read_bytes()
assert pin(old)==dict(bytes=23682,sha256='24d5fe632fce3496ae97f7331683965d8f298a496daf8a0b424ff2583fb702f5')
request=json.loads((BASE/'H-consumer-preparation-request-v3/request.json').read_bytes())
payload=json.loads(request['stdin'])
history=json.loads((WORK/'v3-oom-history-for-successor.json').read_bytes())
text=old.decode();edits=[]
def replace(before, after, label):
    global text
    assert text.count(before)==1, (label,text.count(before))
    assert after not in text
    text=text.replace(before,after,1)
    edits.append(dict(label=label, original=before, derived=after))
replace('OUT=Path("/tmp/HeptaTorch-I64-full35-consumer-preparation-v3")',
        'OUT=Path("/tmp/HeptaTorch-I64-full35-consumer-preparation-v4")','new attempt output')
replace('PREPARED=Path("/tmp/HeptaTorch-I64-full35-consumer-prepared-v3")',
        'PREPARED=Path("/tmp/HeptaTorch-I64-full35-consumer-prepared-v4")','new prepared output')
replace('payload["schema"]=="heptatorch.actual3395fma-I64.complete-original206-consumer-request.v3"',
        'payload["schema"]=="heptatorch.actual3395fma-I64.complete-original206-consumer-request.v4"','explicit successor request schema')
anchor='    need(not OUT.exists() and not PREPARED.exists(),"new FMA source and readback roots");OUT.mkdir();write(OUT/"request-input.json",payload_raw)\n'
before_create='''    oom=payload["prior_OOM_history"]
    oom_terminal=json.loads(oom["v3_terminal_text"])
    oom_exit=json.loads(oom["v3_exit_text"])
    journal_exit=json.loads(oom["journal_exit_text"])
    journal_witness=json.loads(oom["journal_exit_witness_text"])
    need(oom_terminal["job_id"]=="1a28913885d-774e-53e3" and oom_terminal["state"]=="cancelled"
         and oom_terminal["exit_code"]==-15 and oom_terminal["cancelled"] is True
         and oom_terminal["timed_out"] is False and oom_terminal["output_complete"] is True
         and oom_terminal["output_durable"] is True,"entire original v3 cancellation retained")
    need(oom_exit["job_id"]==oom_terminal["job_id"] and oom_exit["exit_code"]==-15
         and journal_exit["job_id"]=="1a2891e2fe1-774e-544b" and journal_exit["exit_code"]==0
         and journal_exit["output_complete"] is True and journal_exit["output_durable"] is True
         and journal_exit["timed_out"] is False and journal_exit["cancelled"] is False,
         "original exit files for cancellation and read-only diagnosis")
    need(pin(oom["journal_stdout_text"].encode())==dict(bytes=14950,sha256="bdde0fa6024af6f84c31a613356d26786d7f08cba4b4ccfea1b9ff2b0f7643a6"),
         "complete original two-unit service journal")
    journal_rows=[json.loads(line) for line in oom["journal_stdout_text"].splitlines()]
    units={"hepta-runtime-job-1a2890b4221-774e-5375.service","hepta-runtime-job-1a28913885d-774e-53e3.service"}
    need({row["USER_UNIT"] for row in journal_rows if row.get("UNIT_RESULT")=="oom-kill"}==units,
         "both original cancellations have actual service OOM results")
    for job,name,expected in (("1a28913885d-774e-53e3","exit.json",oom["v3_exit_text"]),
                              ("1a2891e2fe1-774e-544b","exit.json",oom["journal_exit_text"]),
                              ("1a2891e2fe1-774e-544b","exit.witness.json",oom["journal_exit_witness_text"])):
        actual,_=physical(Path("/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs")/job/name)
        need(actual==expected.encode(),"complete original runtime terminal identity unchanged")
    oom_roots=[Path("/tmp/HeptaTorch-I64-full35-consumer-preparation-v3"),Path("/tmp/HeptaTorch-I64-full35-consumer-prepared-v3")]
    oom_matching=[]
    for proc in Path("/proc").iterdir():
        if not proc.name.isdigit() or int(proc.name)==os.getpid():continue
        try:
            if proc.stat().st_uid!=os.geteuid():continue
            command=(proc/"cmdline").read_bytes()
        except (FileNotFoundError,ProcessLookupError):continue
        if any(str(path).encode() in command for path in oom_roots):oom_matching.append(int(proc.name))
    need(not oom_matching,"no current process for the cancelled v3 identity before fresh output; no process is stopped")
'''
replace(anchor,before_create+anchor,'full observed OOM history and actual no-active-original-process check')
anchor='    report["prior_unknown_v3"]=dict(official_fence=prior_fence_v3,historical_execution_outcome="unknown",business_effects_reverted=False)\n'
replace(anchor,anchor+'''    report["prior_v3_OOM"]=dict(authoritative_terminal=oom_terminal,original_exit=oom_exit,
        service_journal=journal_rows,full_journal_sha256=pin(oom["journal_stdout_text"].encode())["sha256"],
        current_original_matching_pids=oom_matching,resource_limits_modified=False,
        original_attempt_replayed=False,global_or_cgroup_OOM_not_distinguished=True)
''','retained actual cancellation and OOM evidence in the new report')
anchor='        report["complete_consumer_runtime_files"]=len(current_copies)+len(assets)\n        need(report["complete_consumer_runtime_files"]==126,"all121 frozen plus5 original-relative files")\n        save()\n'
addition='''        memory_sources=payload["memory_sources"]
        need(set(memory_sources)=={"README.md","basis-profile.py","basis-prepare_execution.py","profile.py",
             "prepare_execution.py","profile-inverse.json","prepare-inverse.json","check_source.py","source-lock.json"},
             "all nine complete independent input-retention sources")
        memory_copies={}
        for name,want in memory_sources.items():
            need(Path(name).name==name and want["mode"]==0o644,"exact independent source filename and mode")
            raw=want["content"].encode()
            need(pin(raw)=={k:want[k] for k in ("bytes","sha256")},"whole new input-retention source bytes")
            path=ROOT/"tools/current_runtime/training_fma3395_int64_full35_memory_v1"/name
            row=write(path,raw,existing=True);inputs[str(path)]=row;memory_copies[name]=row
            if name.endswith(".py"):compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
        report["complete_input_retention_sources"]=memory_copies;save()
'''
replace(anchor,anchor+addition,'whole immutable new source closure, distinct from every original input')
anchor='        cold_entry=ROOT/CURRENT_PACKAGE/"profile.py"\n'
addition='''        memory_package=ROOT/"tools/current_runtime/training_fma3395_int64_full35_memory_v1"
        stage("complete-input-retention-source",[sys.executable,"-I","-S","-B",str(memory_package/"check_source.py"),
              "--output",str(OUT/"memory-source-proof")],60)
        for name in ("profile.py","prepare_execution.py"):
            stage("help-memory-"+name[:-3],[sys.executable,"-I","-S","-B",str(memory_package/name),"--help"],30)
'''
replace(anchor,addition+anchor,'complete inverse and original input controls before any new preparation')
anchor='        stage("prepare-original206",[sys.executable,"-I","-S","-B",str(ROOT/CURRENT_PACKAGE/"prepare_execution.py"),\n'
replace(anchor,'        stage("prepare-original206",[sys.executable,"-I","-S","-B",str(memory_package/"prepare_execution.py"),\n',
        'only complete preparation implementation switches to memory-preserving whole-source successor')
new=text.encode();ast.parse(new)
restored=text
for row in reversed(edits):
    assert restored.count(row['derived'])==1
    restored=restored.replace(row['derived'],row['original'],1)
assert restored.encode()==old
payload['schema']='heptatorch.actual3395fma-I64.complete-original206-consumer-request.v4'
payload['prior_OOM_history']=history
payload['memory_sources']={p.name:dict(**pin(p.read_bytes()),content=p.read_text(),mode=0o644)
    for p in sorted((BASE/'repository'/MEMORY_NS).iterdir()) if p.is_file()}
assert len(payload['memory_sources'])==9
payload['profile_arguments']=[x.replace('/tmp/HeptaTorch-I64-full35-consumer-preparation-v3/',
    '/tmp/HeptaTorch-I64-full35-consumer-preparation-v4/') for x in payload['profile_arguments']]
assert request['args'][-1].encode()==old
request['args'][-1]=text
request['stdin']=json.dumps(payload,separators=(',',':'),ensure_ascii=False)
request['idempotency_key']='heptatorch-I64-full35-complete-consumer-preparation-v4-20261216'
assert request['timeout_seconds']==5700 and request['memory_max_bytes']==3<<30
assert request['cpu_quota_percent']==200 and request['nice']==10 and len(request['stdin'].encode())<1<<20
for key,value in [('controller.py',new),('basis-controller-v3.py',old),('source-payload.json',enc(payload)),('request.json',enc(request))]:write(key,value)
write('whole-original-controller-inverse.json',enc(dict(schema='heptatorch.whole-original206-memory-controller-inverse.v1',
    original=pin(old),derived=pin(new),edits=edits,whole_original_inverse=True,
    original_206_FE_and_cold_calls_preserved=True,original_resource_budgets_unchanged=True,
    original_numerical_expectations_modified=False,new_numerical_qualification=False)))
write('README.md',b'# Fresh original206 attempt with bounded input retention\n\nThe two actual OOM cancellations remain recorded. This successor checks their full physical runtime terminal files and original journal, verifies that no current process refers to the v3 outputs, and uses a new output identity. The original v3 controller is fully recovered by the explicit inverse. All original cold, FE97 and 206 checks and all budgets remain. Only the whole preparation Inputs implementation changes to retain verified immutable snapshots instead of accumulating a second full copy during final reread. Every full file is still physically reread. No native or Torch result is claimed by this request.\n')
print(json.dumps(dict(controller=pin(new),request=pin(enc(request)),payload_bytes=len(request['stdin'].encode()),
                     edits=len(edits),files=len(list(OUT.iterdir())),status='PASS_WHOLE_CONTROLLER_INVERSE_AND_SYNTAX_ONLY')))
