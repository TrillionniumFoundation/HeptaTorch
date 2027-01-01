"""Complete current4470 SOURCE construction with fresh original e09 and prior47 relations.
All model populations remain obligations of the enclosing original180s/2GiB SOURCE.
"""
import ast,copy,hashlib,json,sys,types,zlib
from pathlib import Path
K=json.loads('{"source_index":{"bytes":42152,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/SOURCE_INDEX.prepared.json","sha256":"8a60cb3b905d62d7540d62e9cfbc815c3b170f40a741fc2236b8a7c1aa65d4dc"},"original_index":{"bytes":42147,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/ORIGIN_SOURCE_INDEX.prepared.json","sha256":"d64fe938807288533dd238c32d2e4e7b81a08f23bd942fa1f1b0a2c210766fc3"},"counts":{"functions":4470,"blocks":44361,"instructions":211340,"external_calls":26478,"unit_count":64},"runtime":"tools/current_runtime/source/runtime.hepta","builder":"tools/current_runtime/build.py","manifest":"tools/current_runtime/source/manifest.json","owner":"tools/current_runtime/source/units/scan3920v1_27.hepta","query":"native_f32_graph_external_owner_r46_v1","prior_helper":{"bytes":33812,"sha256":"65a6b640d5ef43fc5b4395031ea45a0bd133f85c702d37c6910cfc9962ff806d"},"prior_request":{"bytes":154443,"sha256":"e4b4a3ba75f7119c67f9202d3186925b61fb43ffe56278f2e413d1dc9d3ac6d4"},"factory":{"bytes":26755,"sha256":"8bbb3e0d7d30a474de9c5caa98d294fbaf0ee5f868c34f78e8e80ba85052f6ee"},"selected_index":{"bytes":22939,"sha256":"c8fd9ba14e923944698af07fe164892645bd7074c628b1cf19a483e5ead4e98a"},"semantic":{"bytes":15728856,"sha256":"901c73a26cd66327b16b2ca4f32d5ae9879d3f28e977ae5eb28c782777e75998"},"union":{"bytes":4818497,"sha256":"4e0d8a46df1a40740c6559a3cfd10afd36eaff06434f4aeec4589c3fafd8779a"},"client_relation":{"bytes":1211496,"sha256":"4353dea2f611cd4e5982fb15e7d51219913bc8945fd1b368167e4783d02fe2d9"},"compose":{"bytes":26089,"sha256":"89dc4b6e16c0e7d2357304203265211cddd6ef161782985009e0e7fe26235182"},"query_program":{"bytes":19167,"sha256":"d86b56eb40830407a451f31c85da2c6b6f936ea24907b29f0ec68efc718f5072"},"root_program":{"bytes":25905,"sha256":"7cdf94fdf019cb06039f8bec2f7dc089218bb9b6f9786cec85de4f8d66b09748"},"matching_revision":{"bytes":238388,"sha256":"f752b48f96fc8f0b2474c64c8268fa2a4ac10731358e9d117fb0b419fcd69706"}}')
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
RP,BP,MP,OP,TARGET=(K[n]for n in("runtime","builder","manifest","owner","query"))
def need(v,m):
 if not v:raise AssertionError(m)

def pin(b):
 need(type(b)is bytes,"complete bytes");return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())

def ident(r):return {k:r[k]for k in("bytes","sha256")}

def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"unique JSON key");d[k]=v
 return d

def parse(b):return json.loads(b,object_pairs_hook=unique)

def module(name,b,p):
 ast.parse(b);m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(b,str(p),"exec"),m.__dict__);return m

def once(raw,a,b,label):
 need(a and a!=b and raw.count(a)==1,"one entire substitution: "+label)
 changed=raw.replace(a,b,1)
 need(changed.count(b)==1 and changed.replace(b,a,1)==raw,"complete exact inverse: "+label);return changed

def pack(put,path,value):
 raw=enc(value);data=zlib.compress(raw,1);d=zlib.decompressobj();restored=d.decompress(data,len(raw)+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and restored==raw,"whole compression inverse")
 decoded=pin(raw);del restored,raw,d
 return dict(compressed=put(path,data),decoded=decoded)

def read_pin(read,row,expected=None):
 if expected is not None:need(ident(row)==expected,"fixed complete input identity")
 b=read(row["path"],row);need(pin(b)==ident(row),"whole input bytes");return b

def function_delta(old,current):
 names=sorted(set(old["definitions"])|set(current["definitions"]))
 changed=sorted(n for n in set(old["definitions"])&set(current["definitions"])if old["definitions"][n]!=current["definitions"][n])
 added=sorted(set(current["definitions"])-set(old["definitions"]));removed=sorted(set(old["definitions"])-set(current["definitions"]))
 return dict(legacy_functions=len(old["definitions"]),current_functions=len(current["definitions"]),added=added,removed=removed,changed=changed,
  unchanged=sum(n in old["definitions"]and n in current["definitions"]and old["definitions"][n]==current["definitions"][n]for n in names),
  rows=[dict(function=n,before=pin(old["definitions"][n])if n in old["definitions"]else None,after=pin(current["definitions"][n])if n in current["definitions"]else None)for n in names])

def index_envelope(row,local_copy,raw):
 need(pin(raw)==ident(row)==ident(local_copy),"entire canonical index and actual local copy byte identity")
 text=raw.decode();need(text.encode()==raw,"entire strict UTF8 original index")
 return dict(row=dict(row),local_copy=dict(local_copy),whole_utf8=text,parsed=parse(raw))


def prior_environment(q,read):
 need(set(q)=={"schema","helper","physical_gate","physical_base","current_endpoint","files","construction","parser_memo","current_relation","matching_revision"}and q["schema"]=="r54.c8fd.current-static-request.v1","complete current static input contract")
 need(pin(enc(q["matching_revision"]))==K["matching_revision"],"whole frozen matching revision contract")
 r=q["current_relation"]
 need(set(r)=={"original_request","original_helper","selected_index","factory","semantic","union","client_relation"},"all complete current source relation roles")
 prior_raw=read_pin(read,r["original_request"],K["prior_request"]);prior_q=parse(prior_raw)
 prior_helper=read_pin(read,r["original_helper"],K["prior_helper"])
 need(ident(prior_q["helper"])==pin(prior_helper)and read_pin(read,prior_q["helper"])==prior_helper,"whole original shared helper at both explicit locators")
 for key in("files","construction","parser_memo"):need(q[key]==prior_q[key],"entire original static input role unchanged "+key)
 Prior=module("_r54_fresh_original_shared_static",prior_helper,r["original_helper"]["path"])
 need(prior_q["schema"]=="r47.page-cursor.current-static-request.v2","original explicit static schema")
 read_pin(read,prior_q["physical_gate"],dict(bytes=15880,sha256="a725f2adf49b9b41411e73e417838132996f0fab64219985bd06269bb9bc8a13"))
 return Prior,prior_q
def construct_legacy(q,read):
 Prior,prior_q=prior_environment(q,read)
 return Prior.construct_legacy(prior_q,read)
def verify_matching_physical_control(q,original_q,read):
 v=q['matching_revision']['physical_gate_rebind']
 need(v['schema']=='r54.matching-inspection.physical-gate-whole-additive-inverse.v2','complete physical-gate source inverse schema')
 before=dict(path=v['before']['path'],**ident(v['before']));after=dict(path=v['after']['path'],**ident(v['after']))
 need(before==original_q['physical_gate']and after==q['physical_gate'],'exact original and new physical-gate authorities')
 need(ident(before)==dict(bytes=31568,sha256='abdde281c4779e30531efc486724fc40c9b1d5c84569ab929050fac58959cf67'),'entire original physical gate identity')
 old=read_pin(read,before);new=read_pin(read,after)
 need(old==v['before']['whole_utf8'].encode()and new==v['after']['whole_utf8'].encode()and old+v['append_utf8'].encode()==new,'entire original gate prefix and exact additive new binding')
 need(len(v['edits'])==1,'one whole additive gate inverse')
 e=v['edits'][0];a=e['before_utf8'].encode();b=e['after_utf8'].encode()
 need(a==old and b==new and e['input']==pin(old)and e['output']==pin(new)and old.count(a)==new.count(b)==1,'complete forward and inverse gate endpoints')
 need(old.replace(a,b,1)==new and new.replace(b,a,1)==old,'whole original gate reconstructed')
 for key in('all_original_physical_definitions_byte_equal','original_bind_reexecuted_only_on_original_canonical_bytes','all_original64_14_4470_SSA_CFG_ABI_DAG_algorithms_unchanged','original_budget_unchanged'):
  need(v[key]is True,'complete physical-gate derivation predicate '+key)
 need(all(v[key]is False for key in('SOURCE_executed','model_executed','native_executed'))and v['full_SOURCE_admission']is None,'gate derivation remains unqualified')
 return before,after,dict(original=before,current=after,whole_inverse=pin(enc(v)),entire_original_gate_prefix_retained=True,matching_endpoint_requires_independent_binding=True,full_SOURCE_admission=None)

def load_endpoint(q,read):
 revision=q["matching_revision"]
 need(pin(enc(revision))==K["matching_revision"]and set(revision)=={"original_request","original_helper","query_integration","endpoint_input_rows","physical_gate_rebind"},
  "whole fixed matching revision contract and finite input roles")
 original_raw=read_pin(read,revision["original_request"]);original_q=parse(original_raw)
 original_helper=read_pin(read,revision["original_helper"])
 need(original_q["helper"]==revision["original_helper"]and all(q[key]==original_q[key]for key in("schema","files","construction","parser_memo")),
  "whole original static constructor, parser and input roles retained")
 physical_before,physical_after,physical_control=verify_matching_physical_control(q,original_q,read)
 need(set(q["current_relation"])==set(original_q["current_relation"])
  and all(q["current_relation"][key]==original_q["current_relation"][key]for key in q["current_relation"]if key!="client_relation"),
  "every original current HIA relation input unchanged")
 Original=module("_matching_original_current_source_endpoint",original_helper,revision["original_helper"]["path"])
 old=Original.load_endpoint(original_q,read)
 e=q["current_endpoint"]
 need(set(e)=={"source_index","original_index","member_path_map"}and e["source_index"]==K["source_index"]and e["original_index"]==K["original_index"],
  "exact new canonical, origin and complete110 member-map endpoints")
 iraw=read_pin(read,e["source_index"]);oraw=read_pin(read,e["original_index"]);mapraw=read_pin(read,e["member_path_map"])
 I,O,mapping=(parse(raw)for raw in(iraw,oraw,mapraw))
 current={g:{}for g,d,c in GROUPS}
 for g,d,count in GROUPS:
  need(len(I[g])==count and set(I[g])==set(old["index"][g]),"all110 current and original role names")
  for name,row in I[g].items():current[g][name]=read_pin(read,row)
 query_raw=read_pin(read,revision["query_integration"])
 Query=module("_matching_full_query_source_endpoint",query_raw,revision["query_integration"]["path"])
 seen={}
 def checked(path,row):
  need(str(path)==row["path"],"explicit whole endpoint input row")
  raw=read_pin(read,row);value=dict(path=row["path"],**pin(raw))
  need(row["path"]not in seen or seen[row["path"]]==value,"one whole identity per endpoint input")
  seen[row["path"]]=value;return raw
 index,origin,member_map,members=Query.endpoint(e,current,checked)
 expected={row["path"]:row for row in revision["endpoint_input_rows"]}
 need(len(expected)==len(revision["endpoint_input_rows"])==231 and seen==expected,
  "all231 independently frozen original and current endpoint inputs actually read")
 need((index,origin,member_map)==(I,O,mapping)and len(members)==110,"same complete new indexes and all110 mapping rows")
 need(I["original_index"]==e["original_index"]and O["original_index"]==I["parent_index"]==O["parent_index"]==original_q["current_endpoint"]["source_index"],
  "explicit new canonical to new origin to old canonical ancestry")
 need(old["index"]["parent_index"]==old["origin"]["original_index"]==old["origin"]["parent_index"]==q["current_relation"]["selected_index"],
  "entire original canonical/origin to selected18 ancestry retained")
 need(I["limits"]==O["limits"]==old["index"]["limits"]and all(I[key]==O[key]==old["index"][key]==value for key,value in K["counts"].items()),
  "all4470 complete counts and original14 limits unchanged")
 changed=[]
 for g,d,count in GROUPS:
  for name,raw in current[g].items():
   if raw!=old["after"][g][name]:changed.append(dict(group=g,name=name,before=pin(old["after"][g][name]),after=pin(raw)))
 need(changed==[dict(group="client14",name="heptatorch/_tensor.py",before=Query.K["matching_client_before"],after=Query.K["matching_client_after"])],
  "all109 entire old files identical and only the fixed complete matching Tensor edit")
 rows=dict(expected)
 for row in(physical_before,physical_after):
  need(row["path"]not in rows or rows[row["path"]]==row,"single complete physical-gate input authority");rows[row["path"]]=row
 for key in("original_request","original_helper","query_integration"):
  row=revision[key];need(row["path"]not in rows or rows[row["path"]]==row,"fixed additional revision controller")
  rows[row["path"]]=dict(row)
 lineage=dict(schema="r54.matching-inspection.complete-source-lineage.v1",
  original_endpoint=original_q["current_endpoint"],current_endpoint=e,
  original_source_helper=revision["original_helper"],original_static_request=revision["original_request"],
  query_endpoint_controller=revision["query_integration"],whole_endpoint_input_count=231,
  unchanged_members=109,changed_members=changed,all110_original_members_read=True,all110_current_members_read=True,
  complete_query_endpoint_reexecuted=True,complete_original_source_endpoint_reexecuted=True,
  whole_four_step_client_inverse=Query.K["matching_patch_inverse"],client_candidate=Query.K["matching_patch_manifest"],
  physical_gate_rebind=physical_control,
  source110_derivation=Query.K["current_composition"],all_original14_limits_unchanged=True,
  original_HIA82_and_canonical14_bytes_unchanged=True,matching_other13_bytes_unchanged=True,
  inherited_SOURCE_qualification=False,model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None)
 return dict(endpoint=e,index=I,origin=O,index_raw=iraw,origin_raw=oraw,map=mapping,map_raw=mapraw,
  after=current,actual_local_members={g:dict(I[g])for g,d,c in GROUPS},
  selected_index=old["selected_index"],selected_index_raw=old["selected_index_raw"],selected_index_row=old["selected_index_row"],
  matching_inspection_lineage=lineage,matching_inspection_input_rows=[rows[p]for p in sorted(rows)],
  original_current_endpoint={key:old[key]for key in("endpoint","index","origin","index_raw","origin_raw","map","map_raw","actual_local_members","after")})

