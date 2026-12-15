#!/usr/bin/env python3
"""Compare whole HIA parents, without running any product."""
import argparse,hashlib,json,re
from pathlib import Path
F=re.compile(rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n[\s\S]*?^end\n',re.M)
C=re.compile(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"')
H=re.compile(rb'^fn ([^(]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (.*)\n')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def functions(b):
 matches=list(F.finditer(b));r={x[1].decode():x[0]for x in matches};assert len(r)==len(matches)==len(re.findall(rb'^fn ',b,re.M));return r
def abi(b):
 m=H.match(b);assert m
 return dict(parameters=[x.split(b':')[1].decode()for x in m[2].split(b',')if x],results=m[3].decode().split(',')if m[3]else[],effects=m[4].decode().split(',')if m[4]else[])
def graph(f):return {n:sorted(set(m[1].decode()for m in C.finditer(b)))for n,b in f.items()}
def closure(g,seeds):
 seen=set();pending=list(seeds)
 while pending:
  n=pending.pop()
  if n not in seen:seen.add(n);pending.extend(x for x in g.get(n,[])if x not in seen)
 return seen
def main():
 p=argparse.ArgumentParser()
 for n in ('base','main','extension','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 raw={n:getattr(a,n).read_bytes()for n in ('base','main','extension')};fs={n:functions(b)for n,b in raw.items()};base=fs['base']
 assert [len(fs[n])for n in raw]==[2313,2394,2393]
 changed={n:[k for k,v in base.items()if fs[n][k]!=v]for n in ('main','extension')}
 added={n:[k for k in fs[n]if k not in base]for n in changed}
 sig={n:{k:dict(before=abi(base[k]),after=abi(fs[n][k]),before_header=base[k].splitlines()[0].decode(),after_header=fs[n][k].splitlines()[0].decode())for k in changed[n]}for n in changed}
 assert all(v['before']==v['after']for x in sig.values()for v in x.values())
 g={n:graph(f)for n,f in fs.items()}
 intersections={}
 for n,other in [('main','extension'),('extension','main')]:
  intersections[n]={k:sorted(closure(g[n],[k])&set(changed[other]))for k in added[n]}
 r=dict(schema='heptatorch.main689bc-versus-combined2393.whole-source-audit.v1',parents={n:pin(b)for n,b in raw.items()},functions={n:len(f)for n,f in fs.items()},changed=changed,added=added,shared_changed=sorted(set(changed['main'])&set(changed['extension'])),shared_added=sorted(set(added['main'])&set(added['extension'])),all_common_abi_equal=True,signatures=sig,new_name_count_union=len(set(fs['main'])|set(fs['extension'])),call_intersections=intersections,externals={n:sorted(set(x for v in gr.values()for x in v)-set(gr))for n,gr in g.items()},qualification=dict(source_only=True,cold=None,native=None,reference=None))
 details=dict(report=r,whole_changed_functions={n:{k:dict(before=base[k].decode(),after=fs[n][k].decode(),before_pin=pin(base[k]),after_pin=pin(fs[n][k]))for k in changed[n]}for n in changed},complete_function_pins={n:{k:pin(v)for k,v in f.items()}for n,f in fs.items()},complete_call_graphs=g)
 for name,obj in [('summary.json',r),('complete-analysis.json',details)]:
  with(a.output/name).open('x')as out:json.dump(obj,out,sort_keys=True,indent=2);out.write('\n')
 for n,names in changed.items():
  d=a.output/n;d.mkdir()
  for k in names:(d/(k+'.hepta')).write_bytes(fs[n][k])
 print(json.dumps({k:r[k]for k in ('parents','functions','changed','shared_changed','shared_added','new_name_count_union','all_common_abi_equal')},sort_keys=True))
if __name__=='__main__':main()
