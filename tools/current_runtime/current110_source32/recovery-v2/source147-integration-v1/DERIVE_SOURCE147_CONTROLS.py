#!/usr/bin/env python3
"""Derive current147 SOURCE control bytes and complete source inverses."""
import ast,copy,hashlib,json
from pathlib import Path
ROOT=Path(__file__).parent
OLD=ROOT/"original-v2/stage";OUT=ROOT/"prepared"
H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
STAGE=H+"/r56-current110-source147-controls-v1"
NAME="r56-current110-source147-ci-v1"
UNIT="heptatorch-r47-c188-"+NAME+"-followupv2.service"
SCOPE="PHYSICAL_CURRENT110_OWNER147_AND_COMPLETE_ORIGINAL_POPULATIONS"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):return(ROOT/p).read_bytes()
def definitions(b):return {n.name:ast.get_source_segment(b.decode(),n).encode()for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
class Edit:
 def __init__(self,name):
  self.name=name;self.before=(OLD/name).read_bytes();self.raw=self.before;self.rows=[]
 def one(self,a,b):
  if isinstance(a,str):a=a.encode()
  if isinstance(b,str):b=b.encode()
  assert a and a!=b and self.raw.count(a)==1,(self.name,a[:180],self.raw.count(a))
  before=self.raw;at=before.index(a);after=before[:at]+b+before[at+len(a):]
  assert after[:at]+a+after[at+len(b):]==before
  self.rows.append(dict(offset=at,before=a.decode(),after=b.decode(),whole_before=pin(before),whole_after=pin(after)));self.raw=after
 def assignment(self,name,value):
  nodes=[n for n in ast.parse(self.raw).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets)]
  assert len(nodes)==1,(self.name,name)
  text=ast.get_source_segment(self.raw.decode(),nodes[0]);self.one(text,name+"="+repr(value))
 def function(self,name,value):self.one(definitions(self.raw)[name],value.rstrip("\n"))
 def all_exact(self,a,b,expected):
  assert self.raw.count(a.encode())==expected,(self.name,a,self.raw.count(a.encode()),expected)
  for _ in range(expected):
   # Record a whole-source step at one explicitly selected occurrence.
   before=self.raw;old=a.encode();new=b.encode();at=before.index(old);after=before[:at]+new+before[at+len(old):]
   self.rows.append(dict(offset=at,before=a,after=b,whole_before=pin(before),whole_after=pin(after)));self.raw=after
 def finish(self,unchanged=()):
  ast.parse(self.raw);compile(self.raw,self.name,"exec")
  old=definitions(self.before);new=definitions(self.raw)
  for name in unchanged:assert new[name]==old[name],(self.name,"unchanged definition",name)
  replay=self.before
  for e in self.rows:
   assert pin(replay)==e["whole_before"]and replay[e["offset"]:e["offset"]+len(e["before"].encode())]==e["before"].encode()
   replay=replay[:e["offset"]]+e["after"].encode()+replay[e["offset"]+len(e["before"].encode()):]
   assert pin(replay)==e["whole_after"]
  assert replay==self.raw
  for e in reversed(self.rows):
   assert pin(replay)==e["whole_after"]and replay[e["offset"]:e["offset"]+len(e["after"].encode())]==e["after"].encode()
   replay=replay[:e["offset"]]+e["before"].encode()+replay[e["offset"]+len(e["after"].encode()):]
   assert pin(replay)==e["whole_before"]
  assert replay==self.before
  OUT.mkdir(exist_ok=True);(OUT/self.name).write_bytes(self.raw)
  proof=dict(schema="heptatorch.current110.source147.complete-source-edits.v1",file=self.name,before=dict(**pin(self.before),whole_utf8=self.before.decode()),after=dict(**pin(self.raw),whole_utf8=self.raw.decode()),edits=self.rows,unchanged_complete_definitions=list(unchanged),full_forward_reverse_verified=True,actual_SOURCE_executed=False)
  (OUT/(self.name+".whole_inverse.json")).write_bytes(enc(proof))
  return self.raw