def prepare_physical_binding(q,read,legacy=None):
 Prior,prior_q=prior_environment(q,read)
 previous=Prior.prepare_physical_binding(prior_q,read,legacy)
 endpoint=load_endpoint(q,read);current=endpoint["after"];L=previous["legacy"];M=L["context"]["M"]
 need(current["source82"][BP]==previous["endpoint"]["after"]["source82"][BP]and M.LIMITS==endpoint["index"]["limits"],"whole original parser and fourteen limits unchanged")
 cp=M.parse_source(current["source82"][RP]);pp=previous["parsed"];ap=previous["legacy_parsed"]
 need({k:cp[k]for k in("functions","blocks","instructions")}=={k:K["counts"][k]for k in("functions","blocks","instructions")},"complete actual current4470 counts")
 old_names=set(pp["definitions"]);need(old_names<=set(cp["definitions"])and all(pp["signatures"][n]==cp["signatures"][n]for n in old_names),"all prior4461 function ABIs retained")
 prior_delta=function_delta(pp,cp)
 need(len(prior_delta["changed"])==65 and len(prior_delta["added"])==9 and not prior_delta["removed"]and prior_delta["unchanged"]==4396,"complete prior47 to current4470 whole-function relation")
 e09_delta=function_delta(ap,cp)
 need(set(ap["definitions"])<=set(cp["definitions"])and all(ap["signatures"][n]==cp["signatures"][n]for n in ap["definitions"]),"all fresh original e09 names and complete ABI retained")
 need(cp["definitions"][TARGET]==pp["definitions"][TARGET]==previous["fixed"]["query_after"],"original current page-cursor endpoint remains byte identical")
 r=q["current_relation"];factory_raw=read_pin(read,r["factory"],K["factory"]);Factory=module("_r54_complete_semantic_union_factory",factory_raw,r["factory"]["path"])
 semantic=read_pin(read,r["semantic"],K["semantic"]);union_raw=read_pin(read,r["union"],K["union"])
 client_z=read_pin(read,r["client_relation"]["compressed"]);z=zlib.decompressobj();client_raw=z.decompress(client_z,K["client_relation"]["bytes"]+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(client_raw)==K["client_relation"]==ident(r["client_relation"]["decoded"]),"complete bounded current client relation input")
 old=L["root_joint"]["after"]
 binding=dict(schema="r54.c8fd.current-physical-binding.v1",current_endpoint=endpoint["endpoint"],source_index_raw=endpoint["index_raw"],origin_index_raw=endpoint["origin_raw"],member_path_map_raw=endpoint["map_raw"],
  actual_local_members=endpoint["actual_local_members"],legacy_member_pins={g:{n:pin(b)for n,b in old[g].items()}for g,d,c in GROUPS},
  counts=dict(K["counts"]),complete_e09_to_current_function_delta=e09_delta,complete_prior47_to_current_function_delta=prior_delta)
 C=dict(L["root_joint"]["feature"]);C.update(after=current,physical_parsed=cp,legacy_after=old,legacy_physical_parsed=ap,
  prior47_after=previous["endpoint"]["after"],prior47_physical_parsed=pp,prior47_physical_binding=previous["physical_binding"],current_physical_binding=binding)
 C["matching_original_current_endpoint"]=endpoint["original_current_endpoint"]
 C["matching_inspection_lineage"]=endpoint["matching_inspection_lineage"]
 endpoint["original_static_plan"]=Prior.static_input_plan(prior_q,previous["endpoint"])
 endpoint["prior_endpoint"]={k:previous["endpoint"][k]for k in("endpoint","index","origin","index_raw","origin_raw","map","map_raw","actual_local_members")}
 fixed=dict(previous["fixed"]);fixed["semantic_reference"]=semantic;fixed["union_spec"]=union_raw
 return dict(q=q,legacy=L,endpoint=endpoint,fixed=fixed,parsed=cp,legacy_parsed=ap,physical_context=C,physical_binding=binding,
  prior47=previous,Prior=Prior,Factory=Factory,factory_raw=factory_raw,current_function_delta=e09_delta,prior47_function_delta=prior_delta,
  expected_semantic=semantic,expected_union_raw=union_raw,expected_client_relation_raw=client_raw)
def complete_client_relation(prepared):
 old=prepared["prior47"]["endpoint"]["after"];current=prepared["endpoint"]["after"];changed=[];unchanged=[];syntax=[]
 for g in("client14","canonical_client14"):
  for n,b in current[g].items():
   a=old[g][n]
   if n.endswith(".py"):
    ast.parse(a,filename="prior/"+g+"/"+n);ast.parse(b,filename="current/"+g+"/"+n)
    syntax.append(dict(group=g,name=n,before=pin(a),after=pin(b),both_complete_AST_parsed=True))
   if a==b:unchanged.append(dict(group=g,name=n,identity=pin(b)))
   else:changed.append(dict(group=g,name=n,before=dict(pin(a),text=a.decode()),after=dict(pin(b),text=b.decode()),whole_forward_inverse=True))
 need(len(changed)==8 and len(unchanged)==20 and len(syntax)==28 and {(r["group"],r["name"])for r in changed}=={(g,n)for g in("client14","canonical_client14")for n in("heptatorch/_rankn.py","heptatorch/_tensor.py","heptatorch/nn.py","heptatorch/optim.py")},"all current8 changed and20 identical support members")
 result=dict(schema="r54.c8fd.complete-current28-client-source-byte-relation.v1",changed=changed,unchanged=unchanged,syntax=syntax,
  original_current_index=pin(prepared["prior47"]["endpoint"]["index_raw"]),selected_current_index=pin(prepared["endpoint"]["index_raw"]),
  all28_complete_forward_inverse=True,semantic_equivalence=None,semantic_model_executed=False)
 need(enc(result)==prepared["expected_client_relation_raw"],"entire current28 source relation independently reconstructed")
 return result

def verify_semantic_construction(prepared,put,out):
 Prior=prepared["Prior"];previous=prepared["prior47"];L=prepared["legacy"];M=L["context"]["M"];F=previous["fixed"];Factory=prepared["Factory"]
 prior_result=Prior.verify_semantic_construction(previous,put,Path(out)/"prior47-reference")
 prior_proof=prior_result["proof"]
 need(prior_result["semantic"]==F["semantic_reference"],"fresh complete original prior47 construction")
 del prior_result
 product=Factory.derive(M,F["owner_baseline"],previous["endpoint"]["after"]["source82"][RP],F["semantic_reference"],
  prepared["endpoint"]["after"]["source82"][RP],F["union_spec"],F["old_owner_spec"],F["projection"],F["query_after"])
 need(product["semantic"]==prepared["expected_semantic"]and enc(product["union"])==prepared["expected_union_raw"],"whole actual current semantic and130plus14 union independently regenerated")
 need(len(product["union"]["functions"])==130 and len(product["union"]["new_helpers"])==14 and product["parsed"]["functions"]==4470,"complete current4470 semantic population")
 clients=complete_client_relation(prepared);endpoint=prepared["endpoint"]
 proof_value=product["proof"]
 need(proof_value["physical_delta_counts"]==dict(changed=65,added=9,removed=0,unchanged=4396),"all current whole-body relation counts")
 expected_delta={r["function"]:r for r in prepared["prior47_function_delta"]["rows"]}
 need(set(expected_delta)=={r["function"]for r in proof_value["complete_prior_to_current_physical_rows"]},"all4470 physical delta rows")
 for row in proof_value["complete_prior_to_current_physical_rows"]:
  need(row["before"]==expected_delta[row["function"]]["before"]and row["after"]==expected_delta[row["function"]]["after"],"complete body relation agrees across independent construction phases")
 value=dict(schema="r54.c8fd.complete-current-static-semantic-construction.v1",status="PASS_COMPLETE_CURRENT_SOURCE_CONSTRUCTION_ONLY",
  current_endpoint=endpoint["endpoint"],physical_runtime=pin(endpoint["after"]["source82"][RP]),semantic_runtime=pin(product["semantic"]),owner_baseline=pin(F["owner_baseline"]),
  full_raw_indexes=dict(
   legacy_e09_index=index_envelope(prepared["q"]["files"]["e09_index"],prepared["q"]["files"]["e09_index"],F["e09_index"]),
   canonical_source_index=index_envelope(endpoint["endpoint"]["source_index"],endpoint["endpoint"]["source_index"],endpoint["index_raw"]),
   original_source_index=index_envelope(endpoint["endpoint"]["original_index"],endpoint["endpoint"]["original_index"],endpoint["origin_raw"])),
  complete_ancestry_raw_indexes=dict(
   selected_original18=index_envelope(endpoint["selected_index_row"],endpoint["selected_index_row"],endpoint["selected_index_raw"]),
   prior47_canonical=index_envelope(previous["endpoint"]["endpoint"]["source_index"],previous["endpoint"]["map"]["original_index_bytes"],previous["endpoint"]["index_raw"]),
   prior47_origin=index_envelope(previous["endpoint"]["endpoint"]["original_index"],previous["endpoint"]["map"]["original_origin_index_bytes"],previous["endpoint"]["origin_raw"])),
  matching_inspection_lineage=endpoint["matching_inspection_lineage"],
  matching_original_current_raw_indexes=dict(
   source=index_envelope(endpoint["original_current_endpoint"]["endpoint"]["source_index"],endpoint["original_current_endpoint"]["endpoint"]["source_index"],endpoint["original_current_endpoint"]["index_raw"]),
   origin=index_envelope(endpoint["original_current_endpoint"]["endpoint"]["original_index"],endpoint["original_current_endpoint"]["endpoint"]["original_index"],endpoint["original_current_endpoint"]["origin_raw"])),
  current_function_count=4470,original_baseline_count=4456,owner_function_rows=130,owner_helper_rows=14,
  complete_e09_to_current_function_delta=prepared["current_function_delta"],complete_prior47_to_current_function_delta=prepared["prior47_function_delta"],
  complete_prior47_static_construction=prior_proof,complete_current_source_relation=proof_value,complete_current130_plus14_union=product["union"],
  complete_current28_client_source_relation=clients,all_original70_and19_edit_prefixes_retained=True,
  all4437_ordinary_current_bodies_and_calls_equal_physical=True,all_current_ABI_preserved=True,whole_physical_semantic_inverse=True,
  whole_owner_baseline_semantic_inverse=True,original_source_indices_unmodified=True,
  model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None)
 proof=pack(put,Path(out)/"COMPLETE_CURRENT_STATIC_CONSTRUCTION.json.zlib",value)
 return dict(semantic=product["semantic"],parsed=product["parsed"],baseline=F["owner_baseline"],baseline_parsed=product["baseline_parsed"],
  union=product["union"],proof=proof,record=value)
