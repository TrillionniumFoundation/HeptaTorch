#!/usr/bin/env python3
"""Independent structural review of the exact four Saved-census bodies; no native."""
from pathlib import Path
import argparse, hashlib, importlib.util, json, re
PARENT={"bytes":12576479,"sha256":"59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec"}
N="f32savedfill3840_saved_refs"
R="f32savedfill3840_retained_valid"
I="f32savedfill3838_incoming_valid"
M="f32savedfill3836_metadata"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def functions(raw):
 found=list(re.finditer(rb"^fn (\w+)\([^\n]*\n.*?^end\n",raw,re.M|re.S))
 result={m[1].decode():m[0]for m in found}
 need(len(result)==len(found),"unique full bodies")
 return result
def reverse_reader(after):
 text=after.decode()
 h="fn f32savedfill3840_saved_refs(v0:mutbuf,v1:u64,target_b0:u64)"
 need(text.count(h)==1,"new header unique")
 text=text.replace(h,"fn binary_saved_audit(v0:mutbuf,v1:u64)",1)
 init='  matched_b0:u64 = const() {"value":0}\n'
 need(text.count(init)==1,"one initial count")
 text=text.replace(init,"",1)
 new=('  v350:u64 = const() {"value":1}\n'
      '  matches_b31:bool = compare.eq(v344,target_b31)\n'
      '  no_match_b31:u64 = const() {"value":0}\n'
      '  delta_b31:u64 = select(matches_b31,v350,no_match_b31)\n'
      '  next_matched_b31:u64 = int.add.wrap(matched_b31,delta_b31)\n')
 old=('  v347:u64 = const() {"value":616}\n'
      '  v348:u64 = int.add.wrap(v344,v347)\n'
      '  v349:u64 = call(v335,v348) {"function":"getw"}\n'
      '  v350:u64 = const() {"value":1}\n'
      '  v351:u64 = int.add.wrap(v349,v350)\n'
      '  v352:u64 = call(v335,v348,v351) {"function":"putw"}\n')
 need(text.count(new)==1,"one complete local count block")
 text=text.replace(new,old,1)
 need(text.count('select(v366,v367,matched_b13)')==1,"original nonempty slot return")
 text=text.replace('select(v366,v367,matched_b13)','select(v366,v367,v365)',1)
 need(text.count('{"value":18446744073709551615}')==7,"exact seven rejection results")
 text=text.replace('{"value":18446744073709551615}','{"value":9}')
 out=[];block=None;edges=0;blocks=0
 for line in text.splitlines(keepends=True):
  m=re.fullmatch(r"block (b\d+)\((.*)\)\n",line)
  if m:
   block=m[1];ps=m[2].split(",");tail=["target_"+block+":u64"]+([]if block=="b0"else["matched_"+block+":u64"])
   need(ps[-len(tail):]==tail,"exact parameter suffix "+block)
   line="block "+block+"("+",".join(ps[:-len(tail)])+")\n";blocks+=1
  elif line.lstrip().startswith(("branch ","jump ")):
   def cut(m):
    nonlocal edges
    args=m[2].split(",")
    need(args[-2:]==["target_"+block,"next_matched_b31"if block=="b31"else"matched_"+block],"exact SSA flow "+block)
    edges+=1
    return m[1]+"("+",".join(args[:-2])+")"
   line=re.sub(r"\b(b\d+)\(([^)]*)\)",cut,line)
  out.append(line)
 restored="".join(out).encode()
 need(b"target_"not in restored and b"matched_"not in restored,"all added SSA removed")
 return restored,dict(blocks=blocks,edges=edges,rejection_results=7)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--parent",type=Path,required=True);ap.add_argument("--derived",type=Path,required=True);ap.add_argument("--parser",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 need(not a.output.exists(),"fresh review directory")
 parent=a.parent.read_bytes();current=(a.derived/"aggregate.hepta").read_bytes();need(pin(parent)==PARENT,"exact full parent")
 old=functions(parent);new=functions(current)
 need(len(old)==3838 and len(new)==3840,"exact whole function counts")
 changed={n for n in old if old[n]!=new[n]};added=set(new)-set(old)
 need(changed=={I,M}and added=={N,R},"only two old and two new bodies")
 restored_reader,flow=reverse_reader(new[N]);need(restored_reader==old["binary_saved_audit"],"independent whole audit inverse")
 pbytes=(a.derived/"preparation.json").read_bytes();prep=json.loads(pbytes)
 need(prep["parent"]==PARENT and prep["source"]==pin(current),"actual whole preparation identities")
 reversed_targets={}
 for n in changed:
  text=new[n].decode()
  for edit in reversed(prep["edits"][n]):
   need(text.count(edit["after"])==1,"exact inverse target");text=text.replace(edit["after"],edit["before"],1)
  need(text.encode()==old[n],"entire target body inverse "+n);reversed_targets[n]=pin(text.encode())
 # Compare every original byte outside the four exact bodies, including separators.
 positions=[m for m in re.finditer(rb"^fn (\w+)\([^\n]*\n.*?^end\n",current,re.M|re.S)if m[1].decode()in added]
 need([m[1].decode()for m in positions]==[N,R],"new bodies appended in fixed order")
 tail=current[positions[0].start():]
 need(tail in(new[N]+new[R],new[N]+b"\n"+new[R]),"only an explicit permitted separator between new bodies")
 restored=current[:positions[0].start()]
 for n in sorted(changed):
  need(restored.count(new[n])==1,"unique full current body");restored=restored.replace(new[n],old[n],1)
 need(restored==parent,"whole original source inverse")
 parser_bytes=a.parser.read_bytes()
 need(pin(parser_bytes)=={"bytes":10035,"sha256":"ba6e56d8e651de6723eaac506063b453abeb69cc5826221d62ee7884028f5ab0"},"unchanged original focused parser")
 spec=importlib.util.spec_from_file_location("independent_original_parser",a.parser);B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
 support={n:b.decode()for n,b in new.items()};rows={}
 for n in changed|added:
  B.call_abis(support[n],support);head,blocks,types=B.parse(support[n])
  rows[n]=dict(pin=pin(new[n]),blocks=len(blocks),max_block_params=max(len(v["params"])for v in blocks.values()))
 need(a.parent.read_bytes()==parent and(a.derived/"aggregate.hepta").read_bytes()==current and(a.derived/"preparation.json").read_bytes()==pbytes,"whole read-after-review unchanged")
 report=dict(schema="heptatorch.saved3840.independent-structural-review.v1",status="PASS_WHOLE_BYTE_INVERSES_AND_ORIGINAL_ABI_ONLY",parent=PARENT,candidate=pin(current),functions=3840,unchanged_functions=3836,changed=sorted(changed),added=sorted(added),saved_reader_reverse=flow,complete_old_audit=pin(restored_reader),reversed_targets=reversed_targets,whole_parent_inverse=True,complete_call_ABIs=rows,original_block_parameter_limit=16,parser=pin(parser_bytes),preparation=pin(pbytes),native_executed=False,Torch_executed=False,model_executed=False,numerical_qualification=False,extra_non_Saved_reference_scan="Separate semantic review required; this structural result is not an acceptance of all alias states.")
 a.output.mkdir(parents=True)
 allfiles={"report.json":(json.dumps(report,sort_keys=True,indent=2)+"\n").encode(),"complete-before-after-bodies.json":(json.dumps({"before":{n:old[n].decode()for n in changed|{"binary_saved_audit"}},"after":{n:new[n].decode()for n in changed|added}},sort_keys=True,indent=2)+"\n").encode(),"saved-reader-whole-reversed.hepta":restored_reader}
 for n,b in allfiles.items():
  p=a.output/n;p.write_bytes(b);p.chmod(0o644)
 print(json.dumps({k:report[k]for k in("status","candidate","unchanged_functions","saved_reader_reverse","complete_call_ABIs")},sort_keys=True))
if __name__=="__main__":main()