def main():
 io_helper=(OUT/"AI_SOURCE_IO.py").read_bytes();io_settings=(OUT/"IO_BINDINGS.json").read_bytes()
 old_stage=json.loads(read("original-v2/stage/IO_BINDINGS.json"))["stage_root"]
 def bind_reader(edit):
  body=definitions(edit.raw)["bind_ai_io"].decode();tree=ast.parse(body)
  for name,raw in (("helper_row",io_helper),("settings_row",io_settings)):
   node=next(n for n in tree.body[0].body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets))
   fragment=ast.get_source_segment(body,node);filename="AI_SOURCE_IO.py"if name=="helper_row"else"IO_BINDINGS.json"
   assert body.count(fragment)==1;body=body.replace(fragment,name+"="+repr(dict(path=STAGE+"/"+filename,**pin(raw))))
   tree=ast.parse(body)
  assert body.count(old_stage)==1;body=body.replace(old_stage,STAGE)
  edit.function("bind_ai_io",body)
 core=read("components/core147/FULL_SEMANTIC_CORE_CURRENT.py");task=read("components/core147/CORE_GROUP_TASK_CURRENT.py");assets=read("components/core147/CURRENT_ASSETS.json")
 query=read("query147/prepared/query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py")
 qtask=read("query147/prepared/query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py")
 binding=read("query147/materializer/EXPECTED_QUERY_ASSET_UNIT_BINDING.json");qb=json.loads(binding)
 qcontract=json.loads(read("query147/materializer/PRODUCER_CONTRACT.json"))
 revision=json.loads((OUT/"CURRENT_STATIC_REVISION.json").read_bytes());helper=(OUT/"CURRENT_TARGET_INTEGRATION.py").read_bytes()
 counts=dict(functions=4470,blocks=44441,instructions=210404,external_calls=26562,unit_count=64)
 physical=dict(bytes=15697409,sha256="38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6")
 semantic=revision["current_semantic"];semantic={k:semantic[k]for k in("bytes","sha256")}
 assert len(qb["assets"])==22 and qb["complete_decoded_bytes"]==884724
 support=Edit("CURRENT_SOURCE_SUPPORT.py")
 support.assignment("UNIT",UNIT);support.assignment("CORE_MANIFEST",pin(assets));support.assignment("QUERY_ASSET_REPORT",pin(binding))
 support.one("{'bytes': 15711275, 'sha256': '1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755'}",repr(physical))
 support.one('len(core_rows)==46,"all46 complete current model relation input files"','len(core_rows)==53,"all53 complete current model relation input files"')
 support.one("'r54-unified-matching-copy-phase64-source-v1'",repr(NAME))
 support.all_exact("705375","884724",2);support.one("1487648","2184801")
 support_raw=support.finish([n for n in definitions(support.before)if n!="load_inputs"])
 source=Edit("SOURCE_CURRENT.py")
 source.one('scope="PHYSICAL_UNIFIED_MATCHING_COPY_PHASE64_AND_COMPLETE_ORIGINAL_POPULATIONS"','scope="'+SCOPE+'"')
 source.one('prepared["parsed"],current["query"]["page_inputs"])','prepared["parsed"],current["query"]["page_inputs"],physical_context)')
 source.all_exact("134plus14","147plus14",2)
 source.one('core_result["owner_function_rows"]==134','core_result["owner_function_rows"]==147')
 source.one("current_owner_function_rows=134","current_owner_function_rows=147")
 source.one("111614950","111588297")
 source.one('AIIO.query_scope(PC,current["raw_modules"]["query"],current_inputs["modules"]["query"])','AIIO.query_scope(PC,current["raw_modules"]["query"],current_inputs["modules"]["query"],physical_context)')
 bind_reader(source)
 source_raw=source.finish([n for n in definitions(source.before)if n not in("main","bind_ai_io")])
 outer=Edit("RUN_SOURCE_CURRENT.py")
 old_defs=definitions(outer.before)
 old_endpoint=old_defs["current_endpoint"].decode()
 start=old_endpoint.index(' need(source["limits"]')
 ancestry=old_endpoint[start:]
 prior_function='def ci147_verify_previous_source_endpoint(S,endpoint,q,H,EP,COUNTS):\n source=endpoint["index"];origin=endpoint["origin"];I=source\n need(endpoint["endpoint"]==q["current_endpoint"]==EP,"exact old unified source input domain, not an old execution report")\n'+ancestry
 prior_function=prior_function.replace('def current_endpoint(', 'def ci147_verify_previous_source_endpoint(')
 outer.one(old_defs["current_endpoint"],prior_function+"\n\n"+(ROOT/"OUTER_CURRENT_ENDPOINT147.py").read_text().rstrip("\n"))
 old_construction=old_defs["verify_current_construction"].decode()
 cut=old_construction.index(' binding=static_gate["physical"]["complete_current_input_binding"]')
 tail=old_construction[cut:]
 ret=tail.index("\n return dict(")
 original_physical_block=tail[:ret]
 previous_block='def ci147_verify_previous_unified_physical(S,q,endpoint,static_gate,M,H,actual,cp,pp,delta,e09_delta,previous_rows,old_current,prior,legacy_index,EP,COUNTS):\n'+original_physical_block+'\n return dict(complete_binding=binding,all_original_unified_matching_canonical_predicates_reexecuted=True)\n'
 current_construction=old_construction[:cut]
 replacements=[
  ('value["owner_function_rows"]==134','value["owner_function_rows"]==147'),
  ('construction and134plus14','construction and147plus14'),
  ('and len(delta["changed"])==69 and len(delta["added"])==9 and delta["removed"]==[]and delta["unchanged"]==4392','and len(delta["added"])==9 and delta["removed"]==[] and H.ci147_delta_counts(delta)==value["complete_current_source_relation"]["physical_delta_counts"]'),
  ('all4470 physical rows and current69 changed nine added and4392 unchanged bodies','all4470 full physical rows and independently derived complete current delta'),
  ('value["complete_current134_plus14_union"]','value["complete_current147_plus14_union"]'),
  ('len(product["union"]["functions"])==134','len(product["union"]["functions"])==147'),
  ('product["proof"]["physical_delta_counts"]==dict(changed=69,added=9,removed=0,unchanged=4392)','product["proof"]["physical_delta_counts"]==H.ci147_delta_counts(delta) and product["proof"]["previous134_relation"]["physical_delta_counts"]==dict(changed=69,added=9,removed=0,unchanged=4392)'),
  ('client_prepared=dict(prior47=dict(endpoint=prior),endpoint=endpoint,expected_client_relation_raw=client_decoded)','client_current,client_inverse=H.ci147_client_metadata_relation(client_decoded,endpoint["index_raw"],endpoint["ci_previous_unified_endpoint"]["index_raw"])\n need(client_inverse==endpoint["ci_client_relation_inverse"]==product["proof"]["complete_client28_selected_index_inverse"],"entire explicit client selected-index inverse")\n client_prepared=dict(prior47=dict(endpoint=prior),endpoint=endpoint,expected_client_relation_raw=client_current)'),
  ('static["owner_function_rows"]==134','static["owner_function_rows"]==147'),
 ]
 for a,b in replacements:
  assert current_construction.count(a)==1,(a,current_construction.count(a));current_construction=current_construction.replace(a,b)
 extra=' need(value["all_original134_relations_reexecuted"]is True and value["complete_current147_construction_negatives"]==product["current147_negative_controls"] and value["complete_current147_pin_cache_controls"]==product["current147_pin_cache_controls"],"all original134, current147 seventeen refusal controls and twelve pin-cache controls freshly rerun")\n'
 needle=' need(len(product["union"]["functions"])==147'
 assert current_construction.count(needle)==1;current_construction=current_construction.replace(needle,extra+needle)
 current_construction+=(ROOT/"OUTER_PHYSICAL147_TAIL.py").read_text().rstrip("\n")
 outer.one(old_defs["verify_current_construction"],previous_block+"\n"+current_construction)
 for name,value in (("COUNTS",counts),("UNIT",UNIT),("SCOPE",SCOPE),("EP",qcontract["current_endpoint"]),
  ("CONTROL_PINS",dict(core=pin(core),core_task=pin(task),helper=pin(helper),query=pin(query),query_task=pin(qtask))),
  ("SOURCE_CURRENT",pin(source_raw)),("SUPPORT",pin(support_raw)),("PHYSICAL",physical),("SEMANTIC",semantic)):
  outer.assignment(name,value)
 # Rebind current-only counters. The extracted old ancestry and physical predicates above retain their old constants.
 for name in("verify_read_roles","verify_extra_reads","verify_current_corners","main"):
  body=definitions(outer.raw)[name].decode();changed=body.replace("32994456","32967803").replace("111614950","111588297")
  if name=="verify_extra_reads":changed=changed.replace('len(current["core_rows"])==46','len(current["core_rows"])==53').replace("all46 current Core","all53 current Core").replace("all46_current_Core_inputs_included","all53_current_Core_inputs_included")
  if name in("verify_current_corners","main"):changed=changed.replace('r["current_owner_function_rows"]==134','r["current_owner_function_rows"]==147').replace("current_owner_function_rows=134","current_owner_function_rows=147")
  assert body!=changed;outer.function(name,changed)
 body=definitions(outer.raw)["verify_core_collection"].decode()
 for a,b in [("==131","==138"),("current131","current138"),("range(131)","range(138)"),("cursor<131","cursor<138"),("logical_reads=131","logical_reads=138"),("current33 and134plus14","current33 and147plus14"),
  ("Historical e09, prior47 and original130 complete relations retained; current134+14 reconstructs all4470 semantic definitions.","Historical e09, prior47 and original130/132/134 complete relations retained; current147+14 reconstructs all4470 semantic definitions.")]:
  assert a in body,a;body=body.replace(a,b)
 outer.function("verify_core_collection",body)
 bind_reader(outer)
 body=definitions(outer.raw)["verify_ai_io"].decode()
 for a,b in [('def verify_ai_io(S,r,I,current,AIIO):','def verify_ai_io(S,r,I,current,AIIO,endpoint):'),(' reviewed=AIIO.verify_query_record(query_record,model_request)',' AIIO.bind_current_query_context(endpoint["ci_outer_physical_context"])\n reviewed=AIIO.verify_query_record(query_record,model_request)')]:
  assert body.count(a)==1;body=body.replace(a,b)
 outer.function("verify_ai_io",body)
 outer.one('ai_io_review=verify_ai_io(S,r,I,current,AIIO)','ai_io_review=verify_ai_io(S,r,I,current,AIIO,endpoint)')
 outer_raw=outer.finish([n for n in old_defs if n not in("current_endpoint","verify_core_collection","verify_current_construction","verify_read_roles","verify_extra_reads","verify_current_corners","main","bind_ai_io","verify_ai_io")])
 for name,raw in {"FULL_SEMANTIC_CORE_CURRENT.py":core,"CORE_GROUP_TASK_CURRENT.py":task,"CURRENT_ASSETS.json":assets,
  "PAGE_CURSOR_QUERY_INTEGRATION.py":query,"PAGE_CURSOR_QUERY_GROUP_TASK.py":qtask,"QUERY_ASSET_UNIT_BINDING.json":binding}.items():(OUT/name).write_bytes(raw)
 result=dict(source=pin(source_raw),support=pin(support_raw),outer=pin(outer_raw),full_SOURCE_executed=False,original180CPU_420outer_2GiB_preserved=True)
 (OUT/"CONTROL_DERIVATION_RESULT.json").write_bytes(enc(result));print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