def run_physical_gate(prepared,read,base):
 q=prepared["q"];row=q["physical_gate"];raw=read_pin(read,row)
 PG=module("_r54_complete_current4470_physical_gate",raw,row["path"]);C=prepared["physical_context"]
 memo_row=q["parser_memo"];memo_raw=read_pin(read,memo_row);Memo=module("_r54_current_physical_pure_parser_reuse",memo_raw,memo_row["path"])
 M=prepared["legacy"]["context"]["M"]
 with Memo.scope(M,prepared["endpoint"]["after"]["source82"][BP])as memo:shape=PG.physical_gate(C,prepared["legacy"]["fixed"],Path(base))
 C["pure_parser_reuse"]=memo.report()
 need(shape["counts"]==K["counts"]and shape["all64_original14"]is True and shape["original_limits"]==prepared["endpoint"]["index"]["limits"],"all current original64/14 gates")
 need(C["ssa"]["aggregate_functions"]==4470 and C["ssa"]["unit_function_instances"]==4498 and C["declarations"]["unit_function_instances"]==4498 and C["cfg"]["unit_function_instances"]==4498,"complete actual current4470 aggregate and4498 unit instances")
 return shape

def static_input_plan(q,endpoint):
 need(q["schema"]=="r54.c8fd.current-static-request.v1"and endpoint["endpoint"]==q["current_endpoint"],"same explicit complete current static endpoint")
 rows={}
 def add(row):
  need(type(row)is dict and type(row.get("path"))is str and Path(row["path"]).is_absolute()and type(row.get("bytes"))is int and row["bytes"]>=0 and type(row.get("sha256"))is str and len(row["sha256"])==64,"full explicit immutable static input")
  r=dict(path=row["path"],**ident(row));need(r["path"]not in rows or rows[r["path"]]==r,"one complete identity per physical input path");rows[r["path"]]=r
 for row in endpoint["original_static_plan"]:add(row)
 need(pin(enc(q["matching_revision"]))==K["matching_revision"],"whole revision identity in final static plan")
 for row in endpoint["matching_inspection_input_rows"]:add(row)
 for key in("helper","physical_gate","parser_memo"):add(q[key])
 for key in("source_index","original_index","member_path_map"):add(q["current_endpoint"][key])
 r=q["current_relation"]
 for key in("original_request","original_helper","selected_index","factory","semantic","union"):add(r[key])
 add(r["client_relation"]["compressed"])
 need(set(endpoint["actual_local_members"])=={g for g,d,n in GROUPS},"all current110 source input groups")
 for g,d,count in GROUPS:
  need(len(endpoint["actual_local_members"][g])==count,"all current exact role members")
  for row in endpoint["actual_local_members"][g].values():add(row)
 return [rows[path]for path in sorted(rows)]
def physical_proof_value(shape,context):
 need(shape["counts"]==context["counts"]==K["counts"]and shape["all64_original14"]is True,"same actual complete physical gate")
 return dict(schema="r54.c8fd.complete-current-physical-gate-proof.v1",
  physical=shape,ssa=context["ssa"],declarations=context["declarations"],cfg=context["cfg"],
  pure_parser_reuse=context["pure_parser_reuse"])

def finalize_static_endpoint(q,endpoint,physical_value,construction_proof,final_input_rows,put,out):
 expected=static_input_plan(q,endpoint)
 need(type(final_input_rows)is list and final_input_rows==expected,"every complete static input has a fresh successful final read")
 need(physical_value["physical"]["counts"]==K["counts"]and physical_value["physical"]["all64_original14"]is True
      and physical_value["physical"]["original_limits"]==endpoint["index"]["limits"],"actual current physical result and original limits")
 need(physical_value["ssa"]["aggregate_functions"]==4470 and physical_value["ssa"]["unit_function_instances"]==4498
      and physical_value["declarations"]["unit_function_instances"]==4498 and physical_value["cfg"]["unit_function_instances"]==4498,"entire original physical populations")
 need(set(construction_proof)=={"compressed","decoded"}and set(construction_proof["decoded"])=={"bytes","sha256"},"complete actual construction proof envelope")
 physical_proof=pack(put,Path(out)/"COMPLETE_CURRENT_PHYSICAL_GATE.json.zlib",physical_value)
 inventory=put(Path(out)/"COMPLETE_STATIC_INPUTS.json",enc(dict(schema="r54.c8fd.complete-static-input-inventory.v1",
  inputs=expected,count=len(expected),complete_bytes=sum(r["bytes"]for r in expected),all_final_inputs_reread=True)))
 fact=dict(schema="r54.c8fd.shared-complete-static-verification.v1",
  status="PASS_COMPLETE_CURRENT_CONSTRUCTION_AND_PHYSICAL64_ONLY",
  source_index=endpoint["endpoint"]["source_index"],original_index=endpoint["endpoint"]["original_index"],
  member_path_map=endpoint["endpoint"]["member_path_map"],actual_local_members=endpoint["actual_local_members"],
  canonical_source_index_bytes=pin(endpoint["index_raw"]),original_index_bytes=pin(endpoint["origin_raw"]),
  helper=dict(q["helper"]),physical_gate_controller=dict(q["physical_gate"]),pure_parser_reuse_controller=dict(q["parser_memo"]),complete_static_inputs=inventory,
  complete_current_physical_gate=physical_proof,complete_current_construction=construction_proof,
  counts=dict(K["counts"]),all14_limits=dict(endpoint["index"]["limits"]),unit_function_instances=4498,
  original_e09_construction_reexecuted=True,all110_current_members_complete=True,
  whole_current_semantic_inverse=True,owner_baseline_functions=4456,owner_function_rows=130,owner_helper_rows=14,
  ordinary_current_functions=4437,all_content_reads_injected=True,all_content_writes_injected=True,
  model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None,
  canonical_index_unmodified=True,matching_inspection_lineage=endpoint["matching_inspection_lineage"])
 report=put(Path(out)/"CURRENT_STATIC_VERIFICATION.json",enc(fact))
 return dict(canonical_index=endpoint["index"],original_index=endpoint["origin"],source_index=endpoint["endpoint"]["source_index"],
  origin_index=endpoint["endpoint"]["original_index"],fact=fact,report=report)

def verify_static_endpoint(q,read,put,out):
 need(q["schema"]=="r54.c8fd.current-static-request.v1","explicit complete static request")
 observed={}
 def checked(path,row=None):
  need(row is not None and str(path)==row["path"],"every injected read has a full explicit row")
  b=read(path,row);need(pin(b)==ident(row),"complete injected input identity")
  if row["path"]in observed:need(observed[row["path"]]==dict(path=row["path"],**pin(b)),"one complete input identity per path")
  observed[row["path"]]=dict(path=row["path"],**pin(b))
  return b
 helper_raw=read_pin(checked,q["helper"]);ast.parse(helper_raw)
 prepared=prepare_physical_binding(q,checked)
 shape=run_physical_gate(prepared,checked,q["physical_base"])
 semantic=verify_semantic_construction(prepared,put,Path(out)/"construction")
 physical_value=physical_proof_value(shape,prepared["physical_context"]);construction_proof=semantic["proof"]
 endpoint={k:prepared["endpoint"][k]for k in("endpoint","index","origin","index_raw","origin_raw","map","map_raw","actual_local_members","original_static_plan","matching_inspection_lineage","matching_inspection_input_rows")}
 expected=static_input_plan(q,endpoint)
 need([observed[p]for p in sorted(observed)]==expected,"all static logical inputs actually read by their original phase")
 del semantic,prepared,shape
 final_rows=[]
 for row in expected:
  b=checked(row["path"],row);need(pin(b)==ident(row),"complete final independent static input reread")
  final_rows.append(dict(path=row["path"],**pin(b)))
 return finalize_static_endpoint(q,endpoint,physical_value,construction_proof,final_rows,put,out)



UNIFIED_PREVIOUS_HELPER={'bytes': 31605, 'sha256': '32722aff000f10ad1f15e9b6b6b9345eac39a012ff53f77194884f21b65f763c'}
K=json.loads('{"builder":"tools/current_runtime/build.py","client_relation":{"bytes":1211562,"sha256":"22d3ace30afe715a2b83dee44f8ff14f966a06dc736bb18a4593ef2f49e7a62f"},"compose":{"bytes":26089,"sha256":"89dc4b6e16c0e7d2357304203265211cddd6ef161782985009e0e7fe26235182"},"counts":{"blocks":44359,"external_calls":26477,"functions":4470,"instructions":211317,"unit_count":64},"factory":{"bytes":54235,"sha256":"7ee05dc5700c721f991f488abe0475c8f2f6db215016e09ad1167691cc6cc8ed"},"manifest":"tools/current_runtime/source/manifest.json","matching_revision":{"bytes":568093,"sha256":"71366034c6ba4d8f2ab69c90431ed82bd5b01a3424d20b802f11d258fdb73401"},"original_index":{"bytes":43257,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-source110-v1/ORIGIN_SOURCE_INDEX.prepared.json","sha256":"32a26a8d0dc993dc3d795349daaf4dd5cfe1c4cdefb0c212cbb388d37ceacd0f"},"owner":"tools/current_runtime/source/units/scan3920v1_27.hepta","prior_helper":{"bytes":33812,"sha256":"65a6b640d5ef43fc5b4395031ea45a0bd133f85c702d37c6910cfc9962ff806d"},"prior_request":{"bytes":154443,"sha256":"e4b4a3ba75f7119c67f9202d3186925b61fb43ffe56278f2e413d1dc9d3ac6d4"},"query":"native_f32_graph_external_owner_r46_v1","query_program":{"bytes":19167,"sha256":"d86b56eb40830407a451f31c85da2c6b6f936ea24907b29f0ec68efc718f5072"},"root_program":{"bytes":25905,"sha256":"7cdf94fdf019cb06039f8bec2f7dc089218bb9b6f9786cec85de4f8d66b09748"},"runtime":"tools/current_runtime/source/runtime.hepta","selected_index":{"bytes":22939,"sha256":"c8fd9ba14e923944698af07fe164892645bd7074c628b1cf19a483e5ead4e98a"},"semantic":{"bytes":15727498,"sha256":"d69640eab3b96bce0aa8ccb3cf5982c297485d90b451de8384590b298fcf4f12"},"source_index":{"bytes":43277,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-source110-v1/SOURCE_INDEX.prepared.json","sha256":"378a4edbf142be415dad55f242911b434b07e23f1909cffab1797f8a9e910761"},"union":{"bytes":4894889,"sha256":"d88a7f347054cc752fa92323960d557cc57266cb5adcc9c4fe6e45797006201d"}}')


# Unified endpoint adaptation. The complete previous 31,605-byte helper is retained above.
def unified_previous_environment(q,read):
 revision=q["matching_revision"]
 need(pin(enc(revision))==K["matching_revision"]and revision["schema"]=="r54.unified-matching-copy-phase64.static-lineage.v1","entire fixed unified lineage")
 old_raw=read_pin(read,revision["original_request"]);old_q=parse(old_raw)
 old_helper=read_pin(read,revision["original_helper"])
 need(old_q["helper"]==revision["original_helper"]and pin(old_helper)==UNIFIED_PREVIOUS_HELPER,"whole previously executed matching helper and request")
 need(all(q[k]==old_q[k]for k in("schema","files","construction","parser_memo")),"all original construction and parser input roles retained")
 for key in("original_request","original_helper","selected_index"):
  need(q["current_relation"][key]==old_q["current_relation"][key],"unchanged prior47 relation authority "+key)
 Old=module("_unified_previous_matching_complete_source",old_helper,revision["original_helper"]["path"])
 return Old,old_q

def verify_unified_physical_control(q,old_q,read):
 v=q["matching_revision"]["physical_gate_rebind"]
 old=read_pin(read,old_q["physical_gate"]);new=read_pin(read,q["physical_gate"])
 need(v["schema"]=="r54.unified.complete-physical-gate-derivation.v1"and old==v["before"]["text"].encode()and new==v["after"]["text"].encode(),"both whole original and current physical controllers")
 need(pin(old)==ident(v["before"])and pin(new)==ident(v["after"])and new.startswith(old),"complete old41736 controller prefix retained")
 a=v["whole_prefix_append"]
 need(a["offset"]==len(old)and a["before"]==""and old+a["after"].encode()==new,"whole additive controller inverse")
 before=v["current_gate_function_before"]["text"].encode();value=before
 need(pin(before)==ident(v["current_gate_function_before"])and before in old and len(v["current_gate_function_edits"])==8,"entire original physical computation")
 for e in v["current_gate_function_edits"]:
  at=e["offset"];x=e["before"].encode();y=e["after"].encode()
  need(pin(value)==e["input"]and value[at:at+len(x)]==x,"complete physical function forward stage")
  value=value[:at]+y+value[at+len(x):];need(pin(value)==e["output"],"whole physical function output")
 after=v["current_gate_function_after"]["text"].encode()
 need(value==after and pin(after)==ident(v["current_gate_function_after"])and new.count(after)==1,"whole unified physical function")
 for e in reversed(v["current_gate_function_edits"]):
  at=e["offset"];x=e["before"].encode();y=e["after"].encode()
  need(pin(value)==e["output"]and value[at:at+len(y)]==y,"complete physical inverse stage")
  value=value[:at]+x+value[at+len(y):];need(pin(value)==e["input"],"whole original physical function restored")
 need(value==before and v["whole_forward_inverse"]is True and v["complete_original41736_prefix_unchanged"]is True,"complete old and current physical algorithms")
 return dict(original=old_q["physical_gate"],current=q["physical_gate"],whole_inverse=pin(enc(v)),whole_original_controller_prefix_retained=True,original_gate_reexecution_required=True,full_SOURCE_admission=None)

