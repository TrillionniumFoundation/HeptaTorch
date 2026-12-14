import hashlib,json,os,sys,types
from pathlib import Path
os.umask(0o077)
root=Path("/data/heptatorch-1b03-recovery-admission-v2")
root.mkdir(parents=True,exist_ok=False)
payload=json.loads(sys.stdin.read())
for name,source in payload.items():
    path=root/name;path.parent.mkdir(parents=True,exist_ok=True)
    compile(source,str(path),"exec",dont_inherit=True,optimize=0) if name.endswith(".py") else None
    path.write_text(source)
def load(path,name):
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m
first=Path("/home/qian-qi/heptatorch-1b03-sum2-native215-run")
producer=first/"producer"
B=load(producer/"boundary/support.py","boundary215_admission_probe_support")
W=load(root/"driver/worker.py","boundary215_admission_probe_parallel")
A=load(root/"admission.py","boundary215_new_recovery_admission")
inventory=B.document(B.read(first/"producer-manifest.json"))
source,pa=W.adapt(W.read(producer/"boundary/live.py"))
pa.update(driver_files=W.inventory(),frozen_boundary_files=W.verify_frozen(producer))
c=B.context(producer/"core",producer/"profile.py",producer/"inherited")
lines,reference,specs=B.bind_reference("/home/qian-qi/heptatorch-1b03-sum2-boundary/collection-v1",producer/"model.py")
plan=B.batches(specs)
B.save(root/"reference-binding.json",reference)
results=[]
for index,record in [(0,first/"record"),(1,Path("/home/qian-qi/heptatorch-1b03-sum2-native215-parallel/worker-0/record")),(249,Path("/home/qian-qi/heptatorch-1b03-sum2-native215-parallel/worker-0/record"))]:
    result=A.admit(record,plan[index],boundary=B,replay=c.raw_reader,
        producer_files=inventory,parallel_admission=pa,reference_lines=lines)
    B.save(root/("batch-"+str(index).zfill(6)+"-admission.json"),result)
    summary={key:result[key] for key in ("kind","batch","reason")}
    summary["optional_checkpoint_seal"]=result.get("optional_checkpoint_seal")
    results.append(summary)
    print(json.dumps(summary,sort_keys=True),flush=True)
report=dict(schema="heptatorch.boundary215.recovery-admission-readonly-probe.v1",
    admission=B.identity(root/"admission.py"),results=results,native_executed=False,
    pure_numerical_replay_executed=False,original_evidence_mutated=False,
    source=B.identity(first/"producer-manifest.json"),complete_reference=reference,
    status="COMPLETE_READ_ONLY_ORIGINAL_EVIDENCE_ADMISSION_PROBE")
B.save(root/"probe-report.json",report)
print(json.dumps({k:report[k] for k in ("status","admission","native_executed","pure_numerical_replay_executed")},sort_keys=True),flush=True)
