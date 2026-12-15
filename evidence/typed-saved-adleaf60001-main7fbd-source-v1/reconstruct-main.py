#!/usr/bin/env python3
"""Read fixed 7fbd source constructors and reconstruct source only, without native tools."""
import sys, pathlib, hashlib, json, time, subprocess, importlib.util
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE/"repository"
OUT=BASE/"reconstruct-main-v1"
CURRENT=ROOT/"tools/current_runtime"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 OUT.mkdir(exist_ok=False);(OUT/"processes").mkdir()
 manifest=json.loads((BASE/"main-input-manifest.json").read_bytes())
 before={}
 for n,x in manifest["files"].items():
  b=(ROOT/n).read_bytes();q=pin(b);assert q["bytes"]==x["bytes"] and q["git_blob_sha1"]==x["git_blob_sha1"],n;before[n]=q
 report=dict(fixed_main=manifest["fixed_main"],mode="SOURCE_ONLY",native_tools_executed=False,torch_executed=False,stages=[],inputs=before)
 def dump(): (OUT/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
 def compose(label,package,args,expected):
  d=OUT/label;proc=OUT/"processes"/label;proc.mkdir()
  argv=[sys.executable,"-I","-S","-B",str(CURRENT/package/"compose.py"),*map(str,args),"--output",str(d)]
  t=time.monotonic()
  with (proc/"stdout.bin").open("xb") as so,(proc/"stderr.bin").open("xb") as se:
   x=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=so,stderr=se,cwd=ROOT,timeout=120)
  row=dict(label=label,argv=argv,exit_code=x.returncode,elapsed=time.monotonic()-t,stdout=pin((proc/"stdout.bin").read_bytes()),stderr=pin((proc/"stderr.bin").read_bytes()))
  report["stages"].append(row);dump()
  assert x.returncode==0 and row["stderr"]["bytes"]==0,(label,x.returncode)
  b=(d/"aggregate.hepta").read_bytes();q=pin(b)
  assert q["sha256"]==expected,(label,q)
  row["source"]=q;row["functions"]=b.count(b"\nfn ");dump()
  print(json.dumps(dict(label=label,source=q,functions=row["functions"])),flush=True)
  return d/"aggregate.hepta"
 p2019=BASE/"inputs/parent2019.hepta";p2077=BASE/"inputs/parent2077.hepta"
 auto=load(CURRENT/"autograd_v1/build.py","frozen_main_autograd")
 common=auto.recover_common(p2019,OUT/"common1988")
 leaf=compose("leaf2012","typed_backward_leaf_v1",["--parent",common],"0c9f0dc73461d262c95a0536d33f54f3ca4d325b00567161d1053e5c9b5359e5")
 combined=compose("combined2043","typed_backward_combined_v1",["--parent",p2019,"--common-parent",common,"--backward",leaf],"d2dcab4179fcd712bcffe687687920227e40cc482f738e9a5e70043dc639518b")
 chain=compose("chain2069","typed_backward_chain_v1",["--parent",combined],"3ccf2f4fe3d65179213d76ce161c9f3be2df52baffc017bbac2ec763f18f5296")
 ieee=compose("ieee2071","typed_backward_ieee_v1",["--parent",chain],"0056e0583ec9ab91bf9eed9d016abb2fbeee5d3df357bbf34bc4668655f4015f")
 unified=compose("unified2166","unified_autograd_v1",["--source2019",p2019,"--source2071",ieee,"--source2077",p2077],"2c2c6b157ecda6a5e051792fc69e6e5d62b96bbea7ea7344524eb308a1a3480e")
 expand=compose("expand2030","rankn_expand_v1",["--parent",p2019],"043e70e3561614e59b8af45d724d5ae57b0ff3e893d1c3c84e83df647900f718")
 repeat=compose("layout2038","rankn_repeat_v1",["--parent",expand],"35bbfce96fc2472860289fc44b91a77fc07b5161bc7757ff8927c57a3b627927")
 layout=compose("layout2185","layout_autograd_v1",["--parent",unified,"--common-parent",p2019,"--layout-source",repeat],"3eb8a7b254aa07e941f01c839e4f96fcc45907ef968fb69bd4b68b2d5b8227c0")
 unfold=compose("unfold2191","rankn_unfold_v1",["--parent",layout],"8e7e82e4afb7c3b7ad501ea654b72fb1a203ea7a5a157f8db3262912f1b1b4cf")
 guard=compose("guarded2191","repeat_empty_guard_v1",["--parent",unfold],"e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d")
 training=load(CURRENT/"typed_training_v1/build.py","fixed_training")
 last=guard
 for label,package,count,expected in training.STAGES:
  last=compose(label,package,["--parent",last],expected)
 owned=compose("owned2260","typed_owned_sgd_v1",["--parent",last],"f2e8090e6bc1ca5fe3ef21f9bae708970acc9ea2a08a919f539f0742458394ae")
 combined=compose("combined2269","typed_owned_sgd_combined_v1",["--parent",owned],"184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839")
 wd=load(CURRENT/"typed_owned_sgd_weight_decay_v1/compose.py","fixed_weight_decay")
 # This declared successor is reconstructed as a separate source branch.
 source,wr=wd.compose(combined);p=OUT/"weight-decay2275";p.mkdir();(p/"aggregate.hepta").write_bytes(source);(p/"source-admission.json").write_text(json.dumps(wr,indent=2,sort_keys=True)+"\n")
 report["weight_decay_branch"]=dict(source=pin(source),functions=wr["functions"])
 for n,q in before.items():assert pin((ROOT/n).read_bytes())==q,n
 report.update(status="PASS_FIXED_MAIN_SOURCE_RECONSTRUCTION_ONLY",all_inputs_unchanged=True);dump()
 print(json.dumps(dict(status=report["status"],stages=len(report["stages"]),weight_decay=report["weight_decay_branch"])),flush=True)
if __name__=="__main__":main()