def unified_metadata_endpoint(rows,ep,read):
 names={"SOURCE_INDEX.json","ORIGIN_SOURCE_INDEX.json","MEMBER_PATH_MAP.json","COMPOSITION_INDEX.json","COMPLETE110_SOURCE_RELATION.json","PATCH_WITH_WHOLE_INVERSES.json","REPORT.json"}
 need(type(rows)is dict and set(rows)==names,"all seven complete source materialization metadata")
 raw={name:read_pin(read,row)for name,row in rows.items()}
 need(rows["SOURCE_INDEX.json"]==ep["source_index"]and rows["ORIGIN_SOURCE_INDEX.json"]==ep["original_index"]and rows["MEMBER_PATH_MAP.json"]==ep["member_path_map"],"all three exact metadata endpoint rows")
 I,O,mp=(parse(raw[n])for n in("SOURCE_INDEX.json","ORIGIN_SOURCE_INDEX.json","MEMBER_PATH_MAP.json"))
 groups={g:{}for g,d,n in GROUPS}
 for g,d,count in GROUPS:
  need(len(I[g])==len(O[g])==count and set(I[g])==set(O[g]),"entire source metadata population")
  for name,row in I[g].items():
   need(row==O[g][name],"both original numeric indexes bind the same full member")
   groups[g][name]=read_pin(read,row)
 endpoint=dict(endpoint=ep,index=I,origin=O,index_raw=raw["SOURCE_INDEX.json"],origin_raw=raw["ORIGIN_SOURCE_INDEX.json"],
  map=mp,map_raw=raw["MEMBER_PATH_MAP.json"],actual_local_members={g:dict(I[g])for g,d,n in GROUPS},after=groups)
 return raw,endpoint

def load_unified_semantic_inputs(q,read):
 revision=q["matching_revision"];observed={}
 def take(path,row):
  need(str(path)==row["path"],"explicit complete semantic input")
  raw=read_pin(read,row);r=dict(path=row["path"],**pin(raw))
  need(path not in observed or observed[path]==r,"one immutable semantic input identity");observed[path]=r;return raw
 report_raw=read_pin(take,revision["semantic_report"]);report=parse(report_raw)
 need(report["status"]=="PASS_COMPLETE_COPY_PHASE64_SEMANTIC_OWNER_INPUT_CONSTRUCTION_ONLY"
  and report["full_SOURCE_admission"]is None and report["full_SOURCE_execution"]is False
  and report["semantic_models_executed"]is False and report["compiler_linker_native_executed"]is False,"actual construction is an input identity and confers no SOURCE or model qualification")
 need(report["factory"]==q["current_relation"]["factory"]and report["physical_binder"]==revision["semantic_binder"]
  and report["complete_source_metadata"]==revision["semantic_metadata"]and report["previous_smallint_source_metadata"]==revision["smallint_metadata"],"all original semantic factory input roles")
 need(report["current_endpoint"]==revision["numeric_endpoint"]and report["previous_smallint_endpoint"]==revision["smallint_endpoint"]
  and report["outputs"]["semantic"]==q["current_relation"]["semantic"]and report["outputs"]["union"]==q["current_relation"]["union"],"separate whole numeric source and current semantic identities")
 need(report["negative_controls"]==dict(original_c8fd=8,previous_smallint=8,current=8,total=24),"all three original construction refusal populations")
 binder=read_pin(take,revision["semantic_binder"])
 metadata,numeric=unified_metadata_endpoint(revision["semantic_metadata"],revision["numeric_endpoint"],take)
 smallint_metadata,smallint=unified_metadata_endpoint(revision["smallint_metadata"],revision["smallint_endpoint"],take)
 expected=revision["semantic_input_rows"]
 need(expected==[observed[p]for p in sorted(observed)],"every declared numeric/smallint/source metadata input actually read")
 return dict(binder_raw=binder,metadata=metadata,smallint_metadata=smallint_metadata,numeric=numeric,smallint=smallint,
  report=report,input_rows=expected)

def load_endpoint(q,read,previous_matching=None):
 Old,old_q=unified_previous_environment(q,read);revision=q["matching_revision"]
 control=verify_unified_physical_control(q,old_q,read)
 old=Old.load_endpoint(old_q,read)if previous_matching is None else previous_matching
 need(old["endpoint"]==old_q["current_endpoint"],"previous actual matching endpoint remains distinct")
 if "original_static_plan"not in old:
  Prior,prior_q=Old.prior_environment(old_q,read);prior=Prior.load_endpoint(prior_q,read)
  old["original_static_plan"]=Prior.static_input_plan(prior_q,prior)
 original_plan=Old.static_input_plan(old_q,old)
 e=q["current_endpoint"]
 need(set(e)=={"source_index","original_index","member_path_map"}and e["source_index"]==K["source_index"]and e["original_index"]==K["original_index"],"three exact new unified endpoint rows")
 iraw=read_pin(read,e["source_index"]);oraw=read_pin(read,e["original_index"]);mapraw=read_pin(read,e["member_path_map"])
 I,O,mapping=(parse(b)for b in(iraw,oraw,mapraw));current={g:{}for g,d,n in GROUPS}
 for g,d,count in GROUPS:
  need(len(I[g])==len(O[g])==count and set(I[g])==set(O[g])==set(old["index"][g]),"every original and unified110 member")
  for name,row in I[g].items():current[g][name]=read_pin(read,row)
 qr=read_pin(read,revision["query_integration"]);Query=module("_unified_complete_query_endpoint",qr,revision["query_integration"]["path"])
 seen={}
 def checked(path,row):
  need(str(path)==row["path"],"one explicit whole Query endpoint input");raw=read_pin(read,row);value=dict(path=row["path"],**pin(raw))
  need(path not in seen or seen[path]==value,"one whole Query input identity");seen[path]=value;return raw
 index,origin,member_map,members=Query.endpoint(e,current,checked)
 expected={r["path"]:r for r in revision["endpoint_input_rows"]}
 need(len(expected)==len(revision["endpoint_input_rows"])==469 and seen==expected,"all469 independent original/current Query endpoint inputs")
 need((index,origin,member_map)==(I,O,mapping)and len(members)==110,"same full indexes and all110 whole member relations")
 semantic_inputs=load_unified_semantic_inputs(q,read);numeric=semantic_inputs["numeric"]
 need(I["original_index"]==e["original_index"]and I["parent_index"]==O["parent_index"]==O["original_index"]==numeric["endpoint"]["source_index"],"complete unified16/origin16/numeric16 ancestry")
 need(old["original_current_endpoint"]["index"]["parent_index"]==old["selected_index_row"]==q["current_relation"]["selected_index"],"entire selected18 ancestry retained")
 need(current["source82"]==numeric["after"]["source82"]and current["canonical_client14"]==numeric["after"]["canonical_client14"],"all82 physical source and canonical14 bytes remain numeric source exact")
 need(I["limits"]==O["limits"]==numeric["index"]["limits"]==old["index"]["limits"]and {k:I[k]for k in K["counts"]}=={k:O[k]for k in K["counts"]}=={k:numeric["index"][k]for k in K["counts"]}==K["counts"],"all original14 limits and entire new4470 counts")
 raw_inputs={key:read_pin(read,row)for key,row in revision["lineage_inputs"].items()}
 PG=module("_unified_whole_source_endpoint_relation",read_pin(read,q["physical_gate"]),q["physical_gate"]["path"])
 M=module("_unified_original_source_parser_endpoint",current["source82"][BP],I["source82"][BP]["path"])
 bound=PG.unified_endpoint_relation(M,dict(current_endpoint=e,source_index_raw=iraw,origin_index_raw=oraw,member_path_map_raw=mapraw,actual_local_members={g:dict(I[g])for g,d,n in GROUPS},counts=dict(K["counts"])),numeric,raw_inputs,current)
 changed=[]
 for g,d,count in GROUPS:
  for name,raw in current[g].items():
   if raw!=old["after"][g][name]:changed.append(dict(group=g,name=name,before=pin(old["after"][g][name]),after=pin(raw)))
 need(len(changed)==8 and sum(r["group"]=="source82"for r in changed)==6 and {(r["group"],r["name"])for r in changed if r["group"]!="source82"}=={(g,"heptatorch/_tensor.py")for g in("client14","canonical_client14")},"whole previous matching to unified six physical and two client file changes")
 need(sum(len(raw)for g in current.values()for raw in g.values())==revision["complete_current_byte_count"]==32994456,"all110 current bytes")
 rows={r["path"]:r for r in original_plan}
 def add(row):
  value=dict(path=row["path"],**ident(row));need(value["path"]not in rows or rows[value["path"]]==value,"one full fixed input identity");rows[value["path"]]=value
 for row in revision["endpoint_input_rows"]+semantic_inputs["input_rows"]:add(row)
 for row in revision["lineage_inputs"].values():add(row)
 for row in(revision["original_request"],revision["original_helper"],revision["query_integration"],old_q["physical_gate"],q["physical_gate"]):add(row)
 lineage=dict(schema="r54.unified-matching-copy-phase64.complete-source-lineage.v1",current_endpoint=e,original_endpoint=numeric["endpoint"],
  previous_matching_endpoint=old["endpoint"],previous_matching_lineage=old["matching_inspection_lineage"],
  original_canonical_endpoint=old["original_current_endpoint"]["endpoint"],whole_endpoint_input_count=469,
  complete_numeric_to_merged_binding=bound,previous_matching_changed_members=changed,previous_matching_unchanged_members=102,
  unchanged_members=109,changed_members=bound["changed_members"],complete_original_source_endpoint_reexecuted=True,
  complete_query_endpoint_reexecuted=True,all_original14_limits_unchanged=True,whole_physical_controller_relation=control,
  numeric_HIA82_and_canonical14_bytes_unchanged=True,matching_other13_bytes_unchanged=True,
  full_SOURCE_admission=None,inherited_SOURCE_qualification=False,model_executed=False,compiler_executed=False,native_executed=False)
 return dict(endpoint=e,index=I,origin=O,index_raw=iraw,origin_raw=oraw,map=mapping,map_raw=mapraw,after=current,
  actual_local_members={g:dict(I[g])for g,d,n in GROUPS},selected_index=old["selected_index"],selected_index_raw=old["selected_index_raw"],selected_index_row=old["selected_index_row"],
  original_static_plan=original_plan,matching_inspection_lineage=lineage,matching_inspection_input_rows=[rows[p]for p in sorted(rows)],
  original_current_endpoint=old["original_current_endpoint"],previous_matching_endpoint=old,numeric_endpoint=numeric,
  unified_lineage_raws=raw_inputs,unified_semantic_inputs=semantic_inputs)

