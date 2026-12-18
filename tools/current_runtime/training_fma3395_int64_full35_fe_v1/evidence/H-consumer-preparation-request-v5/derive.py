#!/usr/bin/env python3
import ast
import hashlib
import json
from pathlib import Path

WORK=Path(__file__).resolve().parent
OLD=WORK/'H-consumer-preparation-request-v4'
OUT=WORK/'H-consumer-preparation-request-v5'
OUT.mkdir(exist_ok=False)
NS='tools/current_runtime/training_fma3395_int64_full35_fe_v1'
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def write(name,raw):
    with (OUT/name).open('xb') as f:f.write(raw)
old=(OLD/'controller.py').read_bytes()
need_pin=dict(bytes=28310,sha256='d2531a18')
request=json.loads((OLD/'request.json').read_bytes())
assert request['args'][-1].encode()==old
payload=json.loads(request['stdin']);text=old.decode();edits=[]
def change(before,after,label):
    global text
    assert text.count(before)==1,(label,text.count(before))
    assert after not in text,label
    text=text.replace(before,after,1);edits.append(dict(label=label,before=before,after=after))
change('OUT=Path("/tmp/HeptaTorch-I64-full35-consumer-preparation-v4")',
       'OUT=Path("/tmp/HeptaTorch-I64-full35-consumer-preparation-v5")','fresh independent attempt output')
change('PREPARED=Path("/tmp/HeptaTorch-I64-full35-consumer-prepared-v4")',
       'PREPARED=Path("/tmp/HeptaTorch-I64-full35-consumer-prepared-v5")','fresh independent prepared output')
change('payload["schema"]=="heptatorch.actual3395fma-I64.complete-original206-consumer-request.v4"',
       'payload["schema"]=="heptatorch.actual3395fma-I64.complete-original206-consumer-request.v5"','declared bridge request schema')
anchor='    report["prior_consumer_failure"]=previous;save()\n'
addition='''    FE_previous=payload["prior_v4_FE_failure"]
    terminal=json.loads(FE_previous["authority"])
    need(terminal["job_id"]=="1a2892cc466-774e-54f3" and terminal["state"]=="failed"
         and terminal["exit_code"]==1 and terminal["output_complete"] is True
         and terminal["output_durable"] is True and terminal["cancelled"] is False
         and terminal["timed_out"] is False,"the actual failed v4 identity is retained")
    preserved={}
    for expected in FE_previous["files"]:
        prior_raw,prior_row=physical(Path(expected["path"]))
        need(prior_raw==expected["text"].encode()
             and pin(prior_raw)=={k:expected[k] for k in ("bytes","sha256")},
             "complete original v4 process/source/FE failure input unchanged")
        inputs[expected["path"]]=prior_row;preserved[expected["path"]]=prior_row
    need(any(json.loads(x["text"]).get("exit_code")==0 for x in FE_previous["files"]
             if x["path"].endswith("prepare-original206/process.json")),
         "original206 succeeded in v4 before the separate FE source failure")
    prior_gzip,prior_row=physical(Path(FE_previous["full_FE_gzip"]["path"]))
    need(pin(prior_gzip)=={k:FE_previous["full_FE_gzip"][k] for k in ("bytes","sha256")},
         "every byte of the entire original failed FE report archive")
    need(pin(gzip.decompress(prior_gzip))==FE_previous["complete_FE_report"],
         "entire original FE failure report length/SHA and gzip CRC")
    inputs[FE_previous["full_FE_gzip"]["path"]]=prior_row
    report["prior_v4_FE_failure"]=dict(authority=terminal,physical_originals=preserved,
        complete_FE_report=FE_previous["complete_FE_report"],original206_retains_PASS=True,
        original_FE_retains_FAIL=True,original33_not_executed=True,original35_not_qualified=True)
    save()
'''
change(anchor,anchor+addition,'entire real v4 success and FE failure are retained and physically checked')
anchor='        report["complete_input_retention_sources"]=memory_copies;save()\n'
addition='''        FE_sources=payload["FE_sources"]
        need(set(FE_sources)==REPLACE_NAMES,"complete closed independent FE bridge source set")
        FE_copies={}
        for name,want in FE_sources.items():
            need(Path(name).name==name and want["mode"]==0o644,"complete bridge filename and mode")
            raw=want["content"].encode();need(pin(raw)=={k:want[k] for k in ("bytes","sha256")},"whole bridge source bytes")
            path=ROOT/"tools/current_runtime/training_fma3395_int64_full35_fe_v1"/name
            row=write(path,raw,existing=True);inputs[str(path)]=row;FE_copies[name]=row
            if name.endswith(".py"):compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
        report["complete_I64_FE_sources"]=FE_copies;save()
'''
sources={p.name:dict(**pin(p.read_bytes()),content=p.read_text(),mode=0o644)
         for p in sorted((WORK/'repository'/NS).iterdir()) if p.is_file()}
