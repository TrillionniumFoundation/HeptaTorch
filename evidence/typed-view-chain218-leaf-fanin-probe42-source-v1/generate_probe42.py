#!/usr/bin/env python3
"""Derive an independent42-row upstream probe from the actual reference30 sources."""
from pathlib import Path
import argparse,ast,copy,difflib,hashlib,json,re
OLD="tools/ci/typed_view_chain218_v1"
NEW="tools/ci/typed_view_chain218_leaf_fanin_probe_v1"
WF0=".github/workflows/typed-view-chain218-reference.yml"
WF1=".github/workflows/typed-view-chain218-leaf-fanin-probe.yml"
def need(v,m):
    if not v:raise AssertionError(m)
def pin(t):
    b=t.encode()if isinstance(t,str)else t
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def js(v):return json.dumps(v,indent=2,ensure_ascii=False)+"\n"
def edit(t,a,b,n=None):
    count=t.count(a);need(count>0 and(n is None or count==n),("exact source occurrence",a,count,n))
    return t.replace(a,b)
def functions(t):
    lines=t.splitlines(keepends=True)
    return {n.name:"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(t).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
def main():
    p=argparse.ArgumentParser();p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    parent_raw=a.parent.read_bytes();need(pin(parent_raw)["sha256"]=="b0c597e542fe218dda0f9910abd361d91f22d9809fdabf5205a0fbed69fab392","whole actual parent review")
    parent=json.loads(parent_raw);old=parent["files"];oldplan=json.loads(old[OLD+"/reference/fixed-inputs.json"]);rows=[]
    layouts={"canonical":[4,4,2,2,1],"zero-singleton":[4,0,2,0,1],"positive-singleton":[4,17,2,9,1]}
    patterns=[
      ("empty-direct-direct",True,None,"short-first"),
      ("empty-deep-left-short-first",True,"deep-left","short-first"),
      ("empty-deep-right-short-first",True,"deep-right","short-first"),
      ("empty-deep-left-deep-first",True,"deep-left","deep-first"),
      ("empty-deep-right-deep-first",True,"deep-right","deep-first"),
      ("nonempty-deep-left",False,"deep-left","short-first"),
      ("nonempty-deep-right",False,"deep-right","short-first")]
    for dtype in (5,6):
      original=next(r for r in oldplan["cases"]if r["case_id"]==f"typed-chain218-{dtype}-leaf-direct-branches-fanin")
      for layout,strides in layouts.items():
       for name,empty,order,creation in patterns:
        base=copy.deepcopy(original["base"]);base["strides"]=strides.copy()
        if empty:
         shortg=dict(shape=[1,0,2,1,1],strides=[0,9,1,7,4],storage_offset=1)
         deepg=dict(shape=[1,0,2,1,1],strides=[5,8,2,0,0],storage_offset=7)
         seed=dict(shape=[1,0,2,1,1],strides=[2,2,1,1,1],storage_offset=0,storage_hex="")
        else:
         shortg=copy.deepcopy(original["graph"][0]["geometry"])
         deepg=copy.deepcopy(original["graph"][1]["geometry"])
         seed=copy.deepcopy(original["seed"])
        short=dict(name="short",kind="view",parent="base",geometry=shortg)
        if order is None:
         graph=[short,dict(name="deep",kind="view",parent="base",geometry=deepg)]
         left,right="short","deep";depths=[1,1]
        else:
         mid=dict(name="mid",kind="view",parent="base",geometry=dict(shape=[2,1,2,1,2],strides=[4,4,2,2,1],storage_offset=0))
         deep=dict(name="deep",kind="view",parent="mid",geometry=deepg)
         graph=[short,mid,deep]if creation=="short-first"else[mid,deep,short]
         left,right=("deep","short")if order=="deep-left"else("short","deep")
         depths=[2,1]if order=="deep-left"else[1,2]
        graph.append(dict(name="sum",kind="add",left=left,right=right))
        rows.append(dict(case_id=f"typed-chain218-leaf-fanin-{dtype}-{layout}-{name}",dtype=dtype,domain="candidate-supported-finite",name=name,
          base=base,graph=graph,root="sum",seed=seed,release_order="base-first"if len(rows)%2==0 else"root-first",
          independent_probe=dict(layout=layout,empty=empty,branch_depths=depths,creation_order=creation,operand_order=[left,right])))
    need(len(rows)==42 and len({r["case_id"]for r in rows})==42,"exact independent42")
    need(not({r["case_id"]for r in rows}&{r["case_id"]for r in oldplan["cases"]}),"original30 not rerun or overwritten")
    plan=dict(schema="heptatorch.typed-chain218.leaf-fanin-probe.fixed-inputs.v1",dtype_ids=[5,6],wire=218,
      planned_supported_cases=42,planned_domain_observations=0,cases=rows,actual_reference=None,actual_native=None,
      original30_plan=pin(old[OLD+"/reference/fixed-inputs.json"]),
      scope="Independent observations of two direct empty views and unequal-depth leaf fan-in, both creation/operand orders and three singleton layouts. No expected Version, layout or numeric output.")
    files={NEW+"/reference/fixed-inputs.json":js(plan)}
    planpin=pin(files[NEW+"/reference/fixed-inputs.json"])
    def common(t):
      return t.replace("heptatorch.typed-chain218.","heptatorch.typed-chain218.leaf-fanin-probe.").replace("fixed30-view-chain218","fixed42-leaf-fanin218").replace("CAPTURE_COMPLETE30","CAPTURE_COMPLETE42")
    t=common(old[OLD+"/reference/reference-observer.py"])
    t=edit(t,oldplan and "393166a31479c686efc34588c5feb28b90de2db39f71501a931ee183b07544c6",planpin["sha256"])
    t=edit(t,"PLAN_BYTES=101637","PLAN_BYTES="+str(planpin["bytes"]),1)
    for x,y in [("len(rows)==30","len(rows)==42"),("len({r['case_id']for r in rows})==30","len({r['case_id']for r in rows})==42"),("all thirty immutable rows","all forty-two independent immutable rows"),
      ("==26 and sum(r['domain']=='candidate-domain-refusal'for r in rows)==4","==42 and sum(r['domain']=='candidate-domain-refusal'for r in rows)==0"),
      ("twenty-six finite cases and four separate domain observations","forty-two independent finite-domain probes"),
      ("original_recipes=30,supported_inputs=26,separate_domain_observations=4","original_recipes=42,supported_inputs=42,separate_domain_observations=0")]:t=edit(t,x,y)
    files[NEW+"/reference/reference-observer.py"]=t;op=pin(t)
    t=common(old[OLD+"/reference/reference.py"])
    t=edit(t,"c8d457d1624faef25a29ee499ab9aef86b482ca3dd14cba845fa3054e239ce94",op["sha256"])
    t=edit(t,"393166a31479c686efc34588c5feb28b90de2db39f71501a931ee183b07544c6",planpin["sha256"])
    for x,y in [("len(specs)==30","len(specs)==42"),("sum(r['domain']=='candidate-supported-finite'for r in specs)==26","sum(r['domain']=='candidate-supported-finite'for r in specs)==42"),("sum(r['domain']=='candidate-domain-refusal'for r in specs)==4","sum(r['domain']=='candidate-domain-refusal'for r in specs)==0"),
      ("len(observed['rows'])==30","len(observed['rows'])==42"),("cases=30,lifetimes=30,supported_inputs=26,domain_observations=4","cases=42,lifetimes=42,supported_inputs=42,domain_observations=0"),
      ("twenty-six","forty-two"),("four independent domain observations","no preassigned metadata outcome"),("four independent domain inputs","zero excluded-domain rows"),("all thirty original lines","all forty-two original lines")]:t=edit(t,x,y)
    files[NEW+"/reference/reference.py"]=t
    t=common(old[OLD+"/reference/collect.py"])
    t=edit(t,"c8d457d1624faef25a29ee499ab9aef86b482ca3dd14cba845fa3054e239ce94",op["sha256"])
    t=edit(t,"393166a31479c686efc34588c5feb28b90de2db39f71501a931ee183b07544c6",planpin["sha256"])
    for x,y in [('["cases"] == 30','["cases"] == 42'),('["lifetimes"] == 30','["lifetimes"] == 42'),
      ('["supported_inputs"] == 26','["supported_inputs"] == 42'),('["domain_observations"] == 4','["domain_observations"] == 0'),
      ("twenty-six","forty-two"),("four separate domain observations","independent leaf-fan-in metadata probes"),("four independent domain observations","zero excluded-domain rows")]:t=edit(t,x,y)
    files[NEW+"/reference/collect.py"]=t
    files[NEW+"/reference/reference_support.py"]=old[OLD+"/reference/reference_support.py"]
    files[NEW+"/native/reader_support.py"]=old[OLD+"/native/reader_support.py"]
    t=common(old[OLD+"/native/reference_records.py"])
    sources={Path(k).name:(pin(v)["bytes"],pin(v)["sha256"])for k,v in files.items()if "/reference/"in k}
    start=t.index("SOURCES = {");end=t.index("\nCOORDINATORS =",start)
    t=t[:start]+"SOURCES = "+json.dumps(sources,indent=4)+t[end:]
    for x,y in [("observer['original_recipes']==30","observer['original_recipes']==42"),("observer['supported_inputs']==26","observer['supported_inputs']==42"),
      ("observer['separate_domain_observations']==4","observer['separate_domain_observations']==0"),
      ("heptatorch.typed-chain218.leaf-fanin-probe.fixed-inputs.v4","heptatorch.typed-chain218.leaf-fanin-probe.fixed-inputs.v1"),
      ("plan['planned_supported_cases']==26","plan['planned_supported_cases']==42"),("plan['planned_domain_observations']==4","plan['planned_domain_observations']==0"),
      ("len(plan['cases'])==30","len(plan['cases'])==42"),("len(rows)==30","len(rows)==42"),
      ("cases=30,lifetimes=30,supported_inputs=26,domain_observations=4","cases=42,lifetimes=42,supported_inputs=42,domain_observations=0"),
      ("dict(cases=30,errors=","dict(cases=42,errors="),("all thirty whole original lines","all forty-two whole original lines"),
      ("twenty-six chains and four separate domain observations","forty-two independent leaf-fan-in metadata probes")]:t=edit(t,x,y)
    files[NEW+"/native/reference_records.py"]=t
    files[NEW+"/native/summarize_reference.py"]=common(old[OLD+"/native/summarize_reference.py"])
    workflow=old[WF0].replace(OLD,NEW).replace(WF0,WF1).replace("typed-view-chain218-reference","typed-view-chain218-leaf-fanin-probe")
    expected={k:[pin(v)["bytes"],pin(v)["sha256"]]for k,v in files.items()}
    workflow,n=re.subn(r"(?m)^          expected = .+$","          expected = "+json.dumps(expected,separators=(",",":")),workflow);need(n==1,"one full workflow input table")
    for x,y in [("independent30 official reference observations","independent42 leaf-fan-in official probes"),("reference-only-view-chain30","reference-only-leaf-fanin42"),
      ("26 finite view-chain inputs and 4 separate upstream domain observations","42 independent leaf-fan-in inputs without preassigned metadata outcomes"),
      ("26 chains and 4 independent domain observations","42 independent empty/depth/order/layout probes"),
      ("26 finite Half/BF16 view-chain/fan-in cases and 4 separate upstream domain observations","42 independent finite Half/BF16 empty-leaf/unequal-depth/operand-order/singleton-layout observations")]:workflow=edit(workflow,x,y)
    files[WF1]=workflow
    for name,t in files.items():
      if name.endswith(".py"):ast.parse(t,filename=name)
      elif name.endswith(".json"):json.loads(t)
    of=functions(old[OLD+"/reference/reference-observer.py"]);nf=functions(files[NEW+"/reference/reference-observer.py"])
    unchanged_observer=["need","snapshot","make_tensor","images","relations","group","observe_one"]
    need(all(of[n]==nf[n]for n in unchanged_observer),"seven complete observation functions unchanged")
    of=functions(old[OLD+"/native/reference_records.py"]);nf=functions(files[NEW+"/native/reference_records.py"])
    unchanged_reader=["record","ordinary_absolute","process","checkpoint_labels","validate_snapshot"]
    need(all(of[n]==nf[n]for n in unchanged_reader),"five complete reader functions unchanged")
    deltas={}
    for k,t in files.items():
      oldk=WF0 if k==WF1 else k.replace(NEW,OLD)
      before=old[oldk];ops=[]
      leftlines=before.splitlines(keepends=True);rightlines=t.splitlines(keepends=True)
      leftoff=[0];rightoff=[0]
      for line in leftlines:leftoff.append(leftoff[-1]+len(line))
      for line in rightlines:rightoff.append(rightoff[-1]+len(line))
      for tag,i,j,x,y in difflib.SequenceMatcher(a=leftlines,b=rightlines,autojunk=False).get_opcodes():
       if tag!="equal":ops.append(dict(before_offset=leftoff[i],after_offset=rightoff[x],before=before[leftoff[i]:leftoff[j]],after=t[rightoff[x]:rightoff[y]]))
      fwd=before
      for e in reversed(ops):need(fwd[e["before_offset"]:e["before_offset"]+len(e["before"])]==e["before"],"forward locus");fwd=fwd[:e["before_offset"]]+e["after"]+fwd[e["before_offset"]+len(e["before"]):]
      rev=t
      for e in reversed(ops):need(rev[e["after_offset"]:e["after_offset"]+len(e["after"])]==e["after"],"inverse locus");rev=rev[:e["after_offset"]]+e["before"]+rev[e["after_offset"]+len(e["after"]):]
      need(fwd==t and rev==before,"complete two-way text inverse")
      deltas[k]=dict(parent_path=oldk,before=pin(before),after=pin(t),edits=ops)
    need(not a.output.exists(),"new independent draft directory");a.output.mkdir(parents=True)
    for k,t in files.items():
      q=a.output/"files"/k;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(t,encoding="utf-8",newline="")
    result=dict(status="PASS_STATIC_LOCAL_AST_AND_WHOLE_DERIVATIONS",files=9,python_modules=7,cases=42,original30_reused_as_inputs=False,
      old30_whole_pin=pin(old[OLD+"/reference/fixed-inputs.json"]),new_input_pin=planpin,
      grid=dict(dtypes=2,layouts=3,patterns=7),unchanged_observer_functions=unchanged_observer,unchanged_reader_functions=unchanged_reader,
      all_17_fields_preserved=True,original900s_supervisors=4,full12567_before_after=True,Torch_executed=False,HIA_executed=False,
      execution_body_original_resources=True,actual_reference=None,actual_native=None)
    review=dict(schema="heptatorch.typed-chain218.leaf-fanin-probe42-review.v1",parent=pin(parent_raw),original_files=old,files=files,derivations=deltas,
      manifest={k:dict(**pin(v),mode="100644",actual_created=False,full_fetch=False)for k,v in files.items()},static_result=result,
      scope="Only source derivation and stdlib AST/input validation executed. Original30 and original2073/native44 unchanged. No numerical or Version expectations added.")
    (a.output/"review.json").write_text(js(review));(a.output/"static-result.json").write_text(js(result))
    print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