def prepare_physical_binding(q,read,legacy=None):
 Old,old_q=unified_previous_environment(q,read);old_prepared=Old.prepare_physical_binding(old_q,read,legacy)
 endpoint=load_endpoint(q,read,old_prepared["endpoint"]);current=endpoint["after"];previous=old_prepared["prior47"];L=old_prepared["legacy"];M=L["context"]["M"]
 need(current["source82"][BP]==previous["endpoint"]["after"]["source82"][BP]and M.LIMITS==endpoint["index"]["limits"],"whole original parser and14 limits")
 cp=M.parse_source(current["source82"][RP]);pp=previous["parsed"];ap=old_prepared["legacy_parsed"]
 need({k:cp[k]for k in("functions","blocks","instructions")}=={k:K["counts"][k]for k in("functions","blocks","instructions")},"complete current4470 physical counts")
 prior_delta=function_delta(pp,cp);e09_delta=function_delta(ap,cp)
 need(len(prior_delta["changed"])==69 and len(prior_delta["added"])==9 and not prior_delta["removed"]and prior_delta["unchanged"]==4392,"complete new69+9 full-function delta")
 for parsed in(pp,ap):
  need(set(parsed["definitions"])<=set(cp["definitions"])and all(parsed["signatures"][n]==cp["signatures"][n]for n in parsed["definitions"]),"all original physical names, ABI and effects retained")
 need(cp["definitions"][TARGET]==pp["definitions"][TARGET]==previous["fixed"]["query_after"],"entire original Query target body")
 r=q["current_relation"];factory_raw=read_pin(read,r["factory"],K["factory"]);Factory=module("_unified_complete134_semantic_factory",factory_raw,r["factory"]["path"])
 semantic=read_pin(read,r["semantic"],K["semantic"]);union_raw=read_pin(read,r["union"],K["union"])
 client_z=read_pin(read,r["client_relation"]["compressed"]);z=zlib.decompressobj();client_raw=z.decompress(client_z,K["client_relation"]["bytes"]+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(client_raw)==K["client_relation"]==ident(r["client_relation"]["decoded"]),"entire bounded current28 client byte relation")
 old=L["root_joint"]["after"]
 binding=dict(schema="r54.c8fd.current-physical-binding.v1",current_endpoint=endpoint["endpoint"],source_index_raw=endpoint["index_raw"],origin_index_raw=endpoint["origin_raw"],member_path_map_raw=endpoint["map_raw"],
  actual_local_members=endpoint["actual_local_members"],legacy_member_pins={g:{n:pin(b)for n,b in old[g].items()}for g,d,c in GROUPS},counts=dict(K["counts"]),complete_e09_to_current_function_delta=e09_delta,complete_prior47_to_current_function_delta=prior_delta)
 C=dict(old_prepared["physical_context"]);C.update(after=current,physical_parsed=cp,current_physical_binding=binding,
  unified_previous_matching_context=old_prepared["physical_context"],unified_numeric_endpoint=endpoint["numeric_endpoint"],unified_source_lineage_inputs=endpoint["unified_lineage_raws"])
 endpoint["prior_endpoint"]={k:previous["endpoint"][k]for k in("endpoint","index","origin","index_raw","origin_raw","map","map_raw","actual_local_members")}
 fixed=dict(previous["fixed"]);fixed["semantic_reference"]=semantic;fixed["union_spec"]=union_raw
 return dict(q=q,legacy=L,endpoint=endpoint,fixed=fixed,parsed=cp,legacy_parsed=ap,physical_context=C,physical_binding=binding,
  prior47=previous,Prior=old_prepared["Prior"],previous_matching=old_prepared,Factory=Factory,factory_raw=factory_raw,
  current_function_delta=e09_delta,prior47_function_delta=prior_delta,expected_semantic=semantic,expected_union_raw=union_raw,expected_client_relation_raw=client_raw)

def unified_semantic_product(Factory,F,endpoint,prior_after):
 inputs=endpoint["unified_semantic_inputs"]
 historical=dict(baseline=F["owner_baseline"],prior_physical=prior_after["source82"][RP],prior_semantic=F["semantic_reference"],prior_union=F["union_spec"],original19=F["old_owner_spec"],projection=F["projection"],query_after=F["query_after"])
 need({k:pin(v)for k,v in historical.items()}==Factory.SMALLINT_HISTORICAL,"all seven complete original historical construction inputs")
 numeric=inputs["numeric"]["after"]
 need(endpoint["after"]["source82"]==numeric["source82"]and endpoint["after"]["canonical_client14"]==numeric["canonical_client14"],"current physical HIA equals exact source-bound numeric factory endpoint")
 product=Factory.derive_copy_phase64(inputs["binder_raw"],endpoint["after"]["source82"][BP],endpoint["original_current_endpoint"]["after"],inputs["smallint"]["after"],numeric,inputs["smallint_metadata"],inputs["metadata"],historical)
 controls=product["negative_controls"]
 need(set(controls)=={"original_c8fd","previous_smallint","current"}and all(v["count"]==8 for v in controls.values()),"all24 original construction refusal checks freshly rerun")
 need(product["proof"]["copy_phase64_relation"]["all_original70_and19_and130_and132_checks_reexecuted"]is True
  and product["proof"]["copy_phase64_relation"]["all33_projection_checks_reexecuted"]is True,"entire original70/19/130/132 computation retained")
 return product

def verify_semantic_construction(prepared,put,out):
 Prior=prepared["Prior"];previous=prepared["prior47"];L=prepared["legacy"];M=L["context"]["M"];F=previous["fixed"];Factory=prepared["Factory"]
 prior_result=Prior.verify_semantic_construction(previous,put,Path(out)/"prior47-reference")
 prior_proof=prior_result["proof"]
 need(prior_result["semantic"]==F["semantic_reference"],"fresh complete original prior47 construction")
 del prior_result
 product=unified_semantic_product(Factory,F,prepared["endpoint"],previous["endpoint"]["after"])
 need(product["semantic"]==prepared["expected_semantic"]and enc(product["union"])==prepared["expected_union_raw"],"whole actual current semantic and134plus14 union independently regenerated")
 need(len(product["union"]["functions"])==134 and len(product["union"]["new_helpers"])==14 and product["parsed"]["functions"]==4470,"complete current4470 semantic population")
 clients=complete_client_relation(prepared);endpoint=prepared["endpoint"]
 proof_value=product["proof"]
 need(proof_value["physical_delta_counts"]==dict(changed=69,added=9,removed=0,unchanged=4392),"all current whole-body relation counts")
 expected_delta={r["function"]:r for r in prepared["prior47_function_delta"]["rows"]}
 need(set(expected_delta)=={r["function"]for r in proof_value["complete_prior_to_current_physical_rows"]},"all4470 physical delta rows")
 for row in proof_value["complete_prior_to_current_physical_rows"]:
  need(row["before"]==expected_delta[row["function"]]["before"]and row["after"]==expected_delta[row["function"]]["after"],"complete body relation agrees across independent construction phases")
 value=dict(schema="r54.c8fd.complete-current-static-semantic-construction.v1",status="PASS_COMPLETE_CURRENT_SOURCE_CONSTRUCTION_ONLY",
  current_endpoint=endpoint["endpoint"],physical_runtime=pin(endpoint["after"]["source82"][RP]),semantic_runtime=pin(product["semantic"]),owner_baseline=pin(F["owner_baseline"]),
  full_raw_indexes=dict(
   legacy_e09_index=index_envelope(prepared["q"]["files"]["e09_index"],prepared["q"]["files"]["e09_index"],F["e09_index"]),
   canonical_source_index=index_envelope(endpoint["endpoint"]["source_index"],endpoint["endpoint"]["source_index"],endpoint["index_raw"]),
   original_source_index=index_envelope(endpoint["endpoint"]["original_index"],endpoint["endpoint"]["original_index"],endpoint["origin_raw"])),
  complete_ancestry_raw_indexes=dict(
   selected_original18=index_envelope(endpoint["selected_index_row"],endpoint["selected_index_row"],endpoint["selected_index_raw"]),
   prior47_canonical=index_envelope(previous["endpoint"]["endpoint"]["source_index"],previous["endpoint"]["map"]["original_index_bytes"],previous["endpoint"]["index_raw"]),
   prior47_origin=index_envelope(previous["endpoint"]["endpoint"]["original_index"],previous["endpoint"]["map"]["original_origin_index_bytes"],previous["endpoint"]["origin_raw"])),
  matching_inspection_lineage=endpoint["matching_inspection_lineage"],
  matching_original_current_raw_indexes=dict(
   source=index_envelope(endpoint["original_current_endpoint"]["endpoint"]["source_index"],endpoint["original_current_endpoint"]["endpoint"]["source_index"],endpoint["original_current_endpoint"]["index_raw"]),
   origin=index_envelope(endpoint["original_current_endpoint"]["endpoint"]["original_index"],endpoint["original_current_endpoint"]["endpoint"]["original_index"],endpoint["original_current_endpoint"]["origin_raw"])),
  current_function_count=4470,original_baseline_count=4456,owner_function_rows=134,owner_helper_rows=14,
  complete_e09_to_current_function_delta=prepared["current_function_delta"],complete_prior47_to_current_function_delta=prepared["prior47_function_delta"],
  complete_prior47_static_construction=prior_proof,complete_current_source_relation=proof_value,complete_current134_plus14_union=product["union"],
  complete_original24_construction_negatives=product["negative_controls"],all_original130_and132_relations_reexecuted=True,
  complete_current28_client_source_relation=clients,all_original70_and19_edit_prefixes_retained=True,
  all4437_ordinary_current_bodies_and_calls_equal_physical=True,all_current_ABI_preserved=True,whole_physical_semantic_inverse=True,
  whole_owner_baseline_semantic_inverse=True,original_source_indices_unmodified=True,
  model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None)
 proof=pack(put,Path(out)/"COMPLETE_CURRENT_STATIC_CONSTRUCTION.json.zlib",value)
 return dict(semantic=product["semantic"],parsed=product["parsed"],baseline=F["owner_baseline"],baseline_parsed=product["baseline_parsed"],
  union=product["union"],proof=proof,record=value)

def finalize_static_endpoint(q,endpoint,physical_value,construction_proof,final_input_rows,put,out):
 expected=static_input_plan(q,endpoint)
 need(type(final_input_rows)is list and final_input_rows==expected,"every complete static input has a fresh successful final read")
 need(physical_value["physical"]["counts"]==K["counts"]and physical_value["physical"]["all64_original14"]is True
      and physical_value["physical"]["original_limits"]==endpoint["index"]["limits"],"actual current physical result and original limits")
 need(physical_value["ssa"]["aggregate_functions"]==4470 and physical_value["ssa"]["unit_function_instances"]==4498
      and physical_value["declarations"]["unit_function_instances"]==4498 and physical_value["cfg"]["unit_function_instances"]==4498,"entire original physical populations")
 need(set(construction_proof)=={"compressed","decoded"}and set(construction_proof["decoded"])=={"bytes","sha256"},"complete actual construction proof envelope")
 physical_proof=pack(put,Path(out)/"COMPLETE_CURRENT_PHYSICAL_GATE.json.zlib",physical_value)
 inventory=put(Path(out)/"COMPLETE_STATIC_INPUTS.json",enc(dict(schema="r54.c8fd.complete-static-input-inventory.v1",
  inputs=expected,count=len(expected),complete_bytes=sum(r["bytes"]for r in expected),all_final_inputs_reread=True)))
 fact=dict(schema="r54.c8fd.shared-complete-static-verification.v1",
  status="PASS_COMPLETE_CURRENT_CONSTRUCTION_AND_PHYSICAL64_ONLY",
  source_index=endpoint["endpoint"]["source_index"],original_index=endpoint["endpoint"]["original_index"],
  member_path_map=endpoint["endpoint"]["member_path_map"],actual_local_members=endpoint["actual_local_members"],
  canonical_source_index_bytes=pin(endpoint["index_raw"]),original_index_bytes=pin(endpoint["origin_raw"]),
  helper=dict(q["helper"]),physical_gate_controller=dict(q["physical_gate"]),pure_parser_reuse_controller=dict(q["parser_memo"]),complete_static_inputs=inventory,
  complete_current_physical_gate=physical_proof,complete_current_construction=construction_proof,
  counts=dict(K["counts"]),all14_limits=dict(endpoint["index"]["limits"]),unit_function_instances=4498,
  original_e09_construction_reexecuted=True,all110_current_members_complete=True,
  whole_current_semantic_inverse=True,owner_baseline_functions=4456,owner_function_rows=134,owner_helper_rows=14,
  ordinary_current_functions=4437,all_content_reads_injected=True,all_content_writes_injected=True,
  model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None,
  canonical_index_unmodified=True,matching_inspection_lineage=endpoint["matching_inspection_lineage"])
 report=put(Path(out)/"CURRENT_STATIC_VERIFICATION.json",enc(fact))
 return dict(canonical_index=endpoint["index"],original_index=endpoint["origin"],source_index=endpoint["endpoint"]["source_index"],
  origin_index=endpoint["endpoint"]["original_index"],fact=fact,report=report)


