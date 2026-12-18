"""Small complete-ZIP transport controls, no original pair or network execution."""
from pathlib import Path
import ast,copy,hashlib,importlib.util,io,json,stat,struct,warnings,zipfile,zlib
HERE=Path(__file__).resolve().parent
old=(HERE/"basis-transport.py").read_bytes();new=(HERE/"transport.py").read_bytes()
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
d=json.loads((HERE/"inverse.json").read_bytes())
assert pin(old)=={k:d["basis"][k] for k in ("bytes","sha256")} and pin(new)=={k:d["candidate"][k] for k in ("bytes","sha256")}
s=old.decode()
for e in d["edits"]:
 assert s.count(e["before"])==1;s=s.replace(e["before"],e["after"])
assert s.encode()==new
for e in reversed(d["edits"]):
 assert s.count(e["after"])==1;s=s.replace(e["after"],e["before"])
assert s.encode()==old
compile(new,"transport.py","exec")
defs=lambda b:{n.name:ast.get_source_segment(b.decode(),n) for n in ast.parse(b).body if isinstance(n,ast.FunctionDef)}
a,b=defs(old),defs(new)
assert set(b)==(set(a)-{"verify_gzip"})|{"verify_zip"}
assert {k for k in set(a)&set(b) if a[k]!=b[k]}=={"need","main"}
sp=importlib.util.spec_from_file_location("whole_zip_transport_control",HERE/"transport.py");M=importlib.util.module_from_spec(sp);sp.loader.exec_module(M)
payload=bytes(range(256))*400+b"end"
files={"execution/data":dict(bytes=len(payload),sha256=hashlib.sha256(payload).hexdigest(),crc32=zlib.crc32(payload),mode=0o640),"execution/empty":dict(bytes=0,sha256=hashlib.sha256(b"").hexdigest(),crc32=0,mode=0o644)}
dirs={"execution/":dict(mode=0o755)}
manifest=json.dumps(dict(source_before=dict(files=files,directories=dirs)),sort_keys=True,indent=2).encode()+b"\n"
mp=(len(manifest),hashlib.sha256(manifest).hexdigest());counts=(4,3,len(payload)+len(manifest))
def entry(name,raw,mode,directory=False):
 i=zipfile.ZipInfo(name,(1980,1,1,0,0,0));i.create_system=3;i.external_attr=((stat.S_IFDIR if directory else stat.S_IFREG)|mode)<<16
 if directory:i.external_attr|=0x10
 i.compress_type=zipfile.ZIP_DEFLATED
 return i,raw
entries=[entry("execution/",b"",0o755,True),entry("execution/data",payload,0o640),entry("execution/empty",b"",0o644),entry("_archive/complete-file-manifest.json",manifest,0o644)]
def pack(rows):
 out=io.BytesIO()
 with zipfile.ZipFile(out,"w")as z:
  with warnings.catch_warnings():
   warnings.simplefilter("ignore")
   for i,raw in rows:z.writestr(i,raw)
 return out.getvalue()
raw=pack(entries);observed=M.verify_zip(raw,mp,counts)
assert observed["members"]==4 and observed["files"]==3 and observed["uncompressed_bytes"]==counts[2]
rows=[dict(name="complete-cross-block-mode-empty-manifest",accepted=True)]
def reject(name,fn):
 try:fn()
 except Exception as e:rows.append(dict(name=name,accepted=False,exception=type(e).__name__,message=str(e)))
 else:raise AssertionError("accepted:"+name)
reject("truncated-eof",lambda:M.verify_zip(raw[:-1],mp,counts))
reject("trailing-eof",lambda:M.verify_zip(raw+b"x",mp,counts))
reject("missing-member",lambda:M.verify_zip(pack(entries[:-1]),mp,counts))
reject("duplicate-member",lambda:M.verify_zip(pack(entries+[entries[-1]]),mp,counts))
reject("manifest-hash",lambda:M.verify_zip(raw,(mp[0],"0"*64),counts))
reject("wrong-total-bytes",lambda:M.verify_zip(raw,mp,(4,3,counts[2]+1)))
changed=copy.deepcopy(entries);changed[1][0].external_attr^=1<<16
reject("wrong-file-mode",lambda:M.verify_zip(pack(changed),mp,counts))
linked=copy.deepcopy(entries);linked[1][0].external_attr=(stat.S_IFLNK|0o640)<<16
reject("symlink-member",lambda:M.verify_zip(pack(linked),mp,counts))
changed_data=copy.deepcopy(entries);i,v=changed_data[1];changed_data[1]=(i,b"x"+v[1:])
reject("whole-file-byte-difference",lambda:M.verify_zip(pack(changed_data),mp,counts))
crc=bytearray(raw);at=crc.find(b"PK\x01\x02");assert at>=0;crc[at+16]^=1
reject("corrupt-central-crc",lambda:M.verify_zip(bytes(crc),mp,counts))
assert len(rows)==11 and sum(r["accepted"] for r in rows)==1
report=dict(status="PASS_COMPLETE_ZIP_TRANSPORT_SOURCE_AND_CONTROLS_ONLY",program=pin(new),whole_basis_inverse=True,positive=1,negative=10,rows=rows,unchanged_complete_definitions=sorted(set(a)&set(b)-{"need","main"}),original_zip_read=False,network_used=False,binding_or_native_executed=False)
(HERE/"controls-report.json").write_bytes((json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(dict(status=report["status"],positive=1,negative=10,report=pin((HERE/"controls-report.json").read_bytes()))))
