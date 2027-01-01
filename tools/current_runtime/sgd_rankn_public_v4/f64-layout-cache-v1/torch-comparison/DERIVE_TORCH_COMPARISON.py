#!/usr/bin/env python3
"""Derive a fixed-population reader while preserving every original field comparison."""
import argparse,hashlib,json,re
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in ("original","source-root","inputs","output"):ap.add_argument("--"+k,type=Path,required=True)
 a=ap.parse_args();old=a.original.read_bytes()
 need(pin(old)==dict(bytes=6710,sha256="cd470489c70d6ae8fa43b769562d887319c6b2808aadc448b40e9e00819d50cc"),"whole original comparator")
 I=json.loads(a.inputs.read_bytes());cases=I["population"]
 need(cases in ([22,23],list(range(28))),"explicit original two or all28 population")
 source={}
 for i in cases:
  p=a.source_root/("case-%02d-v4/result/REPORT.json"%i);b=p.read_bytes();r=json.loads(b)
  need(r["case"]==i and {k:r["source"]["candidate"][k]for k in("bytes","sha256")}==I["candidate"],"fixed actual candidate and case")
  source[i]=(len(b),pin(b)["sha256"])
 edits=[];text=old.decode()
 def edit(before,after,label):
  nonlocal text
  need(text.count(before)==1,"unique full replacement "+label);text=text.replace(before,after);edits.append(dict(label=label,before=before,after=after))
 begin=text.index("SOURCE={");end=text.index("REF=",begin)
 replacement="SOURCE={\n"+",\n".join(" "+str(k)+":"+repr(v)for k,v in source.items())+"}\n"
 edit(text[begin:end],replacement,"explicit fixed source-report population")
 edit("population_cases=[0,1,2],all_28_source_cases_passed=False","population_cases="+repr(cases)+",all_28_source_cases_passed=False","exact case census")
 edit('len(src["observations"])==15','len(src["observations"])==16',"complete original v10/v11 sixteen-frame observer")
 expected=["undefined-gradient-no-op","public92-gradient-assignment","original-version3","candidate-unchanged-version3","candidate-version4-plain","momentum-first","momentum-continued-dampening","nesterov-first","decay-maximize-first","negative-learning-rate","invalid-nesterov","invalid-maximize","reserved-word","misaligned-payload","truncated-payload","unknown-version"]
 boundary='        need(src["original_external_callees_executed"]==[],"no host cuts")\n'
 added=boundary+'        need(src["case"]==i and not src["smoke"],"exact non-smoke source case")\n'
 added+='        need({k:src["source"]["candidate"][k]for k in("bytes","sha256")}=='+repr(I["candidate"])+',"exact combined candidate source")\n'
 added+='        need([x["label"]for x in src["observations"]]=='+repr(expected)+',"complete ordered sixteen-frame population")\n'
 added+='        need(all(x["exception"] is None and x["steps"]<=20000000 for x in src["observations"]),"actual whole HIA frames and original step limit")\n'
 added+='        need(src["cpu_seconds"]<=90 and src["elapsed_seconds"]<=120 and all(src["observed_original_resource_admission"].values()),"original measured source limits")\n'
 added+='        need(src["resource_observed"]["CPU"]==[90,90] and src["resource_observed"]["AS"]==[2147483648,2147483648] and src["resource_observed"]["nice"]==19,"original source process limits")\n'
 edit(boundary,added,"additional actual-source identity population and resource checks")
 edit('"PASS_ALL_CAPTURED_FIELDS_OF_THREE_COMPLETE_CASES"','"PASS_ALL_CAPTURED_FIELDS_OF_FIXED_POPULATION"',"reported scope")
 boundary='    d["elapsed_seconds"]=time.monotonic()-start;d["program"]=pin(Path(__file__).read_bytes())\n'
 edit(boundary,'    d["candidate_source"]='+repr(I["candidate"])+'\n    d["all_28_source_cases_passed"]=(d["population_cases"]==list(range(28)) and not d["mismatches"])\n'+boundary,"explicit same-source all28 result")
 inverse=text
 for row in reversed(edits):
  need(inverse.count(row["after"])==1,"whole inverse edit");inverse=inverse.replace(row["after"],row["before"])
 need(inverse.encode()==old,"complete comparator inverse")
 a.output.mkdir(parents=True,exist_ok=False);new=text.encode()
 (a.output/"COMPARE_FIXED_POPULATION.py").write_bytes(new)
 report=dict(schema="heptatorch.rankn-sgd.torch-reader-complete-derivation.v1",population=cases,candidate=I["candidate"],original=pin(old),candidate_program=pin(new),complete_original_comparisons_preserved=True,whole_inverse_equal=True,edits=edits,source_report_pins=source,original_source=old.decode(),derived_source=text)
 (a.output/"COMPLETE_READER_INVERSE.json").write_bytes(enc(report))
 print(json.dumps(dict(status="PASS_COMPLETE_READER_DERIVATION",population=cases,program=pin(new))))
if __name__=="__main__":main()