# Canonical current110 explicit source147 extension; prior helper is retained above.
CI147_REVISION=json.loads('{"canonical_profile":{"bytes":21724,"path":"/heptatorch/current110-source147-inputs-v1/PROFILE.json","sha256":"f7066be330237dbb7270c1acfca4f1d15fed6d295e01c46bbba353532d986431"},"complete_current_byte_count":32967803,"current_endpoint":{"member_path_map":{"bytes":90851,"path":"/heptatorch/current110-source147-inputs-v1/MEMBER_PATH_MAP.json","sha256":"8f3892961edd158a090fa4d099afca30c4b142c990148cf3a65e28f89f4cb812"},"original_index":{"bytes":42712,"path":"/heptatorch/current110-source147-inputs-v1/ORIGIN_SOURCE_INDEX.json","sha256":"b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c"},"source_index":{"bytes":42712,"path":"/heptatorch/current110-source147-inputs-v1/SOURCE_INDEX.json","sha256":"b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c"}},"current_physical_base":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-source110-v1/candidate","current_physical_gate":{"bytes":169874,"path":"/heptatorch/current110-source147-inputs-v1/CURRENT110_PHYSICAL_GATE.py","sha256":"e14084b9e51018aa703a7d70a27f1bfbc78f10263c5607f78f36f9003546104a"},"current_semantic":{"bytes":15713632,"path":"/heptatorch/current110-source147-inputs-v1/CURRENT_SEMANTIC_VIEW.hepta","sha256":"45d72545811e3a850ae3d8e8280059e287b38debbd00e7a96f1de0b2adbf890c"},"current_union":{"bytes":5745332,"path":"/heptatorch/current110-source147-inputs-v1/OWNER147_UNION_SPEC.json","sha256":"e910dcfc2ca990b5c4b10da2e6f5c5731f76874e1787368501eb0524164e0181"},"full_SOURCE_admission":null,"original110_and1192_input_scope_retained":true,"original32_admission":null,"previous_helper":{"bytes":59166,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-source-controls-v2/CURRENT_TARGET_INTEGRATION.py","sha256":"5131a53e919870de8dd2d28ae3a08c1c2c91b2ae8da7aa02f11f73a26901c50c"},"previous_physical_gate":{"bytes":150327,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-source-controls-v2/CURRENT_PHYSICAL_GATE.py","sha256":"35a1b5659cfd80791f713c56b56d3f8c01d401cbd988aab4971575badb6563a9"},"previous_request":{"bytes":732625,"path":"/heptatorch/current110-source147-inputs-v1/PRIOR_UNIFIED_STATIC_REQUEST.json","sha256":"c797482216d8ef0b0c5caf7548b711436dfa56b5ca001d5760c5f5d471ee429e"},"schema":"heptatorch.current110.source147.complete-static-revision.v1","semantic_bridge":{"bytes":69653,"path":"/heptatorch/current110-source147-inputs-v1/CURRENT110_OWNER_SEMANTIC_BRIDGE.py","sha256":"b0435ea43d237913bb40d362b8d52d95b8428607455788c3f077dcb365bfc1e8"},"semantic_relation":{"bytes":5854320,"path":"/heptatorch/current110-source147-inputs-v1/COMPLETE_SOURCE_RELATION.json","sha256":"9e9343ad024be2db2105ccaef2f1b25040852469e2e059dca33c47801babdc5f"}}')
CI147_REVISION_PIN=json.loads('{"bytes":3206,"sha256":"f82a1859374667b302b63a71ebe80e71a325128af5857b18dea5dc78d2722f9c"}')
CI147_OLD_HELPER=json.loads('{"bytes":59166,"sha256":"5131a53e919870de8dd2d28ae3a08c1c2c91b2ae8da7aa02f11f73a26901c50c"}')
CI147_OLD_REQUEST=json.loads('{"bytes":732625,"sha256":"c797482216d8ef0b0c5caf7548b711436dfa56b5ca001d5760c5f5d471ee429e"}')
# Appended current147 adapter. The complete original59166-byte helper stays above.
CI147_PREVIOUS_K=copy.deepcopy(K)
K=copy.deepcopy(K)
K.update(source_index=CI147_REVISION["current_endpoint"]["source_index"],
 original_index=CI147_REVISION["current_endpoint"]["original_index"],
 counts=dict(functions=4470,blocks=44441,instructions=210404,external_calls=26562,unit_count=64),
 factory=ident(CI147_REVISION["semantic_bridge"]),semantic=ident(CI147_REVISION["current_semantic"]),
 union=ident(CI147_REVISION["current_union"]))

def ci147_delta_counts(delta):
 need(type(delta)is dict and set(delta)=={"legacy_functions","current_functions","added","removed","changed","unchanged","rows"},"complete original function-delta schema")
 return dict(changed=len(delta["changed"]),added=len(delta["added"]),removed=len(delta["removed"]),unchanged=delta["unchanged"])

def ci147_previous_environment(q,read):
 need(type(q)is dict and q.get("ci_revision")==CI147_REVISION and pin(enc(q["ci_revision"]))==CI147_REVISION_PIN,"entire explicit source147 revision")
 raw=read_pin(read,CI147_REVISION["previous_request"],CI147_OLD_REQUEST);old_q=parse(raw)
 helper=read_pin(read,CI147_REVISION["previous_helper"],CI147_OLD_HELPER)
 need(old_q["helper"]==CI147_REVISION["previous_helper"] and old_q["physical_gate"]==CI147_REVISION["previous_physical_gate"],"entire previous unified request/helper/gate identities")
 expected=copy.deepcopy(old_q)
 expected["helper"]=q["helper"];expected["current_endpoint"]=CI147_REVISION["current_endpoint"]
 expected["physical_gate"]=CI147_REVISION["current_physical_gate"];expected["ci_revision"]=CI147_REVISION
 expected["physical_base"]=CI147_REVISION["current_physical_base"]
 for key in("factory","semantic","union"):
  expected["current_relation"][key]=CI147_REVISION[{"factory":"semantic_bridge","semantic":"current_semantic","union":"current_union"}[key]]
 need(q==expected,"only explicit new helper/source/semantic/gate fields change; all original obligations retained")
 need(pin(enc(old_q["matching_revision"]))==CI147_PREVIOUS_K["matching_revision"]==K["matching_revision"],"entire original unified revision remains unchanged")
 return module("_source147_complete_original_unified_helper",helper,old_q["helper"]["path"]),old_q

def ci147_canonical_metadata(q,read):
 e=q["current_endpoint"];rev=q["ci_revision"]
 raws={key:read_pin(read,e[key])for key in("source_index","original_index","member_path_map")}
 pr=read_pin(read,rev["canonical_profile"]);I,O,mapping=(parse(raws[k])for k in("source_index","original_index","member_path_map"));profile=parse(pr)
 need(e==rev["current_endpoint"] and set(e)=={"source_index","original_index","member_path_map"},"three exact canonical147 endpoint roles")
 need(profile["source_counts"]==dict(functions=4470,blocks=44441,instructions=210404,units_planned=64) and {k:I[k] for k in K["counts"]}=={k:O[k] for k in K["counts"]}==K["counts"],"all actual source147 counts")
 need(profile["expected_native_sha256"]is None and profile["runtime_qualified"]is False and profile["full_pytorch_rewrite_complete"]is False,"no inherited native or full rewrite qualification")
 need(profile["source_origin_index"]==pin(raws["original_index"]) and profile["original14_limits"]==I["limits"]==O["limits"],"entire original index and fourteen limits")
 need(profile["source_roots"]=={"canonical":"canonical-client14","matching":"client14","source82":"source82"},"three canonical source roots")
 need(set(mapping)=={"schema","original_source_index","canonical_profile","members","full_SOURCE_admission"} and mapping["schema"]=="heptatorch.current110.ci-source110-logical-path-map.v1","exact source110 path-map schema")
 need(mapping["original_source_index"]==pin(raws["original_index"]) and mapping["canonical_profile"]==pin(pr) and mapping["full_SOURCE_admission"]is None,"exact profile/origin map without transferred qualification")
 need(type(mapping["members"])is list and len(mapping["members"])==110,"all110 complete map rows")
 by={}
 for row in mapping["members"]:
  need(type(row)is dict and set(row)=={"group","name","before","after","whole_bytes_equal"},"complete original/current path row")
  key=(row["group"],row["name"]);need(key not in by,"one full source map member");by[key]=row
 expected=copy.deepcopy(O);current={g:{}for g,d,n in GROUPS};members=[];names=set()
 for g,d,n in GROUPS:
  need(len(I[g])==len(O[g])==n and set(I[g])==set(O[g]),"all original/current "+g+" names")
  for name,row in I[g].items():
   need(type(row)is dict and set(row)=={"path","bytes","sha256"} and Path(row["path"]).is_absolute(),"one exact explicit source path")
   body=read_pin(read,row);key=(g,name);relative=d+"/"+name;names.add(relative)
   need(pin(body)==profile["files"][relative]==ident(O[g][name]),"entire canonical source byte identity")
   relation=by[key];need(relation["before"]==O[g][name] and relation["after"]==row and relation["whole_bytes_equal"]is True,"exact path-only source translation")
   current[g][name]=body;members.append(dict(group=g,name=name,original=O[g][name],local=row,whole_bytes_equal=True))
  expected[g]=dict(I[g])
 need(I==expected and set(profile["files"])==names and len(names)==110 and set(by)=={(g,n)for g in current for n in current[g]},"complete110 source/profile/map bijection with other index fields unchanged")
 need(len({r["local"]["path"]for r in members}|{r["path"]for r in e.values()})==113,"all source and endpoint paths distinct")
 need(sum(len(b)for group in current.values()for b in group.values())==rev["complete_current_byte_count"]==32967803,"all110 complete actual bytes")
 return dict(endpoint=e,index=I,origin=O,index_raw=raws["source_index"],origin_raw=raws["original_index"],
  map=mapping,map_raw=raws["member_path_map"],profile=profile,profile_raw=pr,after=current,
  actual_local_members={g:dict(I[g])for g,d,n in GROUPS},complete_member_relations=members)

def load_endpoint(q,read,previous_unified=None):
 Old,old_q=ci147_previous_environment(q,read)
 old=Old.load_endpoint(old_q,read)if previous_unified is None else previous_unified
 need(old["endpoint"]==old_q["current_endpoint"],"separate complete previous unified endpoint")
 endpoint=ci147_canonical_metadata(q,read);rev=q["ci_revision"]
 for g in("client14","canonical_client14"):need(endpoint["after"][g]==old["after"][g],"all28 current client bytes remain original unified bytes")
 need(endpoint["after"]["source82"][BP]==old["after"]["source82"][BP],"complete original source parser unchanged")
 original_plan=Old.static_input_plan(old_q,old);rows={r["path"]:dict(r)for r in original_plan}
 def add(row):
  r=dict(path=row["path"],**ident(row));need(r["path"]not in rows or rows[r["path"]]==r,"one exact source147 input identity");rows[r["path"]]=r
 for key in("previous_request","previous_helper","previous_physical_gate","canonical_profile","semantic_bridge","semantic_relation","current_semantic","current_union","current_physical_gate"):add(rev[key])
 for row in q["current_endpoint"].values():add(row)
 for group in endpoint["actual_local_members"].values():
  for row in group.values():add(row)
 bridge_raw=read_pin(read,rev["semantic_relation"])
 factory_raw=read_pin(read,old_q["current_relation"]["factory"])
 client_z=read_pin(read,old_q["current_relation"]["client_relation"]["compressed"]);decoder=zlib.decompressobj()
 client_raw=decoder.decompress(client_z,CI147_PREVIOUS_K["client_relation"]["bytes"]+1)
 need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and pin(client_raw)==CI147_PREVIOUS_K["client_relation"]==ident(old_q["current_relation"]["client_relation"]["decoded"]),"entire bounded original28 client relation")
 client_current,client_inverse=ci147_client_metadata_relation(client_raw,endpoint["index_raw"],old["index_raw"])
 endpoint.update(original_static_plan=original_plan,matching_inspection_input_rows=[rows[p]for p in sorted(rows)],
  selected_index=old["selected_index"],selected_index_raw=old["selected_index_raw"],selected_index_row=old["selected_index_row"],
  original_current_endpoint=old["original_current_endpoint"],previous_matching_endpoint=old["previous_matching_endpoint"],
  numeric_endpoint=old["numeric_endpoint"],unified_lineage_raws=old["unified_lineage_raws"],unified_semantic_inputs=old["unified_semantic_inputs"],
  ci_previous_unified_endpoint=old,ci_previous_unified_request=old_q,ci_previous_unified_helper=Old,
  ci_previous_factory_raw=factory_raw,ci_semantic_bridge_raw=bridge_raw,
  ci_client_relation_inverse=client_inverse,ci_current_client_relation_raw=client_current)
 endpoint["matching_inspection_lineage"]=dict(schema="heptatorch.current110.source147.complete-source-lineage.v1",
  current_endpoint=endpoint["endpoint"],canonical_profile=pin(endpoint["profile_raw"]),
  previous_unified_endpoint=old["endpoint"],complete_previous_unified_lineage=old["matching_inspection_lineage"],
  entire_previous_static_inputs=original_plan,complete_current110_members=endpoint["complete_member_relations"],
  complete_source147_revision=rev,all28_client_bytes_identical=True,all_original14_limits_unchanged=True,
  complete_client28_selected_index_inverse=client_inverse,
  previous_source_input_relation_reexecuted=True,current_physical_gate_reexecuted=False,
  full_SOURCE_admission=None,historical_qualification_transferred=False,model_executed=False,native_executed=False)
 return endpoint

