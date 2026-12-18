#!/usr/bin/env python3
"""Prepare-only gate: AST, exact original168 inverse and all252 integer geometries."""
import argparse,ast,hashlib,itertools,json,math,shutil,stat,sys,traceback
from pathlib import Path
PARENT={"bytes":15806,"sha256":"76ce083c0e505dca0ac686d4b3f091d6641da63ef832926e3e36a0e07bde697d"}
PRODUCER={"bytes":22830,"sha256":"b282a6ba150615ad36a68e5eee8c71901343686b75cc0dbae4c8783a264060f1"}
EDITS={"bytes":21621,"sha256":"98ecde9d0e11ef3f6f18323da55f7ea226c02bd532ec2062dc33dcfc7ddc7d32"}
POPULATION={"bytes":531885,"sha256":"2f1c89d91b091cb3502bd69759d23ce38171c588e77f1761f2cde90c8216a016"}
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read_fixed(path,wanted):
 need(path.is_absolute()and path.resolve(strict=True)==path,"canonical source path")
 a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"one regular original source")
 raw=path.read_bytes();b=path.lstat();fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
 need(all(getattr(a,n)==getattr(b,n)for n in fields)and pin(raw)==wanted,"complete stable fixed source")
 return raw,{n:getattr(a,n)for n in fields}
