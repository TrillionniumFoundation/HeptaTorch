"""Validate history failures with in-memory indexes and rehashed ancestors."""
import copy,json,pathlib
def run(C,top_raw,top_path,expected_raws,history_root,read,positive):
 def need(v,m):
  if not v:raise ValueError(m)
 def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 paths=[];raws=[];indexes=[];p=pathlib.Path(top_path);raw=top_raw
 for depth in range(6):
  paths.append(p);raws.append(raw);v=C.parse(raw);indexes.append(v)
  if depth<5:p=pathlib.Path(v["parent_index"]["path"]);raw=read(p,v["parent_index"])
 need(len(positive["levels"])==6 and positive["complete_file_occurrences"]==660,"positive complete history")
 controls=[]
 def case(name,depth,mutation,expect,*,raw_mutation=None,payload=None,skip=None):
  modified=copy.deepcopy(indexes)
  if mutation is not None:mutation(modified[depth])
  overrides={}
  for d in reversed(range(6)):
   v=modified[d]
   if d<5:
    target=skip if skip is not None and d==depth else d+1
    if not (d==depth and name in("parent-outside-root","parent-extra-field","parent-bool-size")):
     v["parent_index"]=dict(path=str(paths[target]),**C.pin(overrides[str(paths[target])]))
   body=enc(v)
   if d==depth and raw_mutation is not None:body=raw_mutation(body)
   overrides[str(paths[d])]=body
  if payload is not None:overrides[payload[0]]=payload[1]
  reads=[];outside=[];root=pathlib.Path(history_root)
  def virtual_read(path,expected):
   path=pathlib.Path(path);reads.append(str(path))
   if path!=root and root not in path.parents:outside.append(str(path));raise AssertionError("outside virtual read")
   body=overrides.get(str(path))
   return read(path,expected)if body is None else body
  actual=overrides[str(paths[0])]
  try:C.verify(actual,paths[0],expected_raws,history_root,virtual_read)
  except ValueError as error:
   need(expect in str(error),"wrong rejection for "+name+": "+str(error));need(not outside,"no external read for "+name)
   controls.append(dict(name=name,depth=depth,rejected=True,error=str(error),expected_error_fragment=expect,
    complete_original_top=C.pin(top_raw),mutated_top=C.pin(actual),ancestors_rehashed=True,
    original_indexes_unchanged=True,physical_files_unchanged=True,
    virtual_index_inputs=[dict(path=str(p),**C.pin(overrides[str(p)]))for p in paths],
    read_count=len(reads),outside_reads=outside))
  else:raise ValueError("mutation accepted: "+name)
 def change_count(v):v["instructions"]+=1
 case("top-semantic-count",0,change_count,"semantic field instructions")
 case("terminal-semantic-count",5,lambda v:v["counts"].update(instructions=v["counts"]["instructions"]+1),"semantic field counts")
 case("deep-index-extra-field",4,lambda v:v.update(unexpected=True),"index fields")
 case("deep-missing-client",3,lambda v:v["client14"].pop(next(iter(v["client14"]))),"complete source-history110 members")
 def bad_member(v):v["source82"][next(iter(v["source82"]))]["sha256"]="0"*64
 case("deep-member-identity",5,bad_member,"fixed complete source-history member metadata")
 def outside_parent(v):v["parent_index"]["path"]="/not-source-history/INDEX.json"
 case("parent-outside-root",2,outside_parent,"locator outside declared history")
 def outside_source(v):
  name=next(iter(v["source82"]));v["source82"][name]["path"]="/not-source-history/source82/"+name
 case("member-outside-root",5,outside_source,"locator outside declared history")
 case("frozen-predecessor-identity",2,lambda v:v["frozen_parent_index"].update(sha256="0"*64),"exact frozen predecessor identity")
 case("skipped-predecessor",2,None,"complete source-history index fields"if set(indexes[3])!=set(indexes[4])else"unchanged source-history semantic field",skip=4)
 case("duplicate-top-json",0,None,"duplicate source-history key",raw_mutation=lambda b:b.replace(b"{",b'{"schema":"duplicate",',1))
 case("duplicate-deep-json",5,None,"duplicate source-history key",raw_mutation=lambda b:b.replace(b"{",b'{"schema":"duplicate",',1))
 case("parent-extra-field",2,lambda v:v["parent_index"].update(unexpected=True),"fixed complete expected predecessor edge")
 case("parent-bool-size",2,lambda v:v["parent_index"].update(bytes=True),"bounded actual predecessor identity")
 name=next(iter(indexes[5]["source82"]));e=indexes[5]["source82"][name];body=read(pathlib.Path(e["path"]),e)
 case("complete-source-byte-change",5,None,"complete source-history physical identity",payload=(e["path"],body+b"\n"))
 try:C.verify(top_raw,top_path,expected_raws[:-1],history_root,read)
 except ValueError as error:
  need("complete fixed six-level" in str(error),"fixed history length rejection")
  controls.append(dict(name="missing-fixed-terminal",rejected=True,error=str(error),original_indexes_unchanged=True,physical_files_unchanged=True))
 else:raise ValueError("incomplete fixed history accepted")
 changed_path=indexes[0]["client14"][next(iter(indexes[0]["client14"]))]["path"];seen=0
 def changed_late(path,expected):
  nonlocal seen
  body=read(path,expected)
  if str(path)==changed_path:
   seen+=1
   if seen>=2:return body+b"\n"
  return body
 try:C.verify(top_raw,top_path,expected_raws,history_root,changed_late)
 except ValueError as error:
  need("whole source history unchanged after traversal" in str(error),"repeat-read stability rejection")
  controls.append(dict(name="changed-during-final-readback",rejected=True,error=str(error),original_indexes_unchanged=True,physical_files_unchanged=True))
 else:raise ValueError("late input change accepted")
 for p,b in zip(paths,raws):need(read(p,C.pin(b))==b,"original index retained after controls")
 need(len(controls)==16 and all(x["rejected"]for x in controls),"all16 history rejection controls")
 return dict(schema="r47.ci18.complete-parent-chain-controls.v1",status="PASS_POSITIVE660_AND16_REJECTIONS",
  positive_index_count=6,positive_file_occurrences=660,negative_controls=controls,negative_control_count=16,
  original_index_bytes_unchanged=True,all_payloads_unchanged=True,virtual_mutations_only=True,
  compiler_executed=False,native_executed=False)