def ci147_client_metadata_relation(old_raw,index_raw,old_index_raw):
 old=parse(old_raw)
 need(old["selected_current_index"]==pin(old_index_raw),"entire original current28 client relation selected index")
 value=copy.deepcopy(old);value["selected_current_index"]=pin(index_raw);raw=enc(value)
 inverse=copy.deepcopy(value);inverse["selected_current_index"]=old["selected_current_index"]
 need(enc(inverse)==old_raw and {k:v for k,v in value.items()if k!="selected_current_index"}=={k:v for k,v in old.items()if k!="selected_current_index"},"only full selected-index pin changes; all28 client bodies and predicates identical")
 return raw,dict(schema="heptatorch.current110.complete-client28-selected-index-inverse.v1",
  original=pin(old_raw),current=pin(raw),before=old["selected_current_index"],after=value["selected_current_index"],
  all_other_fields_equal=True,complete_forward_inverse=True)

def prepare_physical_binding(q,read,legacy=None):
 Old,old_q=ci147_previous_environment(q,read);old_prepared=Old.prepare_physical_binding(old_q,read,legacy)
 endpoint=load_endpoint(q,read,old_prepared["endpoint"]);current=endpoint["after"];previous=old_prepared["prior47"];L=old_prepared["legacy"];M=L["context"]["M"]
 need(current["source82"][BP]==previous["endpoint"]["after"]["source82"][BP] and M.LIMITS==endpoint["index"]["limits"],"whole original parser and fourteen limits")
 cp=M.parse_source(current["source82"][RP]);pp=previous["parsed"];ap=old_prepared["legacy_parsed"]
 need({k:cp[k]for k in("functions","blocks","instructions")}=={k:K["counts"][k]for k in("functions","blocks","instructions")},"complete current147 physical counts")
 prior_delta=function_delta(pp,cp);e09_delta=function_delta(ap,cp)
 for parsed in(pp,ap):
  need(set(parsed["definitions"])<=set(cp["definitions"]) and all(parsed["signatures"][n]==cp["signatures"][n]for n in parsed["definitions"]),"all historical names ABIs and effects retained")
 need(cp["definitions"][TARGET]==pp["definitions"][TARGET]==previous["fixed"]["query_after"],"entire original Query target body")
 r=q["current_relation"];factory_raw=read_pin(read,r["factory"],K["factory"]);Factory=module("_source147_complete_semantic_factory",factory_raw,r["factory"]["path"])
 need(factory_raw[:CI147_PREVIOUS_K["factory"]["bytes"]]==endpoint["ci_previous_factory_raw"],"complete original54235 semantic factory remains byte-exact prefix")
 semantic=read_pin(read,r["semantic"],K["semantic"]);union_raw=read_pin(read,r["union"],K["union"])
 old_client=old_prepared["expected_client_relation_raw"]
 need(pin(old_client)==CI147_PREVIOUS_K["client_relation"],"whole original current28 client relation")
 client_raw,client_inverse=ci147_client_metadata_relation(old_client,endpoint["index_raw"],old_prepared["endpoint"]["index_raw"])
 old=L["root_joint"]["after"]
 binding=dict(schema="r54.c8fd.current-physical-binding.v1",current_endpoint=endpoint["endpoint"],source_index_raw=endpoint["index_raw"],
  origin_index_raw=endpoint["origin_raw"],member_path_map_raw=endpoint["map_raw"],actual_local_members=endpoint["actual_local_members"],
  legacy_member_pins={g:{n:pin(b)for n,b in old[g].items()}for g,d,c in GROUPS},counts=dict(K["counts"]),
  complete_e09_to_current_function_delta=e09_delta,complete_prior47_to_current_function_delta=prior_delta)
 C=dict(old_prepared["physical_context"]);C.update(after=current,physical_parsed=cp,current_physical_binding=binding,
  ci_previous_unified_context=old_prepared["physical_context"],
  ci_semantic_bridge_raw=endpoint["ci_semantic_bridge_raw"])
 C["ci_source_endpoint"]=dict(profile_raw=endpoint["profile_raw"],source_index_raw=endpoint["index_raw"],origin_index_raw=endpoint["origin_raw"],
  member_path_map_raw=endpoint["map_raw"],endpoint=endpoint["endpoint"],actual_local_members=endpoint["actual_local_members"])
 PG=module("_source147_complete_physical_relation",read_pin(read,q["physical_gate"]),q["physical_gate"]["path"])
 prior_context=PG.ci_previous_unified_context(C);members=PG.ci_canonical_source_endpoint(C);delta=PG.ci_complete_physical_delta(C,prior_context)
 need(delta["complete_prior47_to_current_function_delta"]==prior_delta and delta["complete_e09_to_current_function_delta"]==e09_delta,"full current deltas agree across independent physical relations")
 endpoint["prior_endpoint"]={k:previous["endpoint"][k]for k in("endpoint","index","origin","index_raw","origin_raw","map","map_raw","actual_local_members")}
 endpoint["ci_client_relation_inverse"]=client_inverse
 need(endpoint["matching_inspection_lineage"]["complete_client28_selected_index_inverse"]==client_inverse,"pure endpoint and physical preparation use the same exact client28 index relation")
 fixed=dict(previous["fixed"]);fixed["semantic_reference"]=semantic;fixed["union_spec"]=union_raw
 return dict(q=q,legacy=L,endpoint=endpoint,fixed=fixed,parsed=cp,legacy_parsed=ap,physical_context=C,physical_binding=binding,
  prior47=previous,Prior=old_prepared["Prior"],previous_matching=old_prepared,Factory=Factory,factory_raw=factory_raw,
  current_function_delta=e09_delta,prior47_function_delta=prior_delta,expected_semantic=semantic,expected_union_raw=union_raw,
  expected_client_relation_raw=client_raw,ci_previous_unified=old_prepared)

def unified_semantic_product(Factory,F,endpoint,prior_after):
 Old=endpoint["ci_previous_unified_helper"];previous=endpoint["ci_previous_unified_endpoint"]
 previous_factory=module("_source147_original134_semantic_factory",endpoint["ci_previous_factory_raw"],endpoint["ci_previous_unified_request"]["current_relation"]["factory"]["path"])
 old=Old.unified_semantic_product(previous_factory,F,previous,prior_after)
 need(pin(old["semantic"])==CI147_PREVIOUS_K["semantic"] and pin(enc(old["union"]))==CI147_PREVIOUS_K["union"],"complete original134 semantic and union freshly regenerated")
 inputs=dict(factory=endpoint["ci_previous_factory_raw"],parser=endpoint["after"]["source82"][BP],baseline=F["owner_baseline"],
  prior_physical=previous["after"]["source82"][RP],prior_semantic=old["semantic"],current_physical=endpoint["after"]["source82"][RP],
  prior_union=enc(old["union"]),projection=F["projection"],query_after=F["query_after"])
 product=Factory.ci_derive_semantic(inputs);cache_controls=Factory.ci_semantic_cache_controls()
 need(enc(product["proof"])==endpoint["ci_semantic_bridge_raw"],"complete actual source147 semantic relation independently regenerated")
 M=module("_source147_complete_parser",inputs["parser"],endpoint["index"]["source82"][BP]["path"])
 parsed=M.parse_source(product["semantic"]);baseline_parsed=M.parse_source(inputs["baseline"])
 prior_parsed=M.parse_source(prior_after["source82"][RP]);physical_parsed=M.parse_source(inputs["current_physical"])
 delta=function_delta(prior_parsed,physical_parsed)
 need(delta["legacy_functions"]==4461 and delta["current_functions"]==4470 and len(delta["added"])==9 and not delta["removed"],"entire original prior47/current function population retained")
 rows=delta["rows"]
 proof=dict(schema="heptatorch.current110.complete-current147-static-semantic-relation.v1",
  previous134_relation=old["proof"],current147_relation=product["proof"],physical_delta_counts=ci147_delta_counts(delta),
  complete_prior_to_current_physical_rows=rows,whole_current_function_rows=product["proof"]["whole_current_function_rows"],
  complete_client28_selected_index_inverse=endpoint["ci_client_relation_inverse"],
  all_original24_construction_negatives_reexecuted=True,all_current147_seventeen_construction_negatives_reexecuted=True,
  all_current147_twelve_pin_cache_controls_reexecuted=True,original134_semantic=pin(old["semantic"]),current147_semantic=pin(product["semantic"]),
  model_executed=False,native_executed=False,full_SOURCE_admission=None,original32_admission=None)
 return dict(semantic=product["semantic"],parsed=parsed,baseline_parsed=baseline_parsed,union=product["union"],proof=proof,
  negative_controls=old["negative_controls"],current147_negative_controls=product["negative_controls"],current147_pin_cache_controls=cache_controls)

def verify_semantic_construction(prepared,put,out):
 Prior=prepared["Prior"];previous=prepared["prior47"];L=prepared["legacy"];M=L["context"]["M"];F=previous["fixed"];Factory=prepared["Factory"]
 prior_result=Prior.verify_semantic_construction(previous,put,Path(out)/"prior47-reference")
 prior_proof=prior_result["proof"]
 need(prior_result["semantic"]==F["semantic_reference"],"fresh complete original prior47 construction")
 del prior_result
 product=unified_semantic_product(Factory,F,prepared["endpoint"],previous["endpoint"]["after"])
 need(product["semantic"]==prepared["expected_semantic"]and enc(product["union"])==prepared["expected_union_raw"],"whole actual current semantic and147plus14 union independently regenerated")
 need(len(product["union"]["functions"])==147 and len(product["union"]["new_helpers"])==14 and product["parsed"]["functions"]==4470,"complete current4470 semantic population")
 clients=complete_client_relation(prepared);endpoint=prepared["endpoint"]
 proof_value=product["proof"]
 need(proof_value["physical_delta_counts"]==ci147_delta_counts(prepared["prior47_function_delta"]) and proof_value["previous134_relation"]["physical_delta_counts"]==dict(changed=69,added=9,removed=0,unchanged=4392),"all current and original134 whole-body relation counts")
 expected_delta={r["function"]:r for r in prepared["prior47_function_delta"]["rows"]}
 need(set(expected_delta)=={r["function"]for r in proof_value["complete_prior_to_current_physical_rows"]},"all4470 physical delta rows")
 for row in proof_value["complete_prior_to_current_physical_rows"]:
  need(row["before"]==expected_delta[row["function"]]["before"]and row["after"]==expected_delta[row["function"]]["after"],"complete body relation agrees across independent construction phases")
 value=dict(schema="r54.c8fd.complete-current-static-semantic-construction.v1",status="PASS_COMPLETE_CURRENT_SOURCE_CONSTRUCTION_ONLY",
  current_endpoint=endpoint["endpoint"],physical_runtime=pin(endpoint["after"]["source82"][RP]),semantic_runtime=pin(product["semantic"]),owner_baseline=pin(F["owner_baseline"]),
  full_raw_indexes=dict(
   legacy_e09_index=index_envelope(prepared["q"]["files"]["e09_index"],prepared["q"]["files"]["e09_index"],F["e09_index"]),
   canonical_source_index=index_envelope(endpoint["endpoint"]["source_index"],endpoint["endpoint"]["source_index"],endpoint["index_raw"]),
   original_source_index=index_envelope(endpoint["endpoint"]["original_index"],endpoint["endpoint"]["original_index"],endpoint["origin_raw"])),
  complete_ancestry_raw_indexes=dict(
   selected_original18=index_envelope(endpoint["selected_index_row"],endpoint["selected_index_row"],endpoint["selected_index_raw"]),
   prior47_canonical=index_envelope(previous["endpoint"]["endpoint"]["source_index"],previous["endpoint"]["map"]["original_index_bytes"],previous["endpoint"]["index_raw"]),
   prior47_origin=index_envelope(previous["endpoint"]["endpoint"]["original_index"],previous["endpoint"]["map"]["original_origin_index_bytes"],previous["endpoint"]["origin_raw"])),
  matching_inspection_lineage=endpoint["matching_inspection_lineage"],
  matching_original_current_raw_indexes=dict(
   source=index_envelope(endpoint["original_current_endpoint"]["endpoint"]["source_index"],endpoint["original_current_endpoint"]["endpoint"]["source_index"],endpoint["original_current_endpoint"]["index_raw"]),
   origin=index_envelope(endpoint["original_current_endpoint"]["endpoint"]["original_index"],endpoint["original_current_endpoint"]["endpoint"]["original_index"],endpoint["original_current_endpoint"]["origin_raw"])),
  current_function_count=4470,original_baseline_count=4456,owner_function_rows=147,owner_helper_rows=14,
  complete_e09_to_current_function_delta=prepared["current_function_delta"],complete_prior47_to_current_function_delta=prepared["prior47_function_delta"],
  complete_prior47_static_construction=prior_proof,complete_current_source_relation=proof_value,complete_current147_plus14_union=product["union"],
  complete_original24_construction_negatives=product["negative_controls"],complete_current147_construction_negatives=product["current147_negative_controls"],complete_current147_pin_cache_controls=product["current147_pin_cache_controls"],all_original130_and132_relations_reexecuted=True,all_original134_relations_reexecuted=True,
  complete_current28_client_source_relation=clients,all_original70_and19_edit_prefixes_retained=True,
  all4437_ordinary_current_bodies_and_calls_equal_physical=True,all_current_ABI_preserved=True,whole_physical_semantic_inverse=True,
  whole_owner_baseline_semantic_inverse=True,original_source_indices_unmodified=True,
  model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None)
 proof=pack(put,Path(out)/"COMPLETE_CURRENT_STATIC_CONSTRUCTION.json.zlib",value)
 return dict(semantic=product["semantic"],parsed=product["parsed"],baseline=F["owner_baseline"],baseline_parsed=product["baseline_parsed"],
  union=product["union"],proof=proof,record=value)

