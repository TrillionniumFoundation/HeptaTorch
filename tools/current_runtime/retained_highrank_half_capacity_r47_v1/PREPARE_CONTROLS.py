"""Recover all exact controls for the completed267+93+high196 SOURCE composition.
No SOURCE/model/compiler/linker/Torch/native program is executed by this reader.
"""
import argparse,base64,hashlib,json,os,pathlib,stat,struct,sys
P=pathlib.Path
INPUTS={"bytes":21945,"sha256":"e75d5407bd787bb760372b55f57327eaf302bd633784b7aea2b0e1458273c3e1"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def relative(n):
 need(isinstance(n,str)and n and not n.startswith("/")and"\\"not in n and"\x00"not in n,"relative input member")
 p=P(n);need(p.as_posix()==n and all(x not in("",".","..")for x in p.parts),"canonical member path");return p
def read(p,e=None):
 p=P(p).absolute();need(not any(x.is_symlink()for x in(p,*p.parents)),"nonsymbolic input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link file");b=f.read();z=os.fstat(f.fileno())
 t=p.stat();need(all(getattr(a,k)==getattr(z,k)==getattr(t,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 if e is not None:need(pin(b)==ident(e),"complete input pin "+str(p))
 return b
def put(p,b):
 p=P(p).absolute();need(not p.exists()and not any(x.is_symlink()for x in(p,*p.parents)),"new output")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete restored output");return dict(path=str(p),**pin(b))
def recover(root):
 qraw=read(root/"SOURCE_INPUTS.json",INPUTS);q=json.loads(qraw);seen={str(root/"SOURCE_INPUTS.json"):qraw}
 need(q["schema"]=="r47.composed267.complete-source-controls.v1"and q["logical_control_count"]==58 and q["original_fixed_dependency_count"]==55 and q["original_source_unchanged"]and not q["reference_rerun"],"fixed complete source contract")
 def load(name,e):
  p=root/relative(name);b=read(p,e);seen[str(p)]=b;return b
 originals={}
 for name,e in q["plain_controls"].items():
  relative(name);need(name in q["logical_controls"]and ident(e)==q["logical_controls"][name],"exact original control identity")
  originals[name]=load(e["file"],e)
 need(len(originals)==57 and set(q["logical_controls"])-set(originals)=={q["reference_control"]},"all57 plain controls plus one encoded reference")
 c=json.loads(load(q["reference_codec"]["file"],q["reference_codec"]))
 need(c["schema"]=="r47.exact-line-dictionary.v1"and c["index_encoding"]=="unsigned16-little-endian"and c["original"]==q["logical_controls"][q["reference_control"]],"exact reference encoding identity")
 need(q["reference_transport"]=={c["dictionary"]["path"]:ident(c["dictionary"]),c["index_base64"]["path"]:ident(c["index_base64"])},"all declared transport inputs")
 table_raw=load(c["dictionary"]["path"],c["dictionary"]);table=json.loads(table_raw)
 need(isinstance(table,list)and len(table)==c["unique_lines"]==1090 and all(isinstance(x,str)and x.endswith("\n")and x.count("\n")==1 for x in table)and len(set(table))==len(table),"complete unique original line table")
 encoded=load(c["index_base64"]["path"],c["index_base64"]);need(encoded.endswith(b"\n")and encoded.count(b"\n")==1,"single exact base64 transport line")
 data=base64.b64decode(encoded[:-1],validate=True);need(pin(data)==c["index_bytes"]and len(data)==2*c["line_count"]and c["line_count"]==279005,"complete bounded line-order stream")
 ids=[v[0]for v in struct.iter_unpack("<H",data)];need(all(n<len(table)for n in ids)and set(ids)==set(range(len(table))),"all line indices bounded and every table row used")
 first={};next_id=0
 for n in ids:
  if n not in first:need(n==next_id,"canonical first occurrence order");first[n]=True;next_id+=1
 reference="".join(table[n]for n in ids).encode();need(pin(reference)==c["original"],"entire original reference bytes")
 originals[q["reference_control"]]=reference
 need(set(originals)==set(q["logical_controls"]),"complete58 logical controls")
 for n,b in originals.items():need(pin(b)==q["logical_controls"][n],"all58 complete original identities")
 fixed=json.loads(originals["FIXED_INPUTS.json"]);need(pin(originals["FIXED_INPUTS.json"])==q["source_fixed_inputs"]and len(fixed["files"])==55,"original55 fixed dependencies")
 need(set(fixed["files"])==set(originals)-{"SOURCE.py","FIXED_INPUTS.json","SOURCE_BINDING_INVERSE.json"},"original source dependency closure")
 for n,e in fixed["files"].items():need(pin(originals[n])==e,"all original fixed inputs unchanged")
 need(pin(originals["SOURCE.py"])==q["source_controller"],"unchanged original source entry")
 for p,b in seen.items():need(read(p)==b,"all package inputs stable")
 return q,originals,seen
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"run with -I -S -B and without -O")
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=P);ap.add_argument("--check-only",action="store_true");a=ap.parse_args()
 need(a.check_only!=(a.output is not None),"exactly one recovery mode")
 root=P(__file__).absolute().parent;q,files,seen=recover(root)
 R=dict(schema="r47.composed267.controls-recovery-report.v1",status="PASS_EXACT58_SOURCE_CONTROLS_RECOVERY_ONLY",input_manifest=INPUTS,logical_controls=58,original_fixed_dependencies=55,source_controller=q["source_controller"],all_original_control_bytes_unchanged=True,reference=pin(files[q["reference_control"]]),original_reference_json_reencoded=False,source_gate_reexecuted=False,models_reexecuted=False,compiler_executed=False,native_executed=False,Torch_executed=False,all_inputs={p:pin(b)for p,b in seen.items()})
 if not a.check_only:
  out=a.output.absolute();need(not out.exists()and not any(x.is_symlink()for x in(out,*out.parents))and out!=root and root not in out.parents and out not in root.parents,"fresh separate output");out.mkdir(parents=True)
  R["controls_root"]=str(out/"controls");R["controls"]={n:put(out/"controls"/relative(n),b)for n,b in files.items()}
  need({p.relative_to(out/"controls").as_posix()for p in(out/"controls").rglob("*")if p.is_file()}==set(files),"exact58 output member set")
  rp=put(out/"RECOVERY_REPORT.json",enc(R))
 else:rp=None
 print(json.dumps(dict(status=R["status"],logical_controls=58,original_fixed_dependencies=55,report=rp,source_gate_reexecuted=False,native_executed=False),sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
