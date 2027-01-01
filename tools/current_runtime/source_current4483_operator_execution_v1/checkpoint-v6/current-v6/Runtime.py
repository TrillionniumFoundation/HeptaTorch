#!/usr/bin/env python3
"""Explicit current917d inputs and phases for the complete original SOURCE main.
The original147 population is retained as an independently named reference.
No prior origin, source-only or finite-model result grants this SOURCE run.
"""
from __future__ import annotations
import copy,hashlib,json,os,resource,stat,sys,types
from pathlib import Path
RESOURCE={"timeout_seconds":180,"memory_max_bytes":2147483648}
UNIT="heptatorch-current4483-source-7d8a-v6.service"
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
RP="tools/current_runtime/source/runtime.hepta"
PINS={
 "Parent":{"bytes":14410,"sha256":"875b33158ae4674a9319a6669d1b933de4873797857675873b5e950b813f503b"},
 "Query":{"bytes":39183,"sha256":"09bf0b2d10fcb7322d4027972d367deee66558a2250890a1811a9833f7bba9e8"},
 "CoreManifest":{"bytes":5058,"sha256":"c58782469bd4b4aa2d6288a22bdb365af9adc627d697b6f0210d78ed26012309"}}
PHYSICAL={"bytes":15674964,"sha256":"917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2"}
REFERENCE={"bytes":15697409,"sha256":"38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6"}
SEMANTIC={"bytes":15690136,"sha256":"dbd1d67d24a8c51367276aebfd0114520ab11d8da8861708827e1a950d9544e3"}
COUNTS={"functions":4483,"blocks":44388,"instructions":210013,"external_calls":26550,
        "unit_count":64,"unit_function_instances":4513}
STAGE_NAMES={"SOURCE_CURRENT.py","RUN_SOURCE_CURRENT.py","AI_SOURCE_IO.py","IO_BINDINGS.json",
 "ORIGINAL_SOURCE_SUPERVISOR.py","SOURCE_SUPERVISOR_CPU_WEIGHT.py","LOCAL_STAGE_ENTRY.py",
 "CURRENT_INPUTS.json","RUN_SOURCE_INPUTS.json","MODEL_ENTITY_RELOCATION.py",
 "CHECK_MODELS_RELOCATED.py","MODEL_BINDING_CHECK_RELOCATED.py","MODEL_ENTITY_BINDING.json",
 "ORIGINAL_POSTCHECK_WHOLE_INVERSE.json","ORIGINAL_BINDING_WHOLE_INVERSE.json","CURRENT_ASSETS.json",
 "FULL_SEMANTIC_CORE_CURRENT.py","CORE_GROUP_TASK_CURRENT.py","CURRENT_SOURCE_SUPPORT.py",
 "PAGE_CURSOR_QUERY_INTEGRATION.py","PAGE_CURSOR_QUERY_GROUP_TASK.py","PAGE_CURSOR_QUERY_INPUTS.json",
 "QUERY_ASSET_UNIT_BINDING.json","CURRENT_TARGET_INTEGRATION.py","CURRENT_STATIC_REQUEST.json",
 "CURRENT_PHYSICAL_GATE.py"}
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):
 need(type(raw)is bytes,"whole bytes")
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(rows):
 out={}
 for name,value in rows:need(name not in out,"unique JSON key");out[name]=value
 return out
def parse(raw):return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda x:need(False,"finite JSON"))
def path(value):
 need(type(value)is str and value and "\x00"not in value,"explicit path")
 p=Path(value);need(p.is_absolute()and str(p)==value and not value.startswith("//")and ".."not in p.parts,
                   "normalized absolute path")
 return p
def row(value,want=None):
 need(type(value)is dict and set(value)=={"path","bytes","sha256"}and type(value["bytes"])is int
      and value["bytes"]>=0 and type(value["sha256"])is str and len(value["sha256"])==64
      and all(c in"0123456789abcdef"for c in value["sha256"]),"complete exact row")
 path(value["path"])
 if want is not None:need(ident(value)==want,"fixed entire input")
 return dict(value)