def finalize_static_endpoint(q,endpoint,physical_value,construction_proof,final_input_rows,put,out):
 expected=static_input_plan(q,endpoint)
 need(type(final_input_rows)is list and final_input_rows==expected,"every complete static input has a fresh successful final read")
 need(physical_value["physical"]["counts"]==K["counts"]and physical_value["physical"]["all64_original14"]is True
      and physical_value["physical"]["original_limits"]==endpoint["index"]["limits"],"actual current physical result and original limits")
 need(physical_value["ssa"]["aggregate_functions"]==4470 and physical_value["ssa"]["unit_function_instances"]==4498
      and physical_value["declarations"]["unit_function_instances"]==4498 and physical_value["cfg"]["unit_function_instances"]==4498,"entire original physical populations")
 need(set(construction_proof)=={"compressed","decoded"}and set(construction_proof["decoded"])=={"bytes","sha256"},"complete actual construction proof envelope")
 physical_proof=pack(put,Path(out)/"COMPLETE_CURRENT_PHYSICAL_GATE.json.zlib",physical_value)
 physical_transfer=ci147_pack_complete_physical_transfer(put,Path(out)/"COMPLETE_CURRENT_PHYSICAL_TRANSFER.json.zlib",physical_value,physical_proof["decoded"])
 inventory=put(Path(out)/"COMPLETE_STATIC_INPUTS.json",enc(dict(schema="r54.c8fd.complete-static-input-inventory.v1",
  inputs=expected,count=len(expected),complete_bytes=sum(r["bytes"]for r in expected),all_final_inputs_reread=True)))
 fact=dict(schema="r54.c8fd.shared-complete-static-verification.v1",
  status="PASS_COMPLETE_CURRENT_CONSTRUCTION_AND_PHYSICAL64_ONLY",
  source_index=endpoint["endpoint"]["source_index"],original_index=endpoint["endpoint"]["original_index"],
  member_path_map=endpoint["endpoint"]["member_path_map"],actual_local_members=endpoint["actual_local_members"],
  canonical_source_index_bytes=pin(endpoint["index_raw"]),original_index_bytes=pin(endpoint["origin_raw"]),
  helper=dict(q["helper"]),physical_gate_controller=dict(q["physical_gate"]),pure_parser_reuse_controller=dict(q["parser_memo"]),complete_static_inputs=inventory,
  complete_current_physical_gate=physical_proof,complete_current_construction=construction_proof,
  complete_current_physical_transfer=physical_transfer,
  counts=dict(K["counts"]),all14_limits=dict(endpoint["index"]["limits"]),unit_function_instances=4498,
  original_e09_construction_reexecuted=True,all110_current_members_complete=True,
  whole_current_semantic_inverse=True,owner_baseline_functions=4456,owner_function_rows=147,owner_helper_rows=14,
  ordinary_current_functions=4437,all_content_reads_injected=True,all_content_writes_injected=True,
  model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None,
  canonical_index_unmodified=True,matching_inspection_lineage=endpoint["matching_inspection_lineage"])
 report=put(Path(out)/"CURRENT_STATIC_VERIFICATION.json",enc(fact))
 return dict(canonical_index=endpoint["index"],original_index=endpoint["origin"],source_index=endpoint["endpoint"]["source_index"],
  origin_index=endpoint["endpoint"]["original_index"],fact=fact,report=report)

"""Lossless canonical JSON transport; every decoded mutable occurrence is fresh."""

def ci147_transfer_pin_valid(row):
 need(type(row)is dict and set(row)=={'bytes','sha256'}and type(row['bytes'])is int and row['bytes']>0
  and type(row['sha256'])is str and len(row['sha256'])==64 and all(c in '0123456789abcdef'for c in row['sha256']),
  'exact complete canonical JSON identity')

def ci147_transfer_scalar(kind,value):
 types_={'str':str,'int':int,'float':float,'bool':bool,'NoneType':type(None)}
 need(kind in types_ and type(value)is types_[kind],'exact JSON scalar type without integer or boolean coercion')
 if kind=='float':need(-float('inf')<value<float('inf'),'finite JSON float')
 return(kind,value.hex()if kind=='float'else value)

def ci147_transfer_graph(value,whole):
 ci147_transfer_pin_valid(whole);table={};nodes=[];active=set()
 def visit(v):
  t=type(v)
  if t in(dict,list):
   need(id(v)not in active,'source JSON containers are acyclic');active.add(id(v))
   if t is dict:
    need(all(type(k)is str for k in v),'JSON object keys are strings')
    payload=[[k,visit(v[k])]for k in sorted(v)];key=('dict',tuple((k,i)for k,i in payload))
   else:payload=[visit(x)for x in v];key=('list',tuple(payload))
   active.remove(id(v));kind=key[0]
  else:
   kind=t.__name__;key=ci147_transfer_scalar(kind,v);payload=v
  if key in table:return table[key]
  i=len(nodes);table[key]=i;nodes.append([kind,payload]);return i
 root=visit(value)
 return dict(schema='heptatorch.complete-json-value-dag.v1',nodes=nodes,root=root,whole=dict(whole))

def ci147_transfer_validate(graph,whole):
 ci147_transfer_pin_valid(whole)
 need(type(graph)is dict and set(graph)=={'schema','nodes','root','whole'}
  and graph['schema']=='heptatorch.complete-json-value-dag.v1'and graph['whole']==whole,
  'exact lossless transfer schema and original whole JSON identity')
 nodes=graph['nodes'];root=graph['root']
 need(type(nodes)is list and nodes and type(root)is int and root==len(nodes)-1,'canonical final root and nonempty node table')
 signatures=set();sizes=[];lines=[];containers=[];references=[];depths=[]
 def quoted(v):return json.dumps(v,ensure_ascii=True,allow_nan=False).encode()
 for i,node in enumerate(nodes):
  need(type(node)is list and len(node)==2 and type(node[0])is str,'exact node pair')
  kind,payload=node
  if kind=='dict':
   need(type(payload)is list and all(type(p)is list and len(p)==2 and type(p[0])is str for p in payload),'exact object node pairs')
   keys=[p[0]for p in payload]
   need(keys==sorted(keys)and len(set(keys))==len(keys),'unique canonically ordered object keys')
   refs=[p[1]for p in payload];signature=(kind,tuple((k,j)for k,j in payload))
  elif kind=='list':
   need(type(payload)is list,'ordered array node payload');refs=payload;signature=(kind,tuple(payload))
  else:
   signature=ci147_transfer_scalar(kind,payload);refs=[]
  need(all(type(j)is int and 0<=j<i for j in refs),'strict backward references reject cycles, boolean, forward, negative and out-of-range nodes')
  need(signature not in signatures,'every equal structural node is interned exactly once');signatures.add(signature)
  if kind in('dict','list'):
   m=len(refs);size=2 if not m else 2+4*m+sum(sizes[j]+2*lines[j]for j in refs)
   if kind=='dict'and m:size+=sum(len(quoted(k))+2 for k in keys)
   line=0 if not m else m+1+sum(lines[j]for j in refs)
   count=1+sum(containers[j]for j in refs);depth=1+max((depths[j]for j in refs),default=0)
  else:size=len(quoted(payload));line=0;count=0;depth=0
  need(size<whole['bytes']and line<whole['bytes']and count<=whole['bytes']//2,'each expanded subtree fits the exact original whole record before allocation')
  sizes.append(size);lines.append(line);containers.append(count);references.append(refs);depths.append(depth)
 need(sizes[root]+1==whole['bytes'],'exact expanded canonical byte count including final newline')
 seen=set();order=[]
 def visit(i):
  if i in seen:return
  seen.add(i)
  for j in references[i]:visit(j)
  order.append(i)
 visit(root)
 need(order==list(range(len(nodes))),'all nodes reachable in canonical first-encounter postorder')
 return dict(node_count=len(nodes),canonical_bytes=sizes[root]+1,independent_mutable_containers=containers[root],maximum_depth=depths[root])

def ci147_transfer_text(graph):
 nodes=graph['nodes']
 def emit(i,depth):
  kind,payload=nodes[i]
  if kind not in('dict','list'):
   yield json.dumps(payload,ensure_ascii=True,allow_nan=False);return
  left,right=('{','}')if kind=='dict'else('[',']')
  if not payload:yield left+right;return
  yield left+'\n'
  for at,p in enumerate(payload):
   yield '  '*(depth+1)
   if kind=='dict':
    key,child=p;yield json.dumps(key,ensure_ascii=True,allow_nan=False)+': '
   else:child=p
   yield from emit(child,depth+1)
   yield ',\n'if at+1<len(payload)else'\n'
  yield '  '*depth+right
 yield from emit(graph['root'],0)
 yield '\n'

def ci147_transfer_canonical_pin(graph,whole):
 h=hashlib.sha256();total=0
 for text in ci147_transfer_text(graph):
  b=text.encode();total+=len(b);need(total<=whole['bytes'],'canonical inverse never exceeds exact original byte count');h.update(b)
 result=dict(bytes=total,sha256=h.hexdigest());need(result==whole,'entire canonical transfer inverse matches original bytes and SHA256');return result

def ci147_transfer_fresh_value(graph):
 nodes=graph['nodes']
 def fresh(i):
  kind,payload=nodes[i]
  if kind=='dict':return {k:fresh(j)for k,j in payload}
  if kind=='list':return [fresh(j)for j in payload]
  return payload
 return fresh(graph['root'])

def ci147_pack_complete_physical_transfer(put,path,value,whole):
 graph=ci147_transfer_graph(value,whole)
 ci147_transfer_validate(graph,whole);ci147_transfer_canonical_pin(graph,whole)
 raw=enc(graph);need(len(raw)<=134217728,'lossless transport remains within original single packed record bound');del raw
 return pack(put,path,graph)

def ci147_read_complete_physical_transfer(read,original,graph):
 need(type(original)is dict and set(original)=={'compressed','decoded'},'original complete physical proof envelope retained')
 whole=original['decoded'];ci147_transfer_validate(graph,whole)
 row=original['compressed'];raw=read(row['path'],row)
 need(pin(raw)=={k:row[k]for k in('bytes','sha256')},'every original compressed proof byte read independently')
 z=zlib.decompressobj();observed=hashlib.sha256();observed_bytes=0
 def decoded_parts():
  nonlocal observed_bytes
  for offset in range(0,len(raw),65536):
   pending=raw[offset:offset+65536]
   while pending:
    b=z.decompress(pending,65536);pending=z.unconsumed_tail
    need(not z.unused_data,'one original zlib stream with no concatenation or trailing bytes')
    if b:
     observed_bytes+=len(b);need(observed_bytes<=whole['bytes'],'original stream within exact declared complete byte count');observed.update(b);yield b
  while True:
   b=z.decompress(b'',65536)
   if not b:break
   observed_bytes+=len(b);need(observed_bytes<=whole['bytes'],'all remaining original stream bytes bounded');observed.update(b);yield b
  need(z.eof and not z.unused_data and not z.unconsumed_tail
   and dict(bytes=observed_bytes,sha256=observed.hexdigest())==whole,'complete original single-stream inverse and whole decoded pin')
 parts=iter(decoded_parts());current=b'';offset=0;canonical=hashlib.sha256();canonical_bytes=0
 for text in ci147_transfer_text(graph):
  b=text.encode();canonical.update(b);canonical_bytes+=len(b);need(canonical_bytes<=whole['bytes'],'complete transfer inverse bounded by exact original')
  at=0
  while at<len(b):
   if offset==len(current):current=next(parts,b'');offset=0
   need(current,'complete original stream does not end before canonical inverse')
   take=min(len(b)-at,len(current)-offset)
   need(b[at:at+take]==current[offset:offset+take],'every original decoded byte equals full canonical transfer inverse')
   at+=take;offset+=take
 need(offset==len(current)and next(parts,None)is None,'both complete original and canonical streams end together')
 need(dict(bytes=canonical_bytes,sha256=canonical.hexdigest())==whole,'whole canonical inverse identity independently verified')
 del raw,parts,current,z
 return ci147_transfer_fresh_value(graph)
