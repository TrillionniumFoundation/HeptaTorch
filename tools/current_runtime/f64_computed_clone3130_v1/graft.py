#!/usr/bin/env python3
"""Explicit computed-VJP provenance for the existing F64 linear backward."""
import argparse,hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=10215323,sha256="957b0f7dea1b1acfc70182a81a8f11dcf57781705129a6861513253176afb342")
TARGET="f64mmad2806_previous_f64ad_backward"
ALIAS="f64mixed3128_previous_linear_backward"
HELPER="f64mixed3128_linear_step"
FUNCTION=re.compile(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
PINS={
  "basis-linear-backward.hepta": {
    "bytes": 7122,
    "sha256": "6ceafe5e3f16647d3d9883da990baa93270cb6e911ec22a400455e2e3cb8c56c",
    "blob": "dd7ca9ba4468fc6197bf2ec12de2f33ff5ad70df"
  },
  "linear-backward.hepta": {
    "bytes": 8013,
    "sha256": "99e91af3b61246355c462c00bce0c733c3eabafad930d40bc4ccbf4271fd4597",
    "blob": "2e5c4dd50f85ce27d6a336c9590cfad7a159b755"
  },
  "computed-clone-step.hepta": {
    "bytes": 1194,
    "sha256": "81084abca745e11cbd6aa18bc5a81068fb2d0237275ab1fce923bb15f657fb5d",
    "blob": "147b31da821a1852bb55fa9092287e54d731a158"
  }
}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):
 if isinstance(b,str):b=b.encode()
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(name):
 raw=(HERE/name).read_bytes();need(pin(raw)=={k:PINS[name][k] for k in ("bytes","sha256")},"whole frozen kernel "+name);return raw.decode()
def functions(source):
 fs={m[1]:m[0] for m in FUNCTION.finditer(source)};need(len(fs)==len(list(FUNCTION.finditer(source)))==len(re.findall(r"^fn ",source,re.M)),"whole unique functions");return fs
def derive(old):
 basis=read("basis-linear-backward.hepta");body=read("linear-backward.hepta");helper=read("computed-clone-step.hepta")
 need(old.get(TARGET)==basis,"entire current linear predecessor must exactly match historical-derived basis")
 need(ALIAS not in old and HELPER not in old,"fresh private helpers")
 need(all(n in old for n in ("f64ad_step","f64seedversion_original_seed","f64ad_seed","f64ad_accumulate","f64ad_chain_check")),"complete existing dependencies")
 alias=basis.replace("fn "+TARGET+"(","fn "+ALIAS+"(",1)
 return {TARGET:body},{HELPER:helper,ALIAS:alias}
def compose(parent):
 need(pin(parent)==PARENT,"whole exact current3128 parent")
 source=parent.decode();old=functions(source);need(len(old)==3128,"all3128 functions")
 replacement,added=derive(old);body=replacement[TARGET];need(source.count(old[TARGET])==1,"unique entire predecessor")
 suffix="".join(added.values());result=source.replace(old[TARGET],body,1)+suffix;new=functions(result)
 need(len(new)==3130 and set(new)-set(old)==set(added),"exact two additions")
 need({n for n in old if old[n]!=new[n]}=={TARGET},"only one original function changed")
 restored=result[:-len(suffix)].replace(body,old[TARGET],1)
 need(restored.encode()==parent,"whole exact parent inverse")
 need(all(new[n]==old[n] for n in ("f64ad_step","f64ad_seed","f64ad_accumulate","sgd","command_argument")),"SGD, seed and accumulation preserved")
 proof=dict(schema="heptatorch.f64-computed-clone3130.whole-source-inverse.v1",parent=PARENT,source=pin(result),functions=3130,changed=[TARGET],added=list(added),whole_parent_inverse=True,unchanged_parent_functions=3127,full_original_validator_and_saved_release_paths_preserved=True,native_executed=False,numerical_PASS=False,original_source_gate_still_required=True)
 return result,proof
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 before=a.parent.read_bytes();source,proof=compose(before);need(a.parent.read_bytes()==before,"whole parent unchanged");a.output.mkdir(parents=True,exist_ok=False)
 (a.output/"aggregate.hepta").write_text(source);(a.output/"source-inverse.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n");print(json.dumps(proof),flush=True)
if __name__=="__main__":main()