def module(raw,name,source):
 need(name not in sys.modules,"unique executed module")
 m=types.ModuleType(name);m.__file__=source;sys.modules[name]=m
 try:exec(compile(raw,source,"exec"),m.__dict__)
 except BaseException:del sys.modules[name];raise
 return m

REFERENCE_SOURCE_CONTROL={"path":"/heptatorch/current4483-reference147-controls-v1/SOURCE_CURRENT.py",
 "bytes":58191,"sha256":"8626d045e38c2b634231c678ba77c4b005a75b98b19420a5a5761e83b9227223"}
REFERENCE_CORE_CONTROL={"bytes":137873,"sha256":"7b35208a113a484d5ca6934c4f029791d069370e0d1a2c3bf324c717edf391e2"}
class Runtime:
 def __init__(self,strict,config_path,digest,source_path):
  need(callable(strict)and type(digest)is str and len(digest)==64
       and all(c in"0123456789abcdef"for c in digest),"original reader and whole configured manifest SHA")
  self.strict=strict;self.config_path=path(str(config_path));self.raw=strict(self.config_path)
  need(pin(self.raw)["sha256"]==digest,"exact complete manifest before parsing")
  self.q=parse(self.raw);q=self.q
  need(type(q)is dict and set(q)=={"schema","resource","unit","source","own","Parent","Query",
       "CoreManifest","CoreModules","QueryModules","constructor","query_proofs","fresh",
       "reference_io","additional_inputs","source_output","full_SOURCE_admission"},
       "closed complete current SOURCE binding contract")
  need(q["schema"]=="heptatorch.current4483.full-source-explicit-bindings.v1"
       and q["resource"]==RESOURCE and q["unit"]==UNIT and q["full_SOURCE_admission"]is None,
       "only original budget and new explicit SOURCE identity")
  self.own=row(q["own"]);need(self.own["path"]==str(Path(__file__).absolute())
       and strict(self.own["path"],self.own)==Path(__file__).read_bytes(),"entire actual runtime helper")
  self.source=row(q["source"]);need(self.source["path"]==str(Path(source_path).absolute()),
       "same actual full SOURCE entry")
  strict(self.source["path"],self.source)
  self.config_row=dict(path=str(self.config_path),**pin(self.raw))
  self.extra={};self.actual={};self.extra_initial={}
  need(type(q["additional_inputs"])is list,"explicit complete new input list")
  logical_names=[];actual_names=[]
  for item in q["additional_inputs"]:
   need(type(item)is dict and set(item)=={"logical","actual"},"one explicit current input mapping")
   logical=row(item["logical"]);actual=row(item["actual"])
   need(ident(logical)==ident(actual),"full original current input identity retained")
   need(logical["path"]not in self.extra and actual["path"]not in self.actual,"bijective new input mapping")
   self.extra[logical["path"]]=actual;self.actual[actual["path"]]=actual
   logical_names.append(logical["path"]);actual_names.append(actual["path"])
  need(logical_names==sorted(logical_names)and len(actual_names)==len(set(actual_names)),
       "entire new input role list sorted and unique")
  self.io=None
  def take(r,want=None):
   r=row(r,want);raw=self.read(r["path"],r);need(pin(raw)==ident(r),"whole immutable control")
   return raw
  self.reference_source=row(REFERENCE_SOURCE_CONTROL)
  need(self.reference_source["path"]in self.extra
       and ident(self.source)!=ident(self.reference_source),"distinct actual and historical SOURCE controls")
  take(self.reference_source)
  self.Parent=module(take(q["Parent"],PINS["Parent"]),"_source4483_complete_parent",q["Parent"]["path"])
  self.Query=module(take(q["Query"],PINS["Query"]),"_source4483_complete_query",q["Query"]["path"])
  self.core=self.Parent.bind_modules(q["CoreModules"],self.read)
  self.query=self.Query.bind(q["QueryModules"],q["Query"],self.read)
  need(self.core["modules"]["PhysicalGate"].SOURCE_PARENT_UNIT==UNIT
       and self.query["modules"]["PhysicalGate"].SOURCE_PARENT_UNIT==UNIT,"same new actual gate identity")
  self.G=self.core["modules"]["PhysicalGate"]
  self.manifest_raw=take(q["CoreManifest"],PINS["CoreManifest"]);self.manifest=parse(self.manifest_raw)
  need(self.manifest["source_unit"]==UNIT and self.manifest["resource"]==RESOURCE
       and self.manifest["physical_runtime"]==PHYSICAL and self.manifest["semantic_runtime"]==SEMANTIC
       and self.manifest["physical_expected"]==COUNTS and self.manifest["full_SOURCE_admission"]is None
       and self.manifest["Core_gate_grant_issued"]is False,"all fixed current Core inputs and no inherited authority")
  for r in self.manifest["inputs"].values():take(r)
  self.Parent.constructor_rows(self.core["modules"]["Model35"],q["constructor"])
  need(set(q["query_proofs"])==set(self.Query.PROOF_INPUTS),"all three complete Query proofs")
  for name,r in q["query_proofs"].items():take(r,self.Query.PROOF_INPUTS[name])
  ri=q["reference_io"]
  need(type(ri)is dict and set(ri)=={"settings","stage_manifest"},"same complete original IO stage roles")
  settings_raw=take(ri["settings"]);settings=parse(settings_raw)
  stage_raw=take(ri["stage_manifest"]);stage=parse(stage_raw)
  need(set(stage["files"])==STAGE_NAMES and stage["resource"]==RESOURCE,
       "all26 unchanged original stage roles and original budget")
  stage_root=path(settings["stage_root"])
  need(ri["stage_manifest"]["path"]==str(stage_root/"CONTROL_MANIFEST.json")
       and ri["settings"]["path"]==str(stage_root/"IO_BINDINGS.json")
       and self.source["path"]==str(stage_root/"SOURCE_CURRENT.py")
       and stage["files"]["SOURCE_CURRENT.py"]==ident(self.source),
       "actual SOURCE stage and settings full byte identities")
  active_io=q["QueryModules"]["IO"]
  need(active_io["path"]==str(stage_root/"AI_SOURCE_IO.py")
       and stage["files"]["AI_SOURCE_IO.py"]==ident(active_io)
       and stage["files"]["IO_BINDINGS.json"]==ident(ri["settings"]),
       "same exact Query IO class/control and complete stage binding")
  need(settings["original_query"]==q["QueryModules"]["Query"]
       and settings["source_output"]==q["source_output"],"one actual active Query and owned output")
  self.io=self.query["modules"]["IO"].load(strict,settings_raw,ri["settings"],stage,ri["stage_manifest"])
  need(type(self.io)is self.query["modules"]["IO"].AliasIO,"exact shared original IO class")
  reserved=set(self.io.files)|set(self.io.actual_files)|set(self.io.stage_files)|set(self.io.fixed_documents)|set(self.io.current_files)
  for logical,actual in self.extra.items():
   need(logical not in reserved and actual["path"]not in reserved
        and not any(path(logical).is_relative_to(r)or path(actual["path"]).is_relative_to(r)
                    for r in(self.io.input_root,self.io.stage_root,*self.io.output_roots)),
        "new inputs cannot shadow any original input, stage or output authority")
  for r in self.extra.values():
   b=strict(r["path"],r);need(pin(b)==ident(r),"every complete additional input read")
   self.G.whole(Path(r["path"]),r)
   self.extra_initial[r["path"]]=copy.deepcopy(self.G.WATCH[r["path"]])
  fresh=q["fresh"]
  need(type(fresh)is dict and set(fresh)=={"repo","candidate_package","parent_package","origin_root",
       "reader_report","controls","output","head","reader_report_bytes","reader_report_sha256"},
       "complete exact fresh-origin physical roles")
  self.fresh=types.SimpleNamespace(**fresh)
  for name in("repo","candidate_package","parent_package","origin_root","reader_report","controls","output"):
   setattr(self.fresh,name,path(getattr(self.fresh,name)))
  need(self.fresh.output==path(q["source_output"])/"physical-current64","one independent actual gate output")
  self.source_output=path(q["source_output"]);self.reference=None;self.current=None
  self.current_rows=None;self.fresh_binding=None;self.gate_result=None
  self.gate_controls={name:self.G.whole(self.fresh.controls/name,want)for name,want in self.G.CONTROL_PINS.items()}

 def read(self,value,expected=None):
  key=str(path(str(value)));selected=self.extra.get(key,self.actual.get(key))
  if selected is not None:
   if expected is not None:need(ident(row(dict(path=key,**ident(expected))))==ident(selected),"new exact input pin")
   raw=self.strict(selected["path"],selected);need(pin(raw)==ident(selected),"whole delegated additional read")
   return raw
  if self.io is None:
   declared=[self.own,self.source,self.config_row]
   declared.extend(row(self.q[k])for k in("Parent","Query","CoreManifest"))
   declared.extend(row(r)for r in self.q["CoreModules"].values())
   declared.extend(row(r)for r in self.q["QueryModules"].values())
   declared.extend(row(r)for r in self.q["reference_io"].values())
   match=[r for r in declared if r["path"]==key]
   need(match and all(r==match[0]for r in match),"only complete bootstrap controls before original IO binding")
   if expected is not None:need(ident(expected)==ident(match[0]),"whole bootstrap expected pin")
   return self.strict(key,match[0])
  return self.io.read(value,expected)

 def bind_reference(self,current,prepared,reference_groups,reference_rows):
  need(self.reference is None and pin(reference_groups["source82"][RP])==REFERENCE,
       "one complete separately retained original147 reference")
  need(current["q"]["current_endpoint"]==self.io.settings["current_endpoint"]
       and prepared["endpoint"]["after"]==reference_groups
       and prepared["physical_context"]["after"]==reference_groups,"same original reference preparation")
  need(all(len(reference_groups[g])==len(reference_rows[g])==n
           and set(reference_groups[g])==set(reference_rows[g])for g,d,n in GROUPS),
       "all110 original reference physical roles")
  producer_controls=dict(schema="r47.current47.core-control-binding.v1",
       manifest=current["q"]["core_assets"],source=current["q"]["source"],
       core=current["q"]["modules"]["core"],source_unit=current["core"]["source_unit"])
  need(producer_controls["source"]==self.source
       and ident(producer_controls["core"])==REFERENCE_CORE_CONTROL,
       "actual producer SOURCE and byte-exact original Core remain separate roles")
  need(pin(self.read(self.reference_source["path"],self.reference_source))==ident(REFERENCE_SOURCE_CONTROL)
       and pin(self.read(producer_controls["core"]["path"],producer_controls["core"]))==REFERENCE_CORE_CONTROL,
       "both complete original historical reference control bodies reread")
  self.reference=dict(endpoint=copy.deepcopy(current["q"]["current_endpoint"]),
       groups=reference_groups,rows=reference_rows,
       original_query=current["q"]["modules"]["query"],
       original_query_task=current["q"]["modules"]["query_task"],
       original_page_inputs=copy.deepcopy(current["query"]["page_inputs"]),
       producer_core_controls=producer_controls,
       core_controls=dict(producer_controls,source=dict(self.reference_source)))
  return self.reference

 def materialize_candidate(self,out,put):
  need(self.reference is not None and self.current is None and Path(out)==self.source_output,
       "only one current110 materialization after complete reference populations")
  G=self.G
  G.same_head(self.fresh.repo,self.fresh.head)
  actual,profile,reader,fresh=G.bind_fresh(self.fresh,self.gate_controls)
  need(pin(actual["source82/"+RP])==PHYSICAL and len(profile["files"])==110,
       "actual unchanged current917d complete source population")
  groups={g:{}for g,d,n in GROUPS};rows={g:{}for g,d,n in GROUPS};members=[]
  for g,d,n in GROUPS:
   names=sorted(k[len(d)+1:]for k in profile["files"]if k.startswith(d+"/"))
   need(len(names)==n,"all actual current member names")
   for name in names:
    raw=actual[d+"/"+name];p=G.relative(self.source_output/"candidate"/d,name)
    written=put(p,raw);need(written==dict(path=str(p),**pin(raw)),"create-only whole current SOURCE output")
    need(self.read(written["path"],written)==raw,"full current output readback using original reader")
    G.whole(p,written)
    groups[g][name]=raw;rows[g][name]=written
    members.append(dict(group=g,name=name,source_written=written,
                        source_written_entity=copy.deepcopy(G.WATCH[str(p)]),
                        production_input=dict(path=str(G.relative(self.fresh.candidate_package,d+"/"+name)),
                                              **pin(raw))))
  need(len(members)==110 and len({r["source_written"]["path"]for r in members})==110,
       "all110 actual new output entities independent of reference147")
  binding=parse(G.whole(self.fresh.origin_root/"PRODUCTION_ORIGIN_BINDING.json"))
  endpoint={k:binding[k]for k in("source_index","original_index","member_path_map")}
  need(ident(endpoint["source_index"])==ident(endpoint["original_index"])==fresh["fresh_origin_index"],
       "new actual origin identity, no old source index reuse")
  self.current=groups;self.current_rows=rows;self.fresh_binding=fresh;self.endpoint=endpoint
  self.member_map=put(self.source_output/"CURRENT4483_SOURCE_WRITTEN_MEMBER_MAP.json",dict(
      schema="heptatorch.current4483.full-source-written-members.v1",
      endpoint=endpoint,fresh_origin=fresh,members=members,
      member_counts={g:n for g,d,n in GROUPS},total_bytes=sum(r["source_written"]["bytes"]for r in members),
      reference_runtime=REFERENCE,current_runtime=PHYSICAL,only_locator_changes=True,
      independently_written_current_entities=True,Core_gate_grant_issued=False,full_SOURCE_admission=None))
  del actual
  return groups,rows,endpoint,self.member_map

 def start_query(self,C,context,joint,root_joint,prepared,query_fixed,query_root,out,start_ns,put,packed,mark):
  need(self.reference is not None and self.current is not None,"both complete source endpoints")
  original=self.reference
  page=copy.deepcopy(original["original_page_inputs"])
  need(page["integration"]==original["original_query"],"entire original integration role before exact unit-only substitution")
  page["integration"]=dict(self.q["QueryModules"]["Query"])
  reference_context=prepared["physical_context"]
  current_binding=reference_context["current_physical_binding"]
  need(current_binding is prepared["physical_binding"]
       and reference_context["physical_parsed"]is prepared["parsed"]
       and current_binding["current_endpoint"]==original["endpoint"],
       "same actual current147 binding, parsed source and endpoint")
  reference_counts=dict(current_binding["counts"])
  need(reference_counts==dict(functions=4470,blocks=44441,instructions=210404,external_calls=26562,unit_count=64)
       and {k:prepared["parsed"][k]for k in("functions","blocks","instructions")}
           =={k:reference_counts[k]for k in("functions","blocks","instructions")},
       "complete current147 physical population from its original binding and parser")
  return self.Query.start_current_query(self.query,self.q["query_proofs"],self.fresh,
      self.current,self.current_rows,C,context,root_joint["query"],original["groups"],prepared["parsed"],
      reference_context,original["rows"],dict(parent=joint["after"],counts=dict(reference_counts)),
      query_fixed,query_root,original["endpoint"],page,self.io,out,start_ns,self.source,
      self.read,put,packed,mark)

 def start_core(self,C,JI,RC,root_joint,fixed,feature_context,core_fixed,core_root,out,
                put,packed,mark,memory_mark,start_ns,source_program,M):
  need(self.current is not None and self.io.ci147_query_context is None,"Query complete and released before Core")
  need(feature_context["current_controls"]==self.reference["producer_core_controls"],
       "same complete actual producer Core binding from the original SUP path")
  need("current_reference_controls"not in feature_context,
       "reference Core binding is installed exactly once before the new actual binding")
  feature_context["current_reference_controls"]=copy.deepcopy(self.reference["core_controls"])
  feature_context["current_after"]=self.current
  feature_context["M"]=M
  feature_context["current_controls"]=dict(
      schema="heptatorch.current4483.full-source.core-control-binding.v1",
      manifest=self.q["CoreManifest"],source=self.source,core=self.q["CoreModules"]["Core"],source_unit=UNIT)
  return self.Parent.start_core(self.core,self.q["constructor"],C,JI,RC,root_joint,fixed,feature_context,
      self.current,self.current_rows,core_fixed,core_root,out,self.read,put,packed,mark,memory_mark,start_ns,source_program)

 def gate(self,task,out,packed,mark,memory_mark,start_ns):
  need(self.gate_result is None,"one actual complete new physical gate")
  result=self.Parent.authorize_actual_physical_gate(self.core,task,self.fresh,self.current,
      self.current_rows,out,packed,mark,memory_mark,start_ns)
  need(result["physical_context"]["counts"]==COUNTS,"whole actual current gate authority")
  self.gate_result=result
  return result

 def collect(self,task,out,put):
  need(self.gate_result is not None,"actual gate before original model collection")
  return self.Parent.collect_core(self.core,self.q["constructor"],task,self.read,put,out)

 def finalize(self,out,put,reference_readback,query_result,core_result,projection):
  need(Path(out)==self.source_output and self.gate_result is not None,"same independently owned complete SOURCE")
  need(reference_readback["status"]=="PASS_ORIGINAL587_AND_ALL_ADDED_CURRENT_INPUTS"
       and reference_readback["original_logical_reads"]==587
       and reference_readback["original_total_bytes"]==111588297
       and reference_readback["all_workers_joined"]is True
       and reference_readback["original_reader_unchanged"]is True
       and reference_readback["all_reads_after_models_and_collection"]is True,
       "entire actual original reference tail plus all original extra input comparisons")
  need(core_result["status"]=="PASS_ALL_FIVE_CURRENT_SOURCE_ORIGINAL_POPULATIONS"
       and core_result["current_function_count"]==4483 and core_result["owner_function_rows"]==157
       and core_result["owner_helper_rows"]==27 and core_result["all_original_populations_retained"]is True
       and core_result["all_original_population_results_compared"]is True,
       "actual complete current five-group model population")
  need(query_result["status"]=="PASS_FOUR_ORIGINAL_QUERY_GROUPS_AND_CURRENT_WHOLE_SSA"
       and "current4483_source_bridge"in query_result["current_page_cursor"],
       "actual complete Query child and current source sidecar")
  bridge=self.Query.fixed_row(query_result["current_page_cursor"]["current4483_source_bridge"])
  qr=parse(self.read(bridge["path"],bridge))
  need(qr["status"]=="PASS_CURRENT4483_BOUND_FOUR_QUERY_GROUPS_AND_WHOLE_SSA"
       and qr["current_physical_runtime"]==PHYSICAL and qr["actual_model_runtime"]==REFERENCE
       and qr["Core_gate_grant_issued"]is False and qr["full_SOURCE_admission"]is None,
       "Query relation does not inherit a Core or SOURCE grant")
  need(projection["decoded"]==self.Parent.PROJECTION,"entire actual35 source proof")
  rows=[];G=self.G
  for item in self.q["additional_inputs"]:
   logical,actual=item["logical"],item["actual"]
   raw=self.read(logical["path"],logical);need(pin(raw)==ident(actual),"complete additional post-model read")
   G.whole(Path(actual["path"]),actual)
   need(G.WATCH[actual["path"]]==self.extra_initial[actual["path"]],"same additional original nine-field entity")
   rows.append(dict(logical=logical,actual=copy.deepcopy(G.WATCH[actual["path"]]),result=pin(raw)))
  current_rows=[]
  for group,directory,count in GROUPS:
   for name,r in self.current_rows[group].items():
    need(self.read(r["path"],r)==self.current[group][name],"all110 current post-model full byte comparisons")
    G.whole(Path(r["path"]),r);current_rows.append(copy.deepcopy(G.WATCH[r["path"]]))
  actual,profile,reader,fresh=G.bind_fresh(self.fresh,self.gate_controls)
  need(fresh==self.fresh_binding and all(actual[d+"/"+n]==raw for g,d,c in GROUPS
       for n,raw in self.current[g].items()),"entire113 actual origin and110 output lineage unchanged")
  need(self.strict(self.config_path)==self.raw and self.read(self.source["path"],self.source)==self.strict(self.source["path"],self.source),
       "entire actual entry and explicit binding unchanged")
  for r in(self.own,self.q["Parent"],self.q["Query"],self.q["CoreManifest"],*self.q["CoreModules"].values(),
            *self.q["QueryModules"].values(),*self.q["reference_io"].values()):
   self.read(r["path"],r)
  G.same_head(self.fresh.repo,self.fresh.head)
  gate=self.gate_result
  report=dict(schema="heptatorch.current4483.complete-source-final-input-relations.v1",
      status="PASS_ALL_REFERENCE587_AND_ALL_ADDITIONAL_CURRENT113_110_AND_MODEL_INPUTS",
      source=self.source,bindings=self.config_row,helper=self.own,
      current_endpoint=self.endpoint,reference_endpoint=self.reference["endpoint"],
      physical_runtime=PHYSICAL,reference_physical_runtime=REFERENCE,semantic_runtime=SEMANTIC,
      current_counts=COUNTS,original_total_resource=RESOURCE,original14_limits=dict(G.LIMITS),
      original_reference_final_readback=reference_readback,
      additional_fixed_input_rows=rows,all_current110_post_model_output_entities=current_rows,
      actual_fresh_origin=fresh,actual_parent_physical_gate=gate["actual_gate_report"],
      actual_physical_gate_grant=gate["grant"],complete_current_projection=projection,
      current_Query_relation=bridge,all_current_models_and_original_populations_compared=True,
      all_models_finished_before_final_reads=True,all_full113_input_entities_reobserved=True,
      original587_comparisons_retained_as_independent_reference=True,
      old_origin_index_inherited=False,newer_source_identity_inherited=False,
      cold_qualification=None,native_qualification=None,full_SOURCE_admission=None)
  report_pin=put(self.source_output/"CURRENT4483_COMPLETE_FINAL_BINDINGS.json",report)
  return dict(report=report_pin,complete_inputs=put(self.source_output/"CURRENT4483_COMPLETE_INPUTS.json",
      dict(schema="heptatorch.current4483.complete-source-inputs.v1",bindings=self.config_row,
           fixed_rows=rows,current110=current_rows,fresh113=fresh,
           all_reads_after_models_collection=True,full_SOURCE_admission=None)),
      physical_proof=gate["physical_proof"],endpoint=self.endpoint)

def open_bindings(strict,config_path,digest,source_path):
 return Runtime(strict,config_path,digest,source_path)
