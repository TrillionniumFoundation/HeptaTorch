import base64,hashlib,json,pathlib,shutil,subprocess,sys
P=pathlib.Path("/home/qq/HeptaTorch-work/r46-factory13-scoped-package-publication-v1")
V=P/"transport-v2";V.mkdir(exist_ok=False)
N="factory13_legal_inputs_r46_v1";old=P/"repository"/"tools/current_runtime"/N
repo=V/"repository";tool=repo/"tools/current_runtime"/N;art=repo/"artifacts/current_runtime"/N
tool.mkdir(parents=True);art.mkdir(parents=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):
 b=p.read_bytes();return {"path":str(p),"bytes":len(b),"sha256":sha(b)}
def write(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
for name in ["FILES.json","SCOPE.json","README.md","materialize.py"]:shutil.copy2(old/name,tool/name)
old_desc=json.loads((old/"ARCHIVES.json").read_bytes());raw=(P/"factory13-evidence.tar.xz").read_bytes()
assert len(raw)==old_desc["archive"]["bytes"] and sha(raw)==old_desc["archive"]["sha256"]
recovered=[]
for item in old_desc["chunks"]:
 b=raw[item["index"]*46080:item["index"]*46080+item["raw"]["bytes"]]
 assert len(b)==item["raw"]["bytes"] and sha(b)==item["raw"]["sha256"]
 e=base64.b64encode(b)+b"\n";assert len(e)==item["encoded"]["bytes"] and sha(e)==item["encoded"]["sha256"]
 recovered.append({"index":item["index"],"full_raw_and_encoded_inverse":True})
chunks=[]
for i,start in enumerate(range(0,len(raw),393216)):
 b=raw[start:start+393216];e=base64.b64encode(b)+b"\n"
 p=art/"chunks"/("%04d.b64"%i);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(e)
 chunks.append({"index":i,"path":p.relative_to(repo).as_posix(),"raw":{"bytes":len(b),"sha256":sha(b)},
                "encoded":{"bytes":len(e),"sha256":sha(e)}})
desc=dict(old_desc);desc["chunks"]=chunks
write(tool/"ARCHIVES.json",desc)
prov=tool/"provenance";prov.mkdir()
shutil.copy2(old/"ARCHIVES.json",prov/"ORIGINAL_ARCHIVES.json")
shutil.copy2(P/"PREPARATION_REPORT.json",prov/"ORIGINAL_PREPARATION_REPORT.json")
write(prov/"TRANSPORT_INVERSE.json",{"archive_unchanged":True,"complete_original_chunks":recovered,"original_chunks":len(recovered),"publication_chunks":len(chunks),"source_or_evidence_bytes_modified":False})
out=V/"public-v1"
c=subprocess.run([sys.executable,"-I","-B","-S",str(tool/"materialize.py"),"--output",str(out)],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
(V/"stdout.bin").write_bytes(c.stdout);(V/"stderr.bin").write_bytes(c.stderr)
assert c.returncode==0,(c.returncode,c.stderr.decode())
report=json.loads((out/"_MATERIALIZATION.json").read_bytes())
assert report["files"]==2406 and report["payload_bytes"]==570871847 and report["source13_admission_pass"] is False
shutil.copy2(out/"_MATERIALIZATION.json",prov/"PUBLIC_MATERIALIZATION.json")
write(V/"REPORT.json",{"status":"PASS_PUBLIC_EVIDENCE_MATERIALIZATION","entry":pin(tool/"materialize.py"),"manifest":pin(tool/"FILES.json"),
 "archives":pin(tool/"ARCHIVES.json"),"archive":desc["archive"],"public_report":pin(prov/"PUBLIC_MATERIALIZATION.json"),
 "public_files":report["files"],"payload_bytes":report["payload_bytes"],"chunks":len(chunks),
 "original601_chunk_bytes_inverse":True,"native_or_Torch_or_VM_reexecuted":False,"source13_pass":False,"full35_pass":False,"git_refs_written":False})
print(json.dumps(json.loads((V/"REPORT.json").read_bytes()),sort_keys=True))
