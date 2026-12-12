#!/usr/bin/env python3
"""Full original HIA parser/ABI/global SSA and original partition; SOURCE only."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,subprocess,sys
HERE=Path(__file__).resolve().parent
def load(name):
 spec=importlib.util.spec_from_file_location("_unified1396_"+name,HERE/(name+".py"));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def write(path,value):
 path.write_bytes((json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode())
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
 out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
 p=load("project");b=load("build_portable");a=load("alpha");control=load("source_controls")
 raw,proof=p.compose();parsed=b.parse_source(raw);b.require(parsed["functions"]==1396,"full candidate population")
 signatures=a.signature_table(parsed["definitions"])
 support={}
 for name in ("rng03","owners"):
  data=p.stable(HERE/(name+".hepta"),b.SUPPORT[name]);unit=b.parse_source(data,unit=True)
  support[name]={"bytes":len(data),"sha256":b.sha(data)}
  for n,sig in unit["signatures"].items():
   v=(tuple(x.decode()for x in sig[0]),tuple(x.decode()for x in sig[1]))
   b.require(n not in signatures or signatures[n]==v,"exact support call ABI "+n);signatures[n]=v
 rows=[a.audit(body,signatures,True)for body in parsed["definitions"].values()]
 write(out/"whole-function-ssa-abi.json",{"functions":len(rows),"blocks":sum(x["blocks"]for x in rows),"rows":rows,"support":support,"original_parser_sha256":b.sha(p.stable(HERE/"alpha.py"))})
 controls=control.run(p);write(out/"source-controls.json",controls)
 write(out/"source-proof.json",proof)
 cmd=[sys.executable,"-I","-S","-B",str(HERE/"partition_portable.py"),"--runtime",str(HERE/"aggregate.hepta"),"--rng",str(HERE/"rng03.hepta"),"--owners",str(HERE/"owners.hepta"),"--name","rankn-unified1396-source-v1","--prefix","rankn_unified1396","--output",str(out/"partition")]
 proc=subprocess.run(cmd,cwd=out,env={},capture_output=True,timeout=180)
 (out/"partition.stdout").write_bytes(proc.stdout);(out/"partition.stderr").write_bytes(proc.stderr)
 b.require(proc.returncode==0 and not proc.stderr,"original partition refused")
 partition=json.loads((out/"partition/partition.json").read_bytes())
 b.require(partition["status"]=="SOURCE_CHECKED_NATIVE_NOT_RUN"and partition["functions"]==1396 and partition["source_sha256"]==p.SOURCE,"complete original partition")
 inputs=p.verify_inputs()
 report={"schema":"heptatorch.rankn-unified1396.source-gate.v1","status":"PASS_COMPLETE_SOURCE_INVERSES_SSA_ABI_AND_PARTITION_ONLY","source_sha256":p.SOURCE,"functions":1396,"blocks":parsed["blocks"],"instructions":parsed["instructions"],"whole_own_inverse":True,"whole_external_inverse":True,"whole_common1317_inverse":True,"all1346_own_core_bodies_unchanged":True,"complete_source_inputs":len(inputs),"source_contract_sha256":b.sha(p.stable(HERE/"source-contract.json")),"project_sha256":b.sha(p.stable(HERE/"project.py")),"global_ssa_abi_functions":len(rows),"source_variants":controls["distinct_complete_sources"],"source_refusals":controls["refusals"],"units_planned":partition["units_planned"],"compiler_executed":False,"native_executed":False,"torch_executed":False,"fresh_full800_executed":False,"qualification_transferred":False,"partition_argv":cmd}
 write(out/"report.json",report)
 print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
