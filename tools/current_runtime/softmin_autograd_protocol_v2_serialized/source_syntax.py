#!/usr/bin/env python3
"""Whole function SSA, branch and call ABI checks; no execution claims."""
import hashlib,json,re,stat
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,pin=None):
 st=p.lstat();need(stat.S_ISREG(st.st_mode) and st.st_nlink==1,"regular single-link input")
 raw=p.read_bytes();end=p.lstat()
 need((st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns)==(end.st_dev,end.st_ino,end.st_size,end.st_mtime_ns,end.st_ctime_ns),"stable whole bytes")
 need(len(raw)==st.st_size and(pin is None or sha(raw)==pin),"input pin "+str(p));return raw
def save(p,x):
 with p.open("x",encoding="utf-8") as f:json.dump(x,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def split(raw):
 ms=list(re.finditer(rb"(?ms)^fn (\w+)\([^\n]*\n.*?^end\n",raw));d={m[1].decode():m[0] for m in ms}
 need(len(ms)==len(d),"unique complete functions");return d
def validate(raw,selected):
 funcs=split(raw);sigs={}
 for name,body in funcs.items():
  line=body.decode().splitlines()[0];a=re.fullmatch(r"fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\([^)]*\) entry\((\w+)\)",line)
  need(a is not None,"complete function signature "+name)
  sigs[name]=([x.split(":")[1] for x in a[2].split(",")] if a[2] else [],a[3])
 checks={}
 for name in selected:
  body=funcs[name].decode();head=body.splitlines()[0];entry=re.search(r"entry\((\w+)\)",head)[1]
  blocks={m[1]:(m[2].split(",") if m[2] else [],[x.strip() for x in m[3].splitlines() if x.strip()]) for m in re.finditer(r"(?ms)^block (\w+)\(([^)]*)\)\n(.*?)(?=^block |^end\n)",body)}
  need(entry in blocks and [x.split(":")[1] for x in blocks[entry][0]]==sigs[name][0],"entry ABI")
  seen=set();calls=branches=0
  for label,(params,lines) in blocks.items():
   env={}
   for p in params:
    n,t=p.split(":");need(n not in seen,"global SSA parameter "+name+"/"+n);seen.add(n);env[n]=t
   for line in lines:
    if line.startswith(("jump ","branch ")):
     if line.startswith("branch "):need(env.get(line.split()[1])=="bool","branch predicate")
     targets=re.findall(r"(\w+)\(([^)]*)\)",line)
     for target,a in targets:
      need(target in blocks,"existing target "+name+"/"+target)
      argv=a.split(",") if a else []
      need([env[x] for x in argv]==[x.split(":")[1] for x in blocks[target][0]],"exact block ABI "+name+"/"+label+"->"+target);branches+=1
     continue
    if line.startswith("ret("):
     a=line[4:-1];need(env[a]==sigs[name][1],"return type "+name);continue
    m=re.fullmatch(r"(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?",line);need(m is not None,"instruction syntax "+line)
    n,t,op,a,attr=m.groups();argv=a.split(",") if a else [];need(n not in seen,"global SSA definition "+name+"/"+n)
    need(all(x in env for x in argv),"local availability "+name+"/"+label+"/"+line)
    if op=="call":
     callee=json.loads(attr)["function"];need(callee in sigs,"call closed "+callee)
     need([env[x] for x in argv]==sigs[callee][0] and t==sigs[callee][1],"call ABI "+name+"->"+callee);calls+=1
    seen.add(n);env[n]=t
  checks[name]=dict(blocks=len(blocks),global_SSA_names=len(seen),calls=calls,branch_edges=branches)
 return checks
