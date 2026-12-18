"""Source-only fresh-output inverse for immutable pair633f ZIP transport."""
import ast, hashlib, json
from pathlib import Path
ROOT=Path("/workspace/scratch/c10d27f434b9/heptatorch-pair633f-custody-recovery-c10d-v1")
OLD=ROOT/"heptatorch-pair633f-zip-transport-c10d-v1/transport.py"
OUT=ROOT/"transport-v2-preparation"
before=b'OUTPUT=Path("/tmp/heptatorch-pair633f-complete-zip-git-transport-c10d-v1")\n'
after=b'OUTPUT=Path("/tmp/heptatorch-pair633f-complete-zip-git-transport-c10d-v2")\n'
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def save(p,b):
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b
def main():
 raw=OLD.read_bytes()
 assert len(raw)==10402 and hashlib.sha256(raw).hexdigest()=="b4a90773aff8f7a765fb3ede1043db034b1b7af29dc31a3334d5322400cc6ef6"
 assert raw.count(before)==1 and after not in raw
 at=raw.index(before);candidate=raw[:at]+after+raw[at+len(before):]
 restored=candidate[:at]+before+candidate[at+len(after):];assert restored==raw
 a,b=ast.parse(raw),ast.parse(candidate);assert len(a.body)==len(b.body)
 changes=[]
 for i,(x,y)in enumerate(zip(a.body,b.body)):
  if ast.dump(x)!=ast.dump(y):
   assert isinstance(x,ast.Assign)and isinstance(y,ast.Assign)
   assert len(x.targets)==len(y.targets)==1 and isinstance(x.targets[0],ast.Name)
   assert x.targets[0].id=="OUTPUT" and ast.dump(x.targets[0])==ast.dump(y.targets[0])
   changes.append(i)
 assert len(changes)==1
 compile(candidate,"existing-file-transport-v2","exec",dont_inherit=True,optimize=0)
 old_failure=json.loads((OLD.parent/"report.json").read_bytes())
 assert old_failure["status"]=="FAIL_EXISTING_FILE_TRANSPORT" and not old_failure["parts"] and not old_failure["metadata_blobs"]
 assert old_failure["natural_rate_before"]["remaining"]==0 and old_failure["natural_rate_before"]["reset"]==1797629261
 assert len(old_failure["processes"])==1 and old_failure["processes"][0]["exit_code"]==0
 request=dict(host="desktop",executable="/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12",
  args=["-I","-S","-B","/tmp/heptatorch-pair633f-complete-zip-git-transport-c10d-v2.py"],cwd="/tmp",env={},
  timeout_seconds=1200,memory_max_bytes=1073741824,cpu_quota_percent=100,nice=10,
  idempotency_key="heptatorch-pair633f-complete-existing-zip-git-transport-c10d-v2")
 proof=dict(schema="heptatorch.pair633f.existing-zip-transport-output-inverse.v2",
  status="PASS_SOURCE_ONLY_FRESH_OUTPUT_COMPLETE_INVERSE",basis=pin(raw),candidate=pin(candidate),inverse=pin(restored),
  edit=dict(offset=at,before=before.decode(),after=after.decode()),changed_assignments=["OUTPUT"],
  unchanged_complete_functions=[n.name for n in a.body if isinstance(n,ast.FunctionDef)],
  original_failed_transport="1a28af4f806-774e-658d",original_archive_job="1a28aefd470-774e-6561",
  original_pair_job="1a28aa46262-774e-633f",old_transport_failure=pin((OLD.parent/"report.json").read_bytes()),
  old_transport_zero_POST_and_zero_ref_writes=True,natural_quota_reset_unix=1797629261,
  same_immutable_archive_path_pin_and_version=True,original_pair_qualified=False,
  transport_executed=False,original_archive_reexecuted=False,binding_reader_executed=False,
  HIA_executed=False,compiler_executed=False,Torch_executed=False)
 assert not OUT.exists();OUT.mkdir()
 save(OUT/"basis-transport.py",raw);save(OUT/"transport.py",candidate)
 for name,value in [("source-inverse.json",proof),("request.json",request)]:
  save(OUT/name,(json.dumps(value,sort_keys=True,indent=2)+"\n").encode())
 print(json.dumps(dict(status=proof["status"],source=pin(candidate),output=str(OUT)),sort_keys=True))
if __name__=="__main__":main()
