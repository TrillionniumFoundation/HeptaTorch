import ast,base64,difflib,gzip,hashlib,importlib.util,json,os,re,stat,sys
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["root"]);P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watched={};outputs={}
if not(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):raise SystemExit("isolated unoptimized")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def oid(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ph(p):return{k:str(getattr(p.stat(),k))for k in P}
def read(row):
 p=Path(row["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute nonsymlink input");a=ph(p);s=p.stat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"single regular input");b=p.read_bytes();need(pin(b)=={k:row[k]for k in("bytes","sha256")}and ph(p)==a,"complete input");need(row.get("physical",a)==a,"recorded physical identity changed");state={**pin(b),"physical":a};need(str(p)not in watched or watched[str(p)]==state,"input changed");watched[str(p)]=state;return b
need(not O.exists()and not any(x.is_symlink()for x in(O,*O.parents)),"fresh output");O.mkdir(mode=0o700)
def put(rel,b):
 p=O/rel;need(not Path(rel).is_absolute()and ".."not in Path(rel).parts,"relative output")
 missing=[];cur=p.parent
 while not cur.exists():missing.append(cur);cur=cur.parent
 for d in reversed(missing):d.mkdir(mode=0o700)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete write");f.flush();os.fsync(f.fileno())
 p.chmod(0o600);need(p.read_bytes()==b,"complete readback");r={"path":str(p),**pin(b),"git_blob":oid(b),"physical":ph(p)};outputs[str(p)]=r;return r
put("run.py",q["script"].encode());put("request.json",js(q))

source=Path(q["basis"]);base={}
for rel,expected in sorted(q["files"].items()):base[rel]=read({"path":str(source/rel),**expected})
B=source/"tools/current_runtime/build.py";spec=importlib.util.spec_from_file_location("fixed_f32_plainleaf_source_builder",B);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
need(m.LIMITS==q["limits"],"all14 limits unchanged")
R="tools/current_runtime/source/";runtime=base[R+"runtime.hepta"];original_defs=m.parse_source(runtime)["definitions"];need(len(original_defs)==3935,"complete baseline3935")
tag_census={}
for tag in(65071,65072,65073):
 pattern=re.compile(rb"(?<![A-Za-z0-9_])(?:"+str(tag).encode()+b"|0x"+format(tag,"x").encode()+rb")(?![A-Za-z0-9_])",re.I)
 found={rel:len(pattern.findall(raw))for rel,raw in base.items()if rel.endswith(".hepta")and pattern.search(raw)}
 for name,expected in q["client"].items():
  p=Path(q["client_root"])/name;b=read({"path":str(p),**expected})
  if pattern.search(b):found["client/"+name]=len(pattern.findall(b))
 need(not found,"diagnostic code collision "+str(tag));tag_census[str(tag)]=found
receipts={}
for label,item in q["variants"].items():
 old=item["old"].encode();new=item["new"].encode();name=item["name"]
 need(original_defs[name]==old,"exact original whole function")
 forward=old
 for e in item["edits"]:need(forward.count(e["old"].encode())==1,"unique old literal");forward=forward.replace(e["old"].encode(),e["new"].encode())
 need(forward==new,"exact forward edits")
 backward=new
 for e in reversed(item["edits"]):need(backward.count(e["new"].encode())==1,"unique new literal");backward=backward.replace(e["new"].encode(),e["old"].encode())
 need(backward==old,"exact whole-body inverse")
 next_files=dict(base);next_files[R+"runtime.hepta"]=runtime.replace(old,new);need(runtime.count(old)==1,"unique runtime whole function")
 matched=[]
 manifest=json.loads(base[R+"manifest.json"],object_pairs_hook=m.unique_object)
 for row in manifest["units"]:
  rel=R+row["path"];raw=base[rel];unit=m.parse_source(raw,unit=True)
  if name in unit["definitions"]:
   need(row["name"]not in m.SUPPORT and unit["definitions"][name]==old and raw.count(old)==1,"one exact core provider")
   changed=raw.replace(old,new);next_files[rel]=changed;row["sha256"]=pin(changed)["sha256"];matched.append(rel)
 need(len(matched)==1,"one changed core unit")
 parsed=m.parse_source(next_files[R+"runtime.hepta"]);need(set(parsed["definitions"])==set(original_defs),"same3935 function set")
 need([n for n in original_defs if original_defs[n]!=parsed["definitions"][n]]==[name],"only one body changed")
 need(m.CALL.findall(old)==m.CALL.findall(new),"all call occurrences and order unchanged")
 for n,b in parsed["definitions"].items():
  hdr=m.HEADER.match(b);entry=hdr[5][6:-1];start=re.search(rb"^block "+re.escape(entry)+rb"\(([^\n]*)\)$",b,re.M);need(start and start[1]==hdr[2],"function/entry exact parameter names and types "+n)
 manifest["name"]+="-f32-plainleaf-"+label+"-r40-v1";manifest["runtime"].update(sha256=pin(next_files[R+"runtime.hepta"])["sha256"],**{k:parsed[k]for k in("functions","blocks","instructions")})
 next_files[R+"manifest.json"]=js(manifest)
 prefix=label+"/"
 for rel,raw in sorted(next_files.items()):put(prefix+"candidate/"+rel,raw)
 put(prefix+"changes/old/"+name+".hepta",old);put(prefix+"changes/new/"+name+".hepta",new);put(prefix+"changes/literal-edits.json",js(item["edits"]))
 patches=[]
 for rel in sorted(base):
  if base[rel]!=next_files[rel]:
   put(prefix+"inverse/"+rel,base[rel]);patches.extend(difflib.unified_diff(base[rel].decode().splitlines(True),next_files[rel].decode().splitlines(True),"a/"+rel,"b/"+rel))
 put(prefix+"source.patch","".join(patches).encode())
 def bind(p,expected=None):
  raw=p.read_bytes();need(expected is None or pin(raw)["sha256"]==expected,"exact new source SHA");return raw
 emitted,units,summary=m.check_sources(manifest,O/prefix/"candidate/tools/current_runtime/source",bind)
 need(summary["functions"]==3935 and len(units)==40,"exact3935 and40units")
 ext=sum(1 for entry,raw,u in units for body in u["definitions"].values()for callee in m.CALL.findall(body)if callee.decode()not in u["definitions"])
 need(ext==32765,"same support-inclusive32765calls")
 inverse={}
 for rel,raw in next_files.items():
  recovered=base[rel]if rel==R+"manifest.json"else raw.replace(new,old)if rel==R+"runtime.hepta"or rel in matched else raw
  need(recovered==base[rel],"complete44file inverse "+rel);inverse[rel]=pin(recovered)
 for rel in("units/owners.hepta","units/rng03.hepta"):need(next_files[R+rel]==base[R+rel],"support exact")
 variant_outputs={p:{k:r[k]for k in("bytes","sha256","physical")}for p,r in outputs.items()if p.startswith(str(O/label)+"/")or p in(str(O/"run.py"),str(O/"request.json"))}
 for p,r in watched.items():need(ph(Path(p))==r["physical"]and pin(Path(p).read_bytes())=={k:r[k]for k in("bytes","sha256")},"source input unchanged")
 report={"schema":"heptatorch.f32-plainleaf-wholebody-source.r40.v1","status":"PASS_COMPLETE_SOURCE_BODY_DAG_LIMITS_AND_INVERSE","diagnostic_only":label=="diagnostic","runtime_qualified":False,"target":summary,"runtime":pin(emitted),"manifest":pin(next_files[R+"manifest.json"]),"source_external_calls_including_support":ext,"functions_unchanged":3934,"modified_functions":[name],"added_functions":[],"all14_limits_unchanged":True,"limits":q["limits"],"changed_units":matched,"complete44_file_inverse":inverse,"all_function_header_entry_parameters_equal":True,"source_call_sequences_exact":True,"diagnostic_code_census":tag_census,"source_inputs_and_outputs_nine_fields_required":True,"inputs":watched,"outputs":variant_outputs}
 sr=put(prefix+"source-report.json",js(report))
 driver=put(prefix+"cold-invocation-v1/cold_driver.py",q["cold_driver"].encode())
 d={"root":str(O/label),"source_report":{k:sr[k]for k in("path","bytes","sha256")},"recovery":q["helpers"],"check":q["check"],"supervisor":q["supervisor"],"elf_inspector":q["elf_inspector"],"limits":q["limits"],"runtime":{**pin(emitted),**{k:summary[k]for k in("functions","blocks","instructions")}},"manifest":pin(next_files[R+"manifest.json"]),"units":40,"source_external_calls":ext}
 cfg=put(prefix+"cold-invocation-v1/input.json",js(d))
 receipts[label]={"source_report":sr,"cold_driver":driver,"cold_input":cfg,"runtime":report["runtime"],"manifest":report["manifest"],"target":{k:summary[k]for k in("functions","blocks","instructions")},"external_calls":ext,"changed_units":matched}
r=put("report.json",js({"schema":"heptatorch.f32-plainleaf-source-candidates.r40.v1","status":"PASS_SOURCE_ONLY_DIAGNOSTIC_AND_REPAIR","variants":receipts,"source_rejection_guards_preserved":True,"diagnostic_added_calls":0,"repair_added_calls":0,"native_executed":False,"Torch_executed":False}))
print(json.dumps({"status":"PASS_SOURCE_ONLY_DIAGNOSTIC_AND_REPAIR","report":r,"variants":receipts},sort_keys=True),flush=True)
