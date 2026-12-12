#!/usr/bin/env python3
"""Create a bounded code/result increment with exact selected-file restoration."""
import base64,gzip,hashlib,io,json,os,stat,subprocess,sys,tarfile,zlib
from pathlib import Path,PurePosixPath
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def js(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def need(x,m):
 if not x:raise AssertionError(m)
def raw(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode),"regular source "+str(p));b=p.read_bytes();z=p.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(z) and len(b)==a.st_size,"stable source "+str(p));return b,stat.S_IMODE(a.st_mode)
def safe(name):
 p=PurePosixPath(name);need(not p.is_absolute() and ".."not in p.parts and str(p)==name and bool(p.parts),"safe relative path");return p
def write(p,b,mode=0o644):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 os.chmod(p,mode)
RESTORE=r'''#!/usr/bin/env python3
import argparse,base64,hashlib,json,os,stat,tarfile,io,zlib
from pathlib import Path,PurePosixPath
def need(x,m):
 if not x:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def safe(s):
 p=PurePosixPath(s);need(not p.is_absolute()and".."not in p.parts and str(p)==s,"unsafe path");return p
def main(a):
 root=a.root.resolve();c=json.loads((root/"complete-selected-originals.json").read_bytes());d=c["archive"]
 chunks=[]
 for row in d["parts"]:
  b=(root/row["path"]).read_bytes();need(len(b)==row["text_bytes"]and sha(b)==row["text_sha256"],"part text")
  x=base64.b64decode(b,validate=True);need(len(x)==row["raw_bytes"]and sha(x)==row["raw_sha256"],"part raw");chunks.append(x)
 packed=b"".join(chunks);need(len(packed)==d["bytes"]and sha(packed)==d["sha256"],"whole archive")
 decoder=zlib.decompressobj(31);unpacked=decoder.decompress(packed)+decoder.flush()
 need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"one complete gzip member")
 expected={m["sha256"]:m["bytes"]for m in c["members"]};objects={}
 with tarfile.open(fileobj=io.BytesIO(unpacked),mode="r:")as t:
  for item in t:
   need(item.isfile()and item.name.startswith("objects/")and item.name.count("/")==1,"regular CAS member")
   h=item.name.split("/")[1];need(h in expected and h not in objects and item.size==expected[h],"exact CAS census")
   b=t.extractfile(item).read();need(len(b)==expected[h]and sha(b)==h,"complete CAS bytes");objects[h]=b
 need(set(objects)==set(expected),"all CAS present");a.output.mkdir(parents=True,exist_ok=False);seen=set()
 for m in c["members"]:
  name=m["archive_path"];safe(name);need(name not in seen,"duplicate original");seen.add(name)
  p=a.output/name;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(objects[m["sha256"]])
  os.chmod(p,m["mode"]);s=p.lstat()
  need(stat.S_ISREG(s.st_mode)and stat.S_IMODE(s.st_mode)==m["mode"]and len(p.read_bytes())==m["bytes"]and sha(p.read_bytes())==m["sha256"],"complete restore")
 actual={p.relative_to(a.output).as_posix()for p in a.output.rglob("*")if p.is_file()}
 need(actual==seen,"restored complete census")
 print(json.dumps({"status":"PASS_COMPLETE_SELECTED_RESTORE","members":len(seen),"objects":len(objects),"bytes":sum(m["bytes"]for m in c["members"])},sort_keys=True))
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);main(p.parse_args())
'''
class Packet:
 def __init__(self,out,production,evidence,title):
  self.out=Path(out);self.production=production;self.evidence=evidence;self.title=title
  self.members=[];self.objects={};self.paths=set();self.direct={};self.external=[];self.source_rows=[]
 def add(self,path,name,expected=None,publication=None):
  p=Path(path);b,mode=raw(p);safe(name)
  if expected:
   need(len(b)==expected["bytes"]and sha(b)==expected["sha256"],"pinned complete source "+str(p))
   if "mode"in expected:need(mode==expected["mode"],"pinned mode "+str(p))
  need(name not in self.paths,"unique selected path "+name);self.paths.add(name)
  m=dict(archive_path=name,source_path=str(p),bytes=len(b),sha256=sha(b),mode=mode)
  self.members.append(m);self.objects.setdefault(m["sha256"],b);self.source_rows.append(m)
  if publication:
   safe(publication);need(publication not in self.direct,"unique publication path");b.decode("utf-8");self.direct[publication]=b
  return m
 def text(self,name,content):
  p=self.evidence+"/"+name;safe(p);need(p not in self.direct,"unique generated path");self.direct[p]=content.encode()if isinstance(content,str)else content
 def external_file(self,path,expected=None,reason="not selected; complete physical bytes remain external"):
  p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode),"regular external source")
  h=hashlib.sha256();n=0
  with p.open("rb")as f:
   while True:
    chunk=f.read(1024*1024)
    if not chunk:break
    n+=len(chunk);h.update(chunk)
  z=p.lstat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns,a.st_mode)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns,z.st_mode)and n==a.st_size,"stable external source")
  if expected:need(n==expected["bytes"]and h.hexdigest()==expected["sha256"],"external full identity "+str(p))
  m=dict(path=str(p),bytes=n,sha256=h.hexdigest(),mode=stat.S_IMODE(a.st_mode),reason=reason);self.external.append(m);return m
 def finish(self,readme,result):
  need(not self.out.exists(),"create-only packet");self.out.mkdir(parents=True)
  need(sum(x["bytes"]for x in self.members)<=128*1024*1024,"selected metadata bound")
  stream=io.BytesIO()
  with gzip.GzipFile(fileobj=stream,mode="wb",mtime=0,filename="",compresslevel=9)as gz:
   with tarfile.open(fileobj=gz,mode="w|",format=tarfile.PAX_FORMAT)as t:
    for h,b in sorted(self.objects.items()):
     ti=tarfile.TarInfo("objects/"+h);ti.size=len(b);ti.mode=0o400;ti.uid=ti.gid=0;ti.mtime=0
     t.addfile(ti,io.BytesIO(b))
  packed=stream.getvalue();write(self.out/"selected-originals.tar.gz",packed,0o444)
  parts=[]
  for k,start in enumerate(range(0,len(packed),180000)):
   x=packed[start:start+180000];b=base64.b64encode(x);n="selected-cas/part-%04d.b64"%k
   self.text(n,b);parts.append(dict(path=n,raw_bytes=len(x),raw_sha256=sha(x),text_bytes=len(b),text_sha256=sha(b)))
  catalog=dict(schema="heptatorch.selected-code-result-cas.v1",title=self.title,members=self.members,
    archive=dict(bytes=len(packed),sha256=sha(packed),git_blob_sha1=git(packed),parts=parts),
    complete_selected_originals_restorable=True,complete_all_runtime_evidence_offline=False,
    external=self.external)
  self.text("complete-selected-originals.json",js(catalog));self.text("restore_selected.py",RESTORE)
  self.text("README.md",readme);self.text("RESULTS.json",js(result))
  payload=self.out/"payload"
  for p,b in sorted(self.direct.items()):write(payload/p,b)
  ev=payload/self.evidence
  cp=subprocess.run([sys.executable,"-I","-S","-B",str(ev/"restore_selected.py"),"--root",str(ev),"--output",str(self.out/"restored-selected")],env={},capture_output=True,timeout=600)
  write(self.out/"restore.stdout",cp.stdout);write(self.out/"restore.stderr",cp.stderr)
  need(cp.returncode==0 and not cp.stderr,"actual selected archive restore")
  restoration=json.loads(cp.stdout)
  for m in self.source_rows:
   current,mode=raw(m["source_path"]);restored,rm=raw(self.out/"restored-selected"/m["archive_path"])
   need(current==restored and mode==rm==m["mode"]and sha(current)==m["sha256"],"complete live and restored bytes/mode "+m["source_path"])
  files=[];entries=[]
  for p in sorted(payload.rglob("*")):
   if p.is_file():
    b,mode=raw(p);rel=p.relative_to(payload).as_posix();modegit="100755"if mode&0o111 else"100644"
    files.append(dict(path=rel,bytes=len(b),sha256=sha(b),git_blob_sha1=git(b),mode=modegit,physical_path=str(p)))
    entries.append(dict(path=rel,mode=modegit,type="blob",content=b.decode("utf-8")))
  manifest=dict(schema="heptatorch.code-result-publication.v1",title=self.title,files=files,
    selected_originals=len(self.members),selected_original_bytes=sum(m["bytes"]for m in self.members),
    external_files=len(self.external),complete_all_runtime_evidence_offline=False)
  mb,tb=js(manifest),js(entries);need(len(tb)<=16*1024*1024,"inline tree under16MiB")
  write(self.out/"manifest.json",mb);write(self.out/"tree-entries.json",tb)
  report=dict(schema="heptatorch.code-result-package-report.v1",status="PASS_COMPLETE_SELECTED_CODE_RESULTS_AND_PHYSICAL_ROUNDTRIP",
    title=self.title,publication=str(self.out),production_files=sum(p.startswith(self.production+"/")for p in self.direct),
    payload_files=len(files),payload_bytes=sum(f["bytes"]for f in files),selected_originals=len(self.members),
    selected_original_bytes=sum(m["bytes"]for m in self.members),cas_objects=len(self.objects),
    archive_bytes=len(packed),archive_sha256=sha(packed),archive_git_blob_sha1=git(packed),
    restore=restoration,all_selected_live_bytes_modes_equal=True,
    manifest=dict(path=str(self.out/"manifest.json"),bytes=len(mb),sha256=sha(mb)),
    tree=dict(path=str(self.out/"tree-entries.json"),bytes=len(tb),sha256=sha(tb)),
    complete_all_runtime_evidence_offline=False,no_native_reference_source_gate_reexecuted=True,
    no_git_mutation=True,external_files=len(self.external))
  rb=js(report);write(self.out/"report.json",rb)
  indexes=[]
  for label,b in (("manifest",mb),("tree",tb),("report",rb)):
   compressed=zlib.compress(b,9);rows=[];d=self.out/"transport"/label
   for k,start in enumerate(range(0,len(compressed),45000)):
    x=compressed[start:start+45000];enc=base64.b64encode(x);p=d/("part-%04d.b64"%k);write(p,enc)
    rows.append(dict(index=k,path=str(p),raw_bytes=len(x),raw_sha256=sha(x),text_bytes=len(enc),text_sha256=sha(enc)))
   index=dict(schema="heptatorch.complete-zlib-base64-transport.v1",source_path=str(self.out/(("tree-entries"if label=="tree"else label)+".json")),
    source_bytes=len(b),source_sha256=sha(b),compressed_bytes=len(compressed),compressed_sha256=sha(compressed),parts=rows)
   ib=js(index);write(d/"index.json",ib);indexes.append(dict(path=str(d/"index.json"),bytes=len(ib),sha256=sha(ib),parts=len(rows)))
  write(self.out/"transport-indexes.json",js(indexes));print(json.dumps(report,sort_keys=True),flush=True)
