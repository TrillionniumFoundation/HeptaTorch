from pathlib import Path
import hashlib,json,stat,subprocess,sys
def need(ok,why):
 if not ok:raise AssertionError(why)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary '+str(p))
 raw=p.read_bytes();b=p.lstat()
 need(all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')) and len(raw)==a.st_size,'stable '+str(p))
 return raw
old=Path('/dev/shm/heptatorch_runtime_adleaf235_artifact_v1')
base=Path('/dev/shm/heptatorch_root_adleaf235_v649');base.mkdir(mode=0o700,exist_ok=False)
out=Path('/tmp/heptatorch_root_adleaf235_v649');out.mkdir(mode=0o700,exist_ok=False)
expected=json.loads("{\"archive\":{\"bytes\":3323858,\"sha256\":\"1cabed5c52e006c2d72a32f708d7393722a06ccc6b6924e7e8746d43072e9460\",\"git_blob_sha1\":\"43f709701420a90c37a537c26e5d9c9235510f4e\"},\"collector\":{\"bytes\":8699,\"sha256\":\"1443a42c78b69d68540d6813081f00d05d86ad821545ca774b77060035fa84d1\",\"git_blob_sha1\":\"a6410bb62899082d7c11c882be88b70363d3aea8\"},\"reader\":{\"bytes\":11205,\"sha256\":\"ca6bacf5517a65c4e69906da3de1306c53c12021c15f89a5e2ea4c8275d8a135\",\"git_blob_sha1\":\"be67fa8bcd1609745b585a145468b5b88b133f47\"}}")
for name,key in [('compact.zip','archive'),('read_compact.py','collector'),('replay_reference.py','reader')]:
 raw=read(old/name);need(pin(raw)==expected[key],'complete exact original '+name)
 with (base/name).open('xb') as f:f.write(raw)
 need(read(base/name)==raw,'complete new local copy')
runs=[]
for script in ['read_compact.py','replay_reference.py']:
 command=[sys.executable,'-I','-S','-B',str(base/script)]
 run=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
 runs.append(dict(command=command,exit_code=run.returncode,stdout=run.stdout.decode(),stderr=run.stderr.decode()))
 with (out/'processes.json').open('w') as f:json.dump(runs,f,sort_keys=True,indent=2);f.write('\n')
 need(run.returncode==0,script+' '+run.stderr.decode())
transport_raw=read(base/'compact-readback-v1/transport-result.json');transport=json.loads(transport_raw)
replay_raw=read(base/'reference-reader-replay-v1/replay-result.json');replay=json.loads(replay_raw)
need(transport['status']=='PASS_ALL_ORIGINAL_COMPACT_BYTES_AND_MEMBER_METADATA' and (transport['logical_members'],transport['regular_files'],transport['regular_bytes'],transport['directories'],transport['symlinks'])==(125,95,29256203,25,5),'all complete archive members')
need(replay['status']=='PASS_UNMODIFIED_ORIGINAL20_READER_AND_EXACT_SUMMARY' and len(replay['complete_new_local_inputs'])==33 and replay['counts']['fields']==45390 and replay['counts']['cases']==20,'entire original20 reader and all33 record bodies')
oldproof=read(old/'reference-reader-replay-v1/complete-original-proof.json');newproof=read(base/'reference-reader-replay-v1/complete-original-proof.json')
need(newproof==oldproof,'whole original proof byte identity')
for name,key in [('compact.zip','archive'),('read_compact.py','collector'),('replay_reference.py','reader')]:
 need(pin(read(base/name))==expected[key],'whole source final recheck')
result=dict(schema='heptatorch.root.original235.complete-archive-and-reader.v649',status='PASS_ALL_ORIGINAL_REFERENCE20_RECORDS',original_archive=expected['archive'],original_collector=expected['collector'],unmodified_original_adapter=expected['reader'],actual_commands=runs,complete_transport=transport,complete_reader=replay,complete_transport_pin=pin(transport_raw),complete_reader_pin=pin(replay_raw),complete_original_proof=pin(newproof),all_original_proof_bytes_equal=True,primary_artifact_requested=False,symlink_targets_followed=False,product_or_Torch_executed=False)
body=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
with (out/'report.json').open('xb') as f:f.write(body)
need(read(out/'report.json')==body,'complete root report')
print(json.dumps(dict(status=result['status'],report=pin(body),members=125,regular_files=95,regular_bytes=29256203,source_records=33,cases=20,product=False),sort_keys=True))
