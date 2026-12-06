import hashlib,importlib.util,json,os,resource,sys
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
root=Path("/home/qian-qi/heptatorch-work-20261204");repo=root/"heptatorch-float-arg-axis"
source=(root/"unified848-preserve-rog-v1/aggregate.hepta").read_bytes()
assert hashlib.sha256(source).hexdigest()=="7c694aa22f70e7d9ed4f044fce73ad0e56d730b37fd8a38b3c5a3cd4a8165157"
for name in (b"tget",b"typed_load",b"logical_truth"):
    start=source.index(b"\nfn "+name+b"(")+1;end=source.index(b"\nend\n",start)+5
    raw=source[start:end]
    print(json.dumps({"function":name.decode(),"sha256":hashlib.sha256(raw).hexdigest(),"source":raw.decode()}),flush=True)
wirepath=repo/"tests/integer_tensor_review/wire/protocol.py"
assert hashlib.sha256(wirepath.read_bytes()).hexdigest()=="7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
spec=importlib.util.spec_from_file_location("float_arg_parent_wire",wirepath);wire=importlib.util.module_from_spec(spec);spec.loader.exec_module(wire)
out=root/"float-arg-parent-wire-v1";out.mkdir(exist_ok=False)
candidate=root/"unified848-preserve-rog-v1/native/heptatorch"
assert hashlib.sha256(candidate.read_bytes()).hexdigest()=="621e7d9288dbe2254425f104821bd9eafd9329aa84955bfbd4d09e344e250458"
session=wire.Session(candidate,directory=out/"native")
token=session.run([wire.tensor((2,3),(1.0,-2.0,3.0,4.0,5.0,-6.0))])[0]["value"]
rows=[]
for arg in (0,1,token):
    for mode in (0,1):
        for reserved in (0,1):
            packet=wire.packet([(139,arg,-1,1,mode,0,0,reserved)])
            before=session.owner();raw=session.exchange(packet);after=session.owner()
            status,records=wire.parse(raw)
            assert status==4 and records==[] and before==after
            rows.append({"token":arg,"mode":mode,"reserved":reserved,"native_status":status,"owner_sha256":hashlib.sha256(before["bytes"]).hexdigest(),"response_sha256":hashlib.sha256(raw).hexdigest(),"full_owner_unchanged":True})
session.run([(41,token)]);session.finish()
report={"status":"BASELINE_UNKNOWN_OPCODE_CONFIRMED","native_executed":True,"opcode":139,"candidate_sha256":hashlib.sha256(candidate.read_bytes()).hexdigest(),"source_sha256":hashlib.sha256(source).hexdigest(),"cases":len(rows),"rows":rows}
raw=(json.dumps(report,indent=2,sort_keys=True)+"\n").encode();(out/"baseline.json").write_bytes(raw)
print(json.dumps({"status":report["status"],"cases":len(rows),"report_sha256":hashlib.sha256(raw).hexdigest()}),flush=True)