assert len(sources)==16
addition=addition.replace('REPLACE_NAMES',repr(set(sources)))
change(anchor,anchor+addition,'every bridge source is create-only or whole-identical')
anchor='        cold_entry=ROOT/CURRENT_PACKAGE/"profile.py"\n'
addition='''        FE_package=ROOT/"tools/current_runtime/training_fma3395_int64_full35_fe_v1"
        stage("complete-I64-FE-source",[sys.executable,"-I","-S","-B",str(FE_package/"check_source.py"),
              "--output",str(OUT/"I64-FE-source-proof")],60)
        for name in ("prepare_execution.py","read_actual_fe.py"):
            stage("help-I64-FE-"+name[:-3],[sys.executable,"-I","-S","-B",str(FE_package/name),"--help"],30)
'''
change(anchor,addition+anchor,'whole bridge/preparer/reader source checks before physical admission')
change('        stage("prepare-original206",[sys.executable,"-I","-S","-B",str(memory_package/"prepare_execution.py"),\n',
       '        stage("prepare-original206",[sys.executable,"-I","-S","-B",str(FE_package/"prepare_execution.py"),\n',
       'complete original memory preparer plus explicit FE bridge source successor')
change('        stage("complete-original-FE97-and29-cold",[sys.executable,"-I","-S","-B",str(ROOT/CURRENT_PACKAGE/"read_actual_fe.py"),\n',
       '        stage("complete-original-FE97-and29-cold",[sys.executable,"-I","-S","-B",str(FE_package/"read_actual_fe.py"),\n',
       'full FE physical reader with actual first-build pin and transitive proof assertions')
ast.parse(text)
inverse=text
for edit in reversed(edits):
    assert inverse.count(edit['after'])==1
    inverse=inverse.replace(edit['after'],edit['before'],1)
assert inverse.encode()==old
payload['schema']='heptatorch.actual3395fma-I64.complete-original206-consumer-request.v5'
payload['prior_v4_FE_failure']=json.loads((WORK/'v4-FE-history-for-successor.json').read_bytes())
payload['FE_sources']=sources
payload['profile_arguments']=[x.replace('/tmp/HeptaTorch-I64-full35-consumer-preparation-v4/',
                                      '/tmp/HeptaTorch-I64-full35-consumer-preparation-v5/') for x in payload['profile_arguments']]
request['args'][-1]=text;request['stdin']=json.dumps(payload,separators=(',',':'),ensure_ascii=False)
request['idempotency_key']='heptatorch-I64-full35-complete-consumer-preparation-v5-20261216'
assert request['timeout_seconds']==5700 and request['memory_max_bytes']==3<<30
assert request['cpu_quota_percent']==200 and request['nice']==10 and len(request['stdin'].encode())<1<<20
for name,raw in [('controller.py',text.encode()),('basis-controller-v4.py',old),('request.json',enc(request)),('source-payload.json',enc(payload))]:write(name,raw)
write('whole-original-controller-inverse.json',enc(dict(schema='heptatorch.whole-original206-I64-FE-controller-inverse.v1',
    basis=pin(old),candidate=pin(text.encode()),edits=edits,whole_original_inverse=True,
    original_cold_206_FE_calls_preserved=True,resource_budgets_unchanged=True,original_failures_retained=True,
    native_executed=False,Torch_executed=False,original33_executed=False,original35_qualified=False)))
write('README.md',b'# Fresh complete206 and FE continuation\n\nThis request preserves the actual v4 complete206 PASS and full FE failure, verifies all original physical evidence, adds the complete new bridge source set, and executes the original cold, complete206 and full FE reader in fresh outputs. All original budgets, process/EOF conditions, source inverses and numerical obligations remain. No old job is replayed or modified.\n')
print(json.dumps(dict(controller=pin(text.encode()),request=pin(enc(request)),payload_bytes=len(request['stdin'].encode()),
                     inverse_edits=len(edits),files=6,status='PASS_COMPLETE_CONTROLLER_INVERSE_AND_SYNTAX_ONLY'),sort_keys=True))
