import pathlib,json,sys,hashlib,subprocess,os
P=json.load(sys.stdin);R=pathlib.Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch");D=R/"build/original-f64-v6-archive-setup-v1";S=R/"build/original-f64-v6-archive-supervision-v2";D.mkdir(exist_ok=True);S.mkdir(exist_ok=False)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def put(p,b):
 if p.exists():
  assert p.is_file() and p.read_bytes()==b;return
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
before=P["basis"];after=before
for a,b in P["changes"]:assert after.count(a)==1;after=after.replace(a,b,1)
assert after==P["producer"];inverse=after
for a,b in reversed(P["changes"]):assert inverse.count(b)==1;inverse=inverse.replace(b,a,1)
assert inverse==before
put(D/"ARCHIVE-PRODUCER.py",after.encode());put(D/"ARCHIVE-BASIS.py",before.encode());put(D/"README.md",P["readme"].encode())
put(D/"H_PROCESS_RECEIPTS.json",(json.dumps(P["receipts"],sort_keys=True,indent=2)+"\n").encode())
put(D/"QUALIFICATION_SUMMARIES.json",(json.dumps(P["summaries"],sort_keys=True,indent=2)+"\n").encode())
C=D/"recovery-code";C.mkdir(exist_ok=True)
for name,source in sorted(P["codes"].items()):
 assert isinstance(source,str) and name.endswith(".py") and pathlib.Path(name).name==name and name[:-3].replace("_","").isalnum();put(C/name,source.encode())
put(D/"ARCHIVE_SETUP_R1_FAILURE.json",(json.dumps(P["setup_r1_failure"],sort_keys=True,indent=2)+"\n").encode())
put(D/"ARCHIVE_SETUP_R1.py",P["setup_r1_code"].encode());put(D/"ARCHIVE_SETUP_R2.py",P["setup_r2_code"].encode())
binding={"basis":pin(before.encode()),"after":pin(after.encode()),"changes":P["changes"],"complete_inverse":True,"all_archive_integrity_and_restore_logic_unchanged":True}
put(D/"ARCHIVE_BINDING.json",(json.dumps(binding,sort_keys=True,indent=2)+"\n").encode())
argv=[sys.executable,"-I","-S","-B",str(D/"ARCHIVE-PRODUCER.py")];cp=subprocess.run(argv,capture_output=True)
put(S/"stdout",cp.stdout);put(S/"stderr",cp.stderr);put(S/"process.json",(json.dumps({"argv":argv,"exit_code":cp.returncode,"stdout":pin(cp.stdout),"stderr":pin(cp.stderr)},sort_keys=True,indent=2)+"\n").encode())
print(json.dumps({"exit_code":cp.returncode,"stdout":cp.stdout.decode(),"stderr":cp.stderr.decode()},sort_keys=True));raise SystemExit(cp.returncode)
