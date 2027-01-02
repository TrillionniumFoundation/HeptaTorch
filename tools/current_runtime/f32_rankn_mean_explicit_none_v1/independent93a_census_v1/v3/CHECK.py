import os,sys,json,hashlib,re,stat,time,resource,signal
from pathlib import Path
R=Path("/home/qq/HeptaTorch-work/precision-rankn-mean-backward-r72-v1/result-v4")
O=Path("/home/qq/HeptaTorch-work/source-meanback93a-static-review-r74-v3")
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def ident(s):return [str(x) for x in (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)]
def read(p,e):
 need(not any(x.is_symlink() for x in (p,*p.parents)),"symlink")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode) and a.st_size==e["bytes"],"size")
  chunks=[]
  while True:
   b=os.read(fd,65536)
   if not b:break
   chunks.append(b)
  raw=b"".join(chunks);q=pin(raw)
  need(all(q[k]==v for k,v in e.items()),"full pin "+str(p))
  need(ident(a)==ident(os.fstat(fd))==ident(p.lstat()),"physical change")
  return raw,ident(a)
 finally:os.close(fd)
def typed(x):
 need(x.startswith(b"(") and x.endswith(b")"),"parameters")
 if x==b"()":return []
 out=[]
 for v in x[1:-1].split(b","):
  pair=v.split(b":");need(len(pair)==2 and all(re.fullmatch(rb"[A-Za-z_][A-Za-z_0-9]*",n) for n in pair),"typed token")
  out.append(pair[0])
 return out
def names(body):
 lines=body.splitlines();h=lines[0];a=h.index(b"(");values=typed(h[a:h.index(b")",a)+1])
 for s in lines[1:]:
  if s.startswith(b"block "):values+=typed(s[s.index(b"("):])
  elif b" = " in s:
   lhs=s.split(b" = ",1)[0].strip()
   if lhs!=b"_":values+=typed(b"("+lhs+b")")
 result=[];seen=set()
 for v in values:
  if v not in seen:seen.add(v);result.append(v)
 return result
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
if os.getpriority(os.PRIO_PROCESS,0)<19:os.nice(19-os.getpriority(os.PRIO_PROCESS,0))
need(os.getpriority(os.PRIO_PROCESS,0)==19,"nice")
t=time.monotonic();need(not O.exists(),"create-only");O.mkdir()
(O/"CHECK.py").write_text(REVIEW_SOURCE)
fixed={"REPORT.json":(63686,"d07e696166c798f615d555456dda9c518b94042645b0fa606b6833e56326f203"),"COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json":(1106361,"3a1897abcc777f3d10e56cafda1ba29ea5cc6add556e666a23e733b3fedab882"),"COMPLETE64_COMPILER_VALUE_NAMES.json":(2184035,"3abf9b0ac1bc4c1fef0a08b3dcc0082c2c96660cf3a53942104c3ae0422ecba4")}
docs={};dv={}
for n,(size,sha) in fixed.items():
 raw,v=read(R/n,{"bytes":size,"sha256":sha});docs[n]=json.loads(raw);dv[n]=v
S=docs["REPORT.json"];Q=docs["COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json"];C=docs["COMPLETE64_COMPILER_VALUE_NAMES.json"]
need(S["status"]=="PASS_COMPLETE113_SOURCE_ONLY","source report")
E={(x["unit"],x["function"]):x for x in C["rows"]};need(len(E)==4780 and len(C["rows"])==4780 and C["limit"]==2048,"census unique")
P=R/"package";rows=Q["all113"];need(len(rows)==113 and len({x["path"] for x in rows})==113,"113 unique")
actual=[]
for base,dirs,files in os.walk(P,followlinks=False):
 need(not any((Path(base)/x).is_symlink() for x in dirs),"dir symlink")
 actual.extend(str((Path(base)/x).relative_to(P)) for x in files)
need(set(actual)=={x["path"] for x in rows},"whole113 inventory")
versions={}
for row in rows:
 b,v=read(P/row["path"],row["after"]);versions[row["path"]]=v
 need((int(v[2])&0o777)==row["mode"],"mode")
seen=set();units=[];blanks=[];maximum=0;digest=hashlib.sha256()
for u in S["all64_units"]:
 raw,v=read(P/u["path"],u["source"]);need(v==versions[u["path"]],"unit version")
 body=None;name=None;defs=decs=blocks=ops=0
 for line_number,line in enumerate(raw.splitlines(keepends=True),1):
  if line.startswith(b"fn "):
   decs+=1;need(body is None,"nested definition")
   if b" entry(" in line.split(b" -> ",1)[1]:body=[line];name=line[3:line.index(b"(")].decode()
  elif body is not None:
   body.append(line);blocks+=line.startswith(b"block ");ops+=b" = " in line
   if line==b"\n":blanks.append({"unit":u["name"],"function":name,"line":line_number})
   if line==b"end\n":
    b=b"".join(body);key=(u["name"],name);need(key in E and key not in seen,"actual definition")
    e=E[key];ordered=names(b);n=len(ordered);h=hashlib.sha256(b"\n".join(ordered)+b"\n").hexdigest()
    need(pin(b)==e["body"],"whole body")
    need(n==e["value_name_count"] and (n-1 if n else None)==e["maximum_index"] and h==e["ordered_value_names_sha256"],"independent ordered names "+str(key))
    need(n<=2048,"name cap");seen.add(key);maximum=max(maximum,n)
    digest.update(u["name"].encode()+b"\0"+name.encode()+b"\0"+h.encode()+b"\n")
    defs+=1;body=None;name=None
 need(body is None,"end EOF")
 need((defs,decs,blocks,ops)==(u["definitions"],u["declarations"],u["blocks"],u["instructions"]),"unit census")
 need(decs<=256 and blocks<=2560 and ops<=8192 and len(raw)<=1048576,"four original unit caps")
 units.append({"name":u["name"],"source":pin(raw),"definitions":defs,"declarations":decs,"blocks":blocks,"instructions":ops})
need(len(units)==64 and seen==set(E) and maximum==2044,"complete64/4780")
for row in rows:need(read(P/row["path"],row["after"])[1]==versions[row["path"]],"113 final identity")
for n,(size,sha) in fixed.items():need(read(R/n,{"bytes":size,"sha256":sha})[1]==dv[n],"evidence final identity")
result={"schema":"heptatorch.independent93a.value-names.v3","status":"PASS_ALL4780_ACTUAL_BODY_NAME_SEQUENCES",
 "input_package":str(P),"source_evidence":fixed,"definitions":len(seen),"maximum_names":maximum,"fixed_limit":2048,"query_margin":4,"all64":units,
 "all113_before_after_physical_equal":True,"all113_pins":[{"path":r["path"],"content":r["after"]} for r in rows],"physical_versions":versions,
 "complete_names_digest":digest.hexdigest(),"original_blank_lines":blanks,
 "blank_line_rejection_preserved":"Name bound PASS does not waive original saved-reply's two extra LF tokens",
 "CPU_seconds_before_final_output":time.process_time(),"wall_seconds_before_final_output":time.monotonic()-t,
 "limits":{"CPU_seconds":10,"wall_seconds":15,"outer_seconds":20,"AS_bytes":268435456,"nice":19},
 "compiler_executed":False,"SOURCE_controller_executed":False,"VM_executed":False,"Torch_executed":False,"native_qualification":False}
raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
with (O/"REPORT.json").open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
need(read(O/"REPORT.json",pin(raw))[0]==raw,"report whole readback")
print(json.dumps({"status":result["status"],"report":pin(raw),"definitions":4780,"maximum_names":maximum,"blank_lines":blanks},sort_keys=True))