def save(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with path.open("xb")as stream:stream.write(raw)
 need(path.read_bytes()==raw,"exact complete source report")
def addresses(shape,strides,offset=0):
 need(len(shape)==len(strides)and all(type(x)is int and x>=1 for x in shape)and all(type(x)is int and x>=0 for x in strides)and type(offset)is int and offset>=0,"integer positive-size geometry")
 return [offset+sum(i*s for i,s in zip(c,strides))for c in itertools.product(*(range(n)for n in shape))]
def canonical(shape):
 out=[];extent=1
 for n in reversed(shape):out.insert(0,extent);extent*=max(n,1)
 return out
def check_view(view,capacity):
 actual=addresses(view["shape"],view["stride"],view["offset"])
 need(actual and all(0<=p<capacity for p in actual)and len(set(actual))<len(actual),"complete original-capacity overlapping view")
 return actual
def check_pair(indices,views,capacity):
 need(len(indices)==2 and len(set(indices))==2 and all(type(i)is int and 0<=i<4 for i in indices),"two distinct original families")
 return [check_view(views[i],capacity)for i in indices]
def function_map(tree):
 out={}
 for node in ast.walk(tree):
  if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
   need(node.name not in out,"unique source function");out[node.name]=node
 return out
def literal_assignment(tree,name):
 hits=[n for n in ast.walk(tree)if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id==name]
 need(len(hits)==1,"one literal source assignment "+name)
 return ast.literal_eval(hits[0].value)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"-I -S -B")
 ap=argparse.ArgumentParser()
 for name in("basis","producer","edits","expected-population","output"):ap.add_argument("--"+name,required=True,type=Path)
 a=ap.parse_args();out=a.output
 need(out.is_absolute()and not out.exists()and shutil.disk_usage(out.parent).free>=20*(1<<30),"new source-only identity and original20GiB floor")
 out.mkdir()
 report=dict(schema="heptatorch.branch252.python-source-check.v1",status="FAIL",Torch_executed=False,HIA_executed=False,native_executed=False,reference_started=False,candidate2962_qualified=False)
 try:
  paths=[(a.basis,PARENT),(a.producer,PRODUCER),(a.edits,EDITS),(a.expected_population,POPULATION)]
  originals={};states={}
  for path,wanted in paths:
   raw,state=read_fixed(path,wanted);originals[str(path)]=raw;states[str(path)]=state
  old=originals[str(a.basis)];new=originals[str(a.producer)];edits=json.loads(originals[str(a.edits)])
  need(len(edits)==10,"ten complete source edits")
  forward=old.decode("ascii")
  for e in edits:
   need(forward.count(e["old"])==1 and forward.index(e["old"])==e["offset_at_edit"],"entire exact forward source")
   forward=forward[:e["offset_at_edit"]]+e["new"]+forward[e["offset_at_edit"]+len(e["old"]):]
  need(forward.encode("ascii")==new,"whole candidate equals complete forward transform")
  inverse=new.decode("ascii")
  for e in reversed(edits):
   at=e["offset_at_edit"];need(inverse[at:at+len(e["new"])]==e["new"],"complete exact inverse position")
   inverse=inverse[:at]+e["old"]+inverse[at+len(e["new"]):]
  need(inverse.encode("ascii")==old,"entire original168 bytes restored")
  oldtree=ast.parse(old);tree=ast.parse(new);oldf,newf=function_map(oldtree),function_map(tree)
  need(set(newf)-set(oldf)=={"branch_population","clone_hook","observe_branch"}and set(oldf)<=set(newf),"exact new helpers and all original names")
  unchanged=[]
  for name,node in oldf.items():
   if name=="main":continue
   before=ast.get_source_segment(old.decode("ascii"),node);after=ast.get_source_segment(new.decode("ascii"),newf[name])
   need(before==after and ast.dump(node,include_attributes=False)==ast.dump(newf[name],include_attributes=False),"entire unchanged original function "+name)
   unchanged.append(dict(name=name,**pin(before.encode("ascii"))))
  need(len(unchanged)==15,"all15 original non-main functions unchanged")
  layouts=literal_assignment(tree,"layouts");need(layouts==literal_assignment(oldtree,"layouts")and len(layouts)==7,"all seven original leaves")
  names=literal_assignment(tree,"target_names");need(names==["leaf","branch0-clone0","branch0-clone1","branch1-clone0","branch1-clone1"],"all five exact target roles")
  step_loops=[n for n in ast.walk(tree)if isinstance(n,ast.For)and isinstance(n.target,ast.Tuple)and isinstance(n.target.elts[0],ast.Name)and n.target.elts[0].id=="step"]
  need(len(step_loops)==1,"one branch backward sequence")
  enum=step_loops[0].iter;need(isinstance(enum,ast.Call)and isinstance(enum.func,ast.Name)and enum.func.id=="enumerate"and len(enum.args)==1,"exact enumerate sequence")
  zipped=enum.args[0];need(isinstance(zipped,ast.Call)and isinstance(zipped.func,ast.Name)and zipped.func.id=="zip"and len(zipped.args)==2,"exact zip branch/rotation")
  branches=list(ast.literal_eval(zipped.args[0]));rotations=list(ast.literal_eval(zipped.args[1]))
  need(branches==[0,1,0]and rotations==[0,5,11],"original three seed rotations and branch sequence")
  ns={"itertools":itertools}
  exec(compile(ast.fix_missing_locations(ast.Module(body=[newf["view_population"],newf["branch_population"]],type_ignores=[])),"only-two-pure-population-functions","exec",dont_inherit=True,optimize=0),ns)
  expected_presence=[[True,True,True,False,False],[True,True,True,True,True],[True,True,True,False,False]]
  expected_pairs=list(itertools.combinations(range(4),2));cases=[];equal_metadata=[]
  for dtype in(5,6):
   for leaf in layouts:
    relative=addresses(leaf["shape"],leaf["stride"]);extent=max(relative)+1;capacity=extent+4
    need(leaf["offset"]==1 and len(set(relative))<len(relative),"original overlapping leaf")
    views=ns["view_population"](leaf,extent)
    expected_views=[
     dict(label="wide_overlap_zero_origin",shape=[2,extent+1,1],stride=[1,1,1],offset=0),
     dict(label="wide_overlap_leaf_origin",shape=[2,extent+1,1],stride=[1,1,1],offset=1),
     dict(label="step2_overlap_zero_origin",shape=[2,2,1],stride=[2,2,1],offset=0),
     dict(label="tail_overlap",shape=[2,2,1],stride=[1,1,1],offset=extent)]
    need(views==expected_views,"all four original pure-view outputs unchanged")
    pairs=ns["branch_population"](leaf,extent)
    need(len(pairs)==6,"all six pairs")
    for pair_index,pair in enumerate(pairs):
     indices=pair["view_indices"]
     need(pair["pair_index"]==pair_index and tuple(indices)==expected_pairs[pair_index]and pair["views"]==[views[i]for i in indices],"exact actual producer pair")
     actual=check_pair(indices,views,capacity);pair_views=pair["views"]
     same_metadata=all(pair_views[0][k]==pair_views[1][k]for k in("shape","stride","offset"))
     for pattern in("positive_integers","mixed_special","signed_zero"):
      cid="d%d-%s-p%d-%s__%s-%s"%(dtype,leaf["label"],pair_index,pair_views[0]["label"],pair_views[1]["label"],pattern)
      visited=[False,False];steps=[];held_count=0;hooks=[0]*5
      for step,(branch,rotation)in enumerate(zip(branches,rotations)):
       v=pair_views[branch];ss=[2*n for n in canonical(v["shape"])];sa=addresses(v["shape"],ss,1)
       selected=[0,1+2*branch,2+2*branch];deltas=[int(i in selected)for i in range(5)];hooks=[a+b for a,b in zip(hooks,deltas)]
       visited[branch]=True;presence=[True,visited[0],visited[0],visited[1],visited[1]]
       need(presence==expected_presence[step],"all5 nullability states")
       held_count+=sum(presence)
       steps.append(dict(step=step,branch_index=branch,rotation=rotation,gradient_presence=presence,visited_targets=selected,hook_deltas=deltas,held_observations_so_far=held_count,seed_shape=v["shape"],seed_stride=ss,seed_offset=1,seed_addresses=sa,seed_capacity_words=max(sa)+4,clear_all_five_after=step==1))
       if step==1:visited=[False,False]
      need(hooks==[3,2,2,1,1]and held_count==11,"all nine hooks and eleven planned holdings")
      cases.append(dict(id=cid,dtype=dtype,pattern=pattern,leaf=leaf,pair_index=pair_index,view_indices=indices,views=pair_views,views_absolute_addresses=actual,leaf_relative_addresses=relative,leaf_extent=extent,original_leaf_capacity_words=capacity,view_metadata_equal=same_metadata,required_distinct_actual_view_objects=True,clone_depth_per_branch=2,gradient_targets=names,steps=steps,actual_Torch_executed=False,native_candidate_qualified=False))
      if same_metadata:equal_metadata.append(cid)
  population=dict(schema="heptatorch.branch252.complete-integer-population.v1",cases=cases,cases_count=252,planned_backward_calls=756,source_only=True)
  need(len(cases)==252 and len({x["id"]for x in cases})==252 and population==json.loads(originals[str(a.expected_population)]),"all252 complete rows equal independent V8 plan")
  need(len(equal_metadata)==6 and all("rank6_all_zero-p4-"in x for x in equal_metadata),"do not remove original coincident-metadata families")
  controls=[]
  for name,fn in [
   ("nonoverlapping_view",lambda:check_view(dict(shape=[2,2,1],stride=[2,1,1],offset=0),5)),
   ("past_original_capacity",lambda:check_view(dict(shape=[2,2,1],stride=[2,2,1],offset=1),5)),
   ("unplanned_empty",lambda:check_view(dict(shape=[2,0,1],stride=[1,1,1],offset=0),5)),
   ("duplicate_view_family",lambda:check_pair([0,0],ns["view_population"](layouts[0],3),7)),
   ("unknown_view_family",lambda:check_pair([0,4],ns["view_population"](layouts[0],3),7))]:
   try:fn()
   except AssertionError:controls.append(dict(name=name,rejected=True))
   else:raise AssertionError("bad geometry admitted "+name)
  need(len(controls)==5 and "torch"not in sys.modules,"only five integer reject controls")
  for path,wanted in paths:
   after,state=read_fixed(path,wanted);need(after==originals[str(path)]and state==states[str(path)],"all complete input bytes/physical identities unchanged")
  for name,raw in [("basis-dual168.py",old),("producer.py",new),("edits.json",originals[str(a.edits)]),("population.json",originals[str(a.expected_population)]),("executed.py",Path(__file__).read_bytes())]:
   with (out/name).open("xb")as stream:stream.write(raw)
  report.update(status="PASS_BRANCH252_COMPLETE_PYTHON_AST_SOURCE_INVERSE_AND_INTEGER_POPULATION_ONLY",parent=PARENT,producer=PRODUCER,whole_forward_equal=True,whole_inverse_equal=True,Python_AST_checked=True,unchanged_original_functions=unchanged,added_functions=["branch_population","clone_hook","observe_branch"],cases=252,planned_backwards=756,all_original_physical_capacities_preserved=True,complete_population_equals_fixed_V8=True,original_inputs_unchanged=True,coincident_view_metadata_cases=equal_metadata,controls=controls,inputs={str(p):dict(identity=w,physical=states[str(p)])for p,w in paths})
 except BaseException:
  report["error"]=traceback.format_exc()
 save(out/"report.json",report)
 print(json.dumps({k:report.get(k)for k in("status","cases","planned_backwards","Python_AST_checked","error")},sort_keys=True),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
