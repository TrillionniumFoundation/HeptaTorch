#!/usr/bin/env python3
"""Read complete fixed3146/3147 source and export original57/58 dispatch bodies; no native or Torch."""
import collections,hashlib,json,os,re,stat,sys,time
from pathlib import Path
PARENT=Path("/tmp/HeptaTorch-current-f64-zero3146-paired-H-v1/paired-cold/build/composed/aggregate.hepta")
CURRENT=Path("/tmp/HeptaTorch-current-f64-sgd-nan3147-paired-H-v1/paired-cold/build/composed/aggregate.hepta")
OUTPUT=Path("/tmp/HeptaTorch-canonical114-current3147-source-audit-v1")
PINS={"partial_command":{"bytes":6003,"sha256":"ae1951baae3724856a4238e31bf453cb08d77331433095c4af470af5d88b4129"},"f64partial2850_retain":{"bytes":1361,"sha256":"4a3bae7692de56ceeb6913570ccfb78da1543af86134434dc43d97212c9380de"},"f64partial2850_check":{"bytes":1494,"sha256":"c489ec4fa421ec58004d4fc556d5449cda6a36e5e9ce1d56187800c7cd32ea99"},"f64partial2850_unary":{"bytes":1581,"sha256":"8cc7a0caca78fe32c54070a564d34f9c1f3aa165f14aced4ba37023319fb5fab"},"f64partial2850_choose_left":{"bytes":2237,"sha256":"3a62273cf605cddca8f09eb3ec37bb88f94a7c1b0f1c0d51d9622aec43893e1a"},"f64partial2850_count":{"bytes":802,"sha256":"d99fe814558acc470e6136695ec60a9e3d223a8e4af99c152fbc67cd0ef4330c"},"f64partial2850_inputs":{"bytes":6543,"sha256":"94fdd3fb7eddc9e9f1276c4a518a22fd7e6bbe7b33e332847d032c534d78cd16"},"f64partial2850_matmul":{"bytes":5642,"sha256":"0f226789e2843de63dec6174057c6135587595ae82a0f2688a6fec5165309be3"},"f64partial2850_execute":{"bytes":3085,"sha256":"40b6f3f4084b562851782af741efd38827e8c660cee0a472b055b2941a4d87ae"},"f64partial2850_previous_partial_command":{"bytes":1664,"sha256":"1a9f45e72eeace4d3af2227d9bb2014aa8d14d39da85410084c50e5b6e712b22"}}
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(rb'call\([^\n]*\) \{"function":"([^"]+)"\}')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,expected):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary complete source")
 raw=p.read_bytes();z=p.lstat()
 need(pin(raw)==expected,"complete fixed source identity")
 need((a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_mode,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable source")
 return raw
def bodies(raw,n):
 need(raw.startswith(HEADER),"whole original source envelope");cursor=len(HEADER);out={}
 for m in FUNCTION.finditer(raw):
  need(m.start()==cursor and m[1].decode() not in out,"every top-level byte consumed once")
  out[m[1].decode()]=m[0];cursor=m.end()
 need(cursor==len(raw) and len(out)==n,"whole function count and EOF")
 return out
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
def dump(p,j):save(p,(json.dumps(j,sort_keys=True,indent=2)+"\n").encode())
def path_to(edges,start,target):
 queue=collections.deque([(start,[start])]);seen=set()
 while queue:
  n,path=queue.popleft()
  if n==target:return path
  if n in seen:continue
  seen.add(n)
  for child in sorted(edges.get(n,set())):queue.append((child,path+[child]))
 return None
def main():
 started=time.monotonic()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"isolated source-only reader")
 oldraw=read(PARENT,dict(bytes=10296955,sha256="f0b408a350fcf899dcc474a2efed52e7d9ea14a8da0a68d79b59b05d2ecb7824"))
 raw=read(CURRENT,dict(bytes=10297811,sha256="3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0"))
 old=bodies(oldraw,3146);new=bodies(raw,3147)
 changed=[n for n in old if new.get(n)!=old[n]];added=sorted(set(new)-set(old))
 need(changed==["f64sgd2971_value"] and added==["f64sgd3146_previous_value"],"exact whole one-function SGD layer")
 alias=new[added[0]]
 need(re.sub(rb"^fn f64sgd3146_previous_value\(",b"fn f64sgd2971_value(",alias,count=1)==old[changed[0]],"whole old value alias")
 need(raw.endswith(alias),"actual ordered alias suffix")
 inverse=raw[:-len(alias)]
 need(inverse.count(new[changed[0]])==1,"one whole replacement")
 inverse=inverse.replace(new[changed[0]],old[changed[0]],1)
 need(inverse==oldraw,"complete3146 byte inverse")
 for name,expected in PINS.items():need(pin(new[name])==expected,"whole historical partial function "+name)
 edges={name:set(x.decode() for x in CALL.findall(body)) for name,body in new.items()}
 routes={n:path_to(edges,n,"partial_command") for n in ("step","step_impl","command","partial_previous_command","protocol_command") if n in new}
 selected=set(PINS)
 for path in routes.values():
  if path:selected.update(path)
 for name,body in new.items():
  if ("command" in name or name in ("step","step_impl","make_trial","commit_trial","discard_trial")) and re.search(rb'const\(\) \{"value":(?:57|58)\}',body):
   selected.add(name)
 selected.update(n for n in ("step","step_impl","make_trial","commit_trial","discard_trial","finish_command","f64sgd2971_value","f64sgd3146_previous_value") if n in new)
 for name in tuple(selected):selected.update(c for c in edges[name] if c.startswith("partial") or c.startswith("f64partial"))
 total=sum(len(new[n]) for n in selected);need(total<=2*1024*1024,"bounded selected full bodies")
 OUTPUT.mkdir(parents=False,exist_ok=False)
 entries={}
 for name in sorted(selected):
  b=new[name];save(OUTPUT/"functions"/(name+".hepta"),b);entries[name]=dict(**pin(b),actual_path=str(OUTPUT/"functions"/(name+".hepta")),calls=sorted(edges[name]))
 need(PARENT.read_bytes()==oldraw and CURRENT.read_bytes()==raw,"both whole sources unchanged after full extraction")
 result=dict(schema="heptatorch.current3147.canonical114.atomic-partial-source-audit.v1",status="PASS_WHOLE_SOURCE_READ_ONLY",
 parent=dict(path=str(PARENT),**pin(oldraw)),current=dict(path=str(CURRENT),**pin(raw)),functions=3147,
 changed=changed,added=added,whole_parent_inverse=True,unchanged_original_functions=3145,
 complete_historical_partial_functions=PINS,partial_historical_bytes_all_equal=True,
 shortest_call_routes=routes,selected_full_bodies=entries,selected_bytes=total,selected_count=len(entries),
 runtime_error_partial_entry="partial_command",historical_original_ref="679663b4809b686b01227273bbe50f25b5f348c4",
 historical_partial_source="tools/current_runtime/f64_partial_matmul_ad_v1/complete-delta.hepta",
 source_only=True,native_executed=False,Torch_executed=False,current114_numerical_qualification=False,
 elapsed_seconds=time.monotonic()-started)
 dump(OUTPUT/"report.json",result)
 print(json.dumps({k:result[k] for k in ("status","current","selected_count","selected_bytes","shortest_call_routes","elapsed_seconds")}),flush=True)
if __name__=="__main__":main()
