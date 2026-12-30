"""Pure, exact physical source binding for the two-function smallint candidate.

The complete original parser is executed.  This module neither executes a
semantic model nor grants SOURCE, native, or full-PyTorch qualification.
"""
import hashlib,json,types

PARSER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
ROOT="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
CURRENT_ROOT=ROOT+"/r54-smallint-classify-source-v1"
PRIOR_ROOT=ROOT+"/r54-c8fd-canonical16-source-v2"
RUNTIME="tools/current_runtime/source/runtime.hepta"
MANIFEST="tools/current_runtime/source/manifest.json"
CHANGED=("rankn_typed_classify_common_tensor","rankn_typed_classify_layout")
PRIOR_RUNTIME={"bytes":15712633,"sha256":"8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395"}
CURRENT_RUNTIME={"bytes":15713879,"sha256":"ecd27caeb78ff2d87198bbc2a28cb4e9c0cb7e0a2e8953ca56624b4b7d3cebb3"}
METADATA={
 "SOURCE_INDEX.json":{"bytes":41581,"sha256":"31e41f6403b4076b6e5e92e569491c752b775bbc956811169fcd3ccf9cd98313"},
 "ORIGIN_SOURCE_INDEX.json":{"bytes":41584,"sha256":"69ad00da8164295449b10c6d1b3215b4e6ae2e3540474a2a9b40c96ec64c64ab"},
 "MEMBER_PATH_MAP.json":{"bytes":89542,"sha256":"3f30d586a52f9e082f88811d23c7d7cff13e5767a9b591ad0757aea3333ea86f"},
 "COMPOSITION_INDEX.json":{"bytes":20715,"sha256":"babe9c813d71a1b881139d21f35cef39872f447ce6cf5574a320fbc1b318f849"},
 "COMPLETE110_SOURCE_RELATION.json":{"bytes":155354,"sha256":"d92dff4fa98f8d5e7551dea725f8388bd7b79f8bb5d43a51700d11ceedd5bbf6"},
 "PATCH_WITH_WHOLE_INVERSES.json":{"bytes":125895,"sha256":"e6cad416853dfa81e2176d9974164cb44821c0365693974d039d4114f8fa7d65"},
 "REPORT.json":{"bytes":434840,"sha256":"93eaede0516ab80fb4d2c4bed3633eafe739a987c0753466894e29fe591ebb38"}}
PRIOR_INDEX={"path":PRIOR_ROOT+"/CANONICAL_SOURCE_INDEX.json","bytes":41463,"sha256":"e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672"}

def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):
 need(type(raw)is bytes,"whole immutable byte input")
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def row(name):return dict(path=CURRENT_ROOT+"/"+name,**METADATA[name])
def unique(pairs):
 out={}
 for k,v in pairs:
  need(k not in out,"no duplicate JSON key");out[k]=v
 return out
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def load_parser(raw):
 need(pin(raw)==PARSER,"complete original 18797 parser")
 m=types.ModuleType("_smallint_complete_original_parser")
 m.__file__="/source-bound-smallint/tools/current_runtime/ORIGINAL_BUILD.py"
 exec(compile(raw,m.__file__,"exec"),m.__dict__)
 return m
def flatten(groups):
 need(type(groups)is dict and set(groups)=={g for g,_,_ in GROUPS},"three complete source roles")
 flat={}
 for group,directory,count in GROUPS:
  need(type(groups[group])is dict and len(groups[group])==count,"whole original role population "+group)
  for name,raw in groups[group].items():
   need(type(name)is str and name and not name.startswith("/")and all(x not in("",".","..")for x in name.split("/")),"canonical member name")
   need(type(raw)is bytes,"whole physical member bytes")
   flat[directory+"/"+name]=raw
 need(len(flat)==110,"all110 unique members")
 return flat
def closure(parsed,roots):
 pending=list(roots);seen=set()
 while pending:
  n=pending.pop()
  if n in seen:continue
  need(n in parsed["definitions"]and n in parsed["calls"]and n in parsed["signatures"],"all complete closure definitions: "+n)
  seen.add(n)
  targets=parsed["calls"][n]
  need(targets<=parsed["definitions"].keys(),"no external or missing closure target: "+n)
  pending.extend(targets-seen)
 return sorted(seen)
def graph_rows(parsed,names):
 return {n:dict(body=pin(parsed["definitions"][n]),header_utf8=parsed["definitions"][n].splitlines()[0].decode("ascii"),calls=sorted(parsed["calls"][n]))for n in names}

def bind(parser_raw,prior_groups,current_groups,metadata):
 """Bind actual before/current bytes to the separately fixed materialization.

 The caller must supply all110 members on both sides and all seven metadata
 byte strings.  No path callback, file write, model call, or qualification is
 hidden in this function.
 """
 need(type(metadata)is dict and set(metadata)==set(METADATA),"complete exact seven source metadata inputs")
 docs={}
 for name,expected in METADATA.items():
  need(pin(metadata[name])==expected,"fixed complete metadata: "+name)
  docs[name]=parse(metadata[name])
 source=docs["SOURCE_INDEX.json"];origin=docs["ORIGIN_SOURCE_INDEX.json"]
 mapping=docs["MEMBER_PATH_MAP.json"];composition=docs["COMPOSITION_INDEX.json"]
 derivation=docs["COMPLETE110_SOURCE_RELATION.json"];patch=docs["PATCH_WITH_WHOLE_INVERSES.json"];report=docs["REPORT.json"]
 need(source["schema"]=="r54.smallint-classify.complete110-input.v1"and origin["schema"]=="r54.smallint-classify.complete110-origin.v1","actual smallint index schemas")
 need(mapping["schema"]=="r54.smallint-classify.complete110-member-relation.v1","actual smallint member relation schema")
 need(source["original_index"]==row("ORIGIN_SOURCE_INDEX.json")and source["parent_index"]==origin["original_index"]==origin["parent_index"]==PRIOR_INDEX,"full smallint lineage to exact prior c8fd index")
 need(source["limits"]==origin["limits"]==composition["limits"]==derivation["original_limits"],"all original14 limits retained")
 need(len(source["limits"])==14,"original fourteen limits")
 counts=dict(functions=4470,blocks=44363,instructions=211358,unit_count=64,external_calls=26480)
 for value in(source,origin):
  need(all(value[k]==v for k,v in counts.items()),"current complete smallint shape")
  need(value["qualification"]is None and value["actual_native"]is None and value["full_SOURCE_admission"]is None,"unqualified actual source metadata")
  need(value["composition"]==row("COMPLETE110_SOURCE_RELATION.json"),"complete actual index composition relation row")
 need(mapping["source_index"]==row("SOURCE_INDEX.json")and mapping["origin_index"]==row("ORIGIN_SOURCE_INDEX.json")and mapping["original_source_index"]==PRIOR_INDEX,"explicit map endpoints")
 need(mapping["whole_derivation"]==composition["source_relation"]==row("COMPLETE110_SOURCE_RELATION.json")and derivation["patch"]==row("PATCH_WITH_WHOLE_INVERSES.json"),"all source/patch cross references")
 need(mapping["normalization_preserves_all110_member_bytes"]is False and mapping["full_SOURCE_admission"]is None and mapping["actual_native"]is None,"four actual edits are not byte-preserving normalization")
 need(report["status"]=="PASS_COMPLETE110_SOURCE_PREPARATION_ONLY"and report["full_SOURCE_admission"]is None and report["models_executed"]is False and report["source_compiler_linker_native_executed"]is False,"actual preparation scope only")
 for key,name in(("source_index","SOURCE_INDEX.json"),("origin_index","ORIGIN_SOURCE_INDEX.json"),("member_path_map","MEMBER_PATH_MAP.json"),("composition_index","COMPOSITION_INDEX.json"),("derivation","COMPLETE110_SOURCE_RELATION.json")):
  need(report[key]==row(name),"complete actual report row: "+key)
 before=flatten(prior_groups);after=flatten(current_groups)
 need(set(before)==set(after)==set(patch["all110_before"])==set(patch["all110_after"]),"no missing or added source member")
 need(len(mapping["members"])==110 and mapping["members"]==derivation["members"],"same complete110 actual member records")
 members={};whole_rows=[]
 for r in mapping["members"]:
  key=(r["group"],r["name"]);need(key not in members,"one member relation row");members[key]=r
 for group,directory,count in GROUPS:
  need(source[group]==origin[group]and len(source[group])==count and set(source[group])==set(prior_groups[group])==set(current_groups[group]),"all exact index members: "+group)
  for name,indexrow in source[group].items():
   k=directory+"/"+name;r=members[(group,name)]
   need(r["after"]==indexrow and r["after"]["path"]==CURRENT_ROOT+"/candidate/"+k and r["before"]["path"]==PRIOR_ROOT+"/candidate/"+k,"every fixed current and prior physical path")
   need(pin(before[k])==ident(r["before"])==patch["all110_before"][k]and pin(after[k])==ident(r["after"])==patch["all110_after"][k],"whole before/current physical bytes: "+k)
   need(r["byte_equal"]is(before[k]==after[k]),"actual member byte equality: "+k)
   whole_rows.append(dict(group=group,name=name,before=r["before"],after=r["after"],byte_equal=r["byte_equal"]))
 changed=sorted(k for k in before if before[k]!=after[k])
 need(changed==sorted(patch["changed_files"])and len(changed)==4,"exact four changed source files")
 need(mapping["changed_members"]==4 and mapping["unchanged_members"]==106,"exact actual four/106 source relation")
 work=dict(before);steps=[]
 for e in patch["whole_file_edits"]:
  k=e["path"];raw=work[k];a=e["before_utf8"].encode();b=e["after_utf8"].encode();at=e["offset"]
  need(pin(raw)==e["whole_before"]and raw[at:at+len(a)]==a and raw.count(a)==1,"complete fixed-offset source edit preimage")
  new=raw[:at]+b+raw[at+len(a):]
  need(pin(new)==e["whole_after"]and new[at:at+len(b)]==b and new[:at]+a+new[at+len(b):]==raw,"whole source edit forward and inverse")
  work[k]=new;steps.append(dict(path=k,offset=at,before=pin(raw),after=pin(new),removed=pin(a),inserted=pin(b)))
 mk="source82/"+MANIFEST
 need(work[mk]==patch["manifest_before_utf8"].encode(),"entire original manifest")
 work[mk]=patch["manifest_after_utf8"].encode()
 need(work==after,"complete110 forward reconstruction")
 back=dict(after);back[mk]=patch["manifest_before_utf8"].encode()
 for e in reversed(patch["whole_file_edits"]):
  k=e["path"];raw=back[k];a=e["before_utf8"].encode();b=e["after_utf8"].encode();at=e["offset"]
  need(pin(raw)==e["whole_after"]and raw[at:at+len(b)]==b,"complete reverse source edit preimage")
  back[k]=raw[:at]+a+raw[at+len(b):];need(pin(back[k])==e["whole_before"],"complete reverse source stage")
 need(back==before,"complete110 inverse reconstruction")
 prior_raw=prior_groups["source82"][RUNTIME];current_raw=current_groups["source82"][RUNTIME]
 need(pin(prior_raw)==PRIOR_RUNTIME and pin(current_raw)==CURRENT_RUNTIME,"actual prior/current complete runtimes")
 M=load_parser(parser_raw);P=M.parse_source(prior_raw);C=M.parse_source(current_raw)
 need((P["functions"],P["blocks"],P["instructions"])==(4470,44361,211340),"complete original runtime parse shape")
 need((C["functions"],C["blocks"],C["instructions"])==(4470,44363,211358),"complete current runtime parse shape")
 need(set(P["definitions"])==set(C["definitions"])and P["signatures"]==C["signatures"],"all4470 names and complete ABIs unchanged")
 body_changes=sorted(n for n in P["definitions"]if P["definitions"][n]!=C["definitions"][n])
 need(body_changes==list(CHANGED)==sorted(patch["functions"]),"only the two complete declared classifier bodies change")
 function_rows=[]
 for n,e in patch["functions"].items():
  a=e["before_utf8"].encode();b=e["after_utf8"].encode()
  need(P["definitions"][n]==a and C["definitions"][n]==b and pin(a)==e["before"]and pin(b)==e["after"],"full parsed classifier endpoints: "+n)
  function_rows.append(dict(name=n,before=e["before"],after=e["after"],before_utf8=e["before_utf8"],after_utf8=e["after_utf8"],before_calls=sorted(P["calls"][n]),after_calls=sorted(C["calls"][n])))
 unchanged_calls=all(P["calls"][n]==C["calls"][n]for n in P["definitions"]if n not in CHANGED)
 need(unchanged_calls,"all other4468 direct call sets unchanged")
 need(P["definitions"]["rankn_mixed_compare_admit"]==C["definitions"]["rankn_mixed_compare_admit"],"shared mixed comparison helper unmodified")
 unit_rows=[]
 for unit in("scan3920v1_07","scan3920v1_08"):
  name="tools/current_runtime/source/units/"+unit+".hepta"
  a=M.parse_source(prior_groups["source82"][name],unit=True);b=M.parse_source(current_groups["source82"][name],unit=True)
  need(a["signatures"]==b["signatures"]and a["imports"]==b["imports"]and a["exports"]==b["exports"],"both changed unit declarations/imports/ordered exports retained")
  unit_rows.append(dict(unit=unit,signatures=len(a["signatures"]),exports=len(a["exports"]),imports=len(a["imports"]),all_complete_signatures_imports_and_ordered_exports_equal=True))
 proof=dict(schema="r54.smallint.source-physical-binding.v1",scope="PURE_COMPLETE_SOURCE_BINDING_ONLY",metadata={n:row(n)for n in METADATA},
  original_parser=PARSER,all110_members=whole_rows,changed_paths=changed,whole_source_steps=steps,
  all110_complete_forward_and_inverse=True,current_counts=counts,prior_counts=dict(functions=4470,blocks=44361,instructions=211340),
  all4470_ABIs_equal=True,changed_functions=function_rows,unchanged_function_count=4468,all_other_callsets_equal=True,
  changed_unit_complete_declarations=unit_rows,other62_unit_bytes_equal=True,all28_client_bytes_equal=True,
  original14_limits=source["limits"],source_resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),
  full_SOURCE_admission=None,models_executed=False,compiler_executed=False,native_executed=False)
 return dict(parser=M,prior_parsed=P,current_parsed=C,source=source,origin=origin,mapping=mapping,proof=proof)


COPY_ROOT='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-source-v2'
COPY_RUNTIME={'bytes': 15711275, 'sha256': '1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755'}
COPY_CHANGED=('hardswish_inplace_phase64_r46_v1', 'rankn_to_copy_command')
COPY_ROOTS=('native_f32_graph_external_owner_r46_v1', 'native_f32_owned_graph_query_r46_v1', 'gradient_get_public')
COPY_METADATA={'SOURCE_INDEX.json': {'bytes': 42021, 'sha256': '7fc1f38b964238bdfdf67ee0037d7f1a57afa6825303fc7050dbbf1259924c9f'}, 'ORIGIN_SOURCE_INDEX.json': {'bytes': 42011, 'sha256': 'd0250c4c5a875dfb2d1a589fa8fac6127f8e8448d1cc64a30f3397cca20b23de'}, 'MEMBER_PATH_MAP.json': {'bytes': 90104, 'sha256': 'ccefe1e528999b886d77512c363c3794b9c27d57ff11ab3fed40b4d2248ab5a0'}, 'COMPOSITION_INDEX.json': {'bytes': 20719, 'sha256': '7bf71a71aa30d82d1ecc296f27daf1c2e5c5ef47c6803e5d3e5a229c9b44ba24'}, 'COMPLETE110_SOURCE_RELATION.json': {'bytes': 161468, 'sha256': '88bac59d055114048d6e0fc1653051fce46eae93e9dcf167a39b6777bf8a18db'}, 'PATCH_WITH_WHOLE_INVERSES.json': {'bytes': 140427, 'sha256': 'fbc602033d3a70e98d7084c856de678ac72ccbc05db306ae6ad9d771362c5e50'}, 'REPORT.json': {'bytes': 439825, 'sha256': '1c79f3489c58dc971e42189412782ccb08ae9319ca682a714f1d63df71dd8ea5'}}


# Copy/phase64 binding is additive; the original13335-byte binder stays intact.
def copy_row(name):return dict(path=COPY_ROOT+'/'+name,**COPY_METADATA[name])

def bind_copy_phase64(parser_raw,previous_groups,current_groups,previous_index_raw,metadata):
 need(type(metadata)is dict and set(metadata)==set(COPY_METADATA),'all seven exact copy-phase64 metadata inputs')
 need(pin(previous_index_raw)==METADATA['SOURCE_INDEX.json'],'entire original smallint source index')
 docs={}
 for name,wanted in COPY_METADATA.items():
  need(pin(metadata[name])==wanted,'entire actual copy-phase64 metadata '+name);docs[name]=parse(metadata[name])
 I=docs['SOURCE_INDEX.json'];O=docs['ORIGIN_SOURCE_INDEX.json'];P=parse(previous_index_raw)
 mapping=docs['MEMBER_PATH_MAP.json'];composition=docs['COMPOSITION_INDEX.json'];D=docs['COMPLETE110_SOURCE_RELATION.json'];patch=docs['PATCH_WITH_WHOLE_INVERSES.json'];R=docs['REPORT.json']
 need(I['schema']=='r54.copy-entry-phase64.complete110-input.v1'and O['schema']=='r54.copy-entry-phase64.complete110-origin.v1','exact actual index schemas')
 need(mapping['schema']=='r54.copy-entry-phase64.complete110-member-relation.v1'and D['schema']=='r54.copy-entry-phase64.complete110-source-relation.v1','exact current complete member schemas')
 need(I['original_index']==copy_row('ORIGIN_SOURCE_INDEX.json')and I['parent_index']==O['original_index']==O['parent_index']==row('SOURCE_INDEX.json'),'explicit entire prior and current endpoint lineage')
 need(I['composition']==O['composition']==mapping['whole_derivation']==composition['source_relation']==copy_row('COMPLETE110_SOURCE_RELATION.json'),'all complete source relation references')
 need(mapping['source_index']==copy_row('SOURCE_INDEX.json')and mapping['origin_index']==copy_row('ORIGIN_SOURCE_INDEX.json')and mapping['original_source_index']==row('SOURCE_INDEX.json'),'exact full map endpoints')
 need(mapping['original_origin_index']==row('ORIGIN_SOURCE_INDEX.json')and mapping['original_member_map']==row('MEMBER_PATH_MAP.json'),'exact complete previous source metadata')
 need(D['original_endpoint']==dict(source_index=row('SOURCE_INDEX.json'),origin_index=row('ORIGIN_SOURCE_INDEX.json'),member_map=row('MEMBER_PATH_MAP.json')),'complete original three-row endpoint')
 need(D['patch']==copy_row('PATCH_WITH_WHOLE_INVERSES.json'),'entire source patch reference')
 need(I['limits']==O['limits']==P['limits']==composition['limits']==D['original_limits']and len(I['limits'])==14,'all original fourteen limits preserved')
 counts=dict(functions=4470,blocks=44359,instructions=211317,unit_count=64,external_calls=26477)
 for x in(I,O):
  need(all(x[k]==v for k,v in counts.items()),'every actual current source count')
  need(x['qualification']is None and x['actual_native']is None and x['full_SOURCE_admission']is None,'source metadata itself remains unqualified')
 need(mapping['candidate']==COPY_ROOT+'/candidate'and mapping['normalization_preserves_all110_member_bytes']is False,'exact current candidate and nontrivial whole-source transformation')
 need(mapping['changed_members']==R['changed_members']==6 and mapping['unchanged_members']==R['unchanged_members']==104,'all six changed and104 unchanged members')
 need(R['status']=='PASS_COMPLETE110_SOURCE_PREPARATION_ONLY'and R['models_executed']is False and R['source_compiler_linker_native_executed']is False and R['full_SOURCE_admission']is None,'actual source preparation is not model qualification')
 need(R['original64_gate_executed']is True and R['original_limits']==I['limits'],'actual full original source preparation gate and limits')
 for key,name in(('source_index','SOURCE_INDEX.json'),('origin_index','ORIGIN_SOURCE_INDEX.json'),('member_path_map','MEMBER_PATH_MAP.json'),('composition_index','COMPOSITION_INDEX.json'),('derivation','COMPLETE110_SOURCE_RELATION.json')):need(R[key]==copy_row(name),'actual whole preparation output '+key)
 before=flatten(previous_groups);after=flatten(current_groups)
 need(set(before)==set(after)==set(patch['all110_before'])==set(patch['all110_after']),'all110 fixed names and populations')
 need(mapping['members']==D['members']and len(mapping['members'])==110,'entire110 member relation equality')
 members={};whole_rows=[]
 for r in mapping['members']:
  key=(r['group'],r['name']);need(key not in members,'unique complete member row');members[key]=r
 for group,directory,count in GROUPS:
  need(I[group]==O[group]and set(I[group])==set(P[group])==set(previous_groups[group])==set(current_groups[group])and len(I[group])==count,'all original role members')
  for name,indexrow in I[group].items():
   key=directory+'/'+name;r=members[(group,name)]
   need(r['before']==P[group][name]and r['after']==indexrow,'entire before and current index rows')
   need(r['before']['path']==CURRENT_ROOT+'/candidate/'+key and r['after']['path']==COPY_ROOT+'/candidate/'+key,'every exact physical member path')
   need(pin(before[key])==ident(r['before'])==patch['all110_before'][key]and pin(after[key])==ident(r['after'])==patch['all110_after'][key],'every full member pin')
   need(r['byte_equal']is(before[key]==after[key]),'entire member equality truth')
   whole_rows.append(r)
 changed=sorted(k for k in before if before[k]!=after[k]);need(changed==sorted(patch['changed_files'])and len(changed)==6,'exact six full member changes')
 for key,value in patch['changed_files'].items():need(value==dict(before=pin(before[key]),after=pin(after[key])),'all six changed member endpoints')
 work=dict(before);steps=[]
 for e in patch['whole_file_edits']:
  k=e['path'];raw=work[k];a=e['before_utf8'].encode();b=e['after_utf8'].encode();at=e['offset']
  need(pin(raw)==e['whole_before']and raw.count(a)==1 and raw[at:at+len(a)]==a,'whole exact source-edit preimage')
  new=raw[:at]+b+raw[at+len(a):];need(pin(new)==e['whole_after']and new[:at]+a+new[at+len(b):]==raw,'entire source-edit forward and inverse')
  work[k]=new;steps.append(dict(path=k,offset=at,before=pin(raw),after=pin(new)))
 need(steps==D['complete_whole_source_edits'],'every complete current materialization edit')
 manifest_key='source82/'+MANIFEST
 need(work[manifest_key]==patch['manifest_before_utf8'].encode(),'entire previous manifest')
 work[manifest_key]=patch['manifest_after_utf8'].encode();need(work==after,'entire110 source forward reconstruction')
 back=dict(after);back[manifest_key]=patch['manifest_before_utf8'].encode()
 for e in reversed(patch['whole_file_edits']):
  k=e['path'];raw=back[k];a=e['before_utf8'].encode();b=e['after_utf8'].encode();at=e['offset']
  need(pin(raw)==e['whole_after']and raw[at:at+len(b)]==b,'entire reverse source-edit preimage')
  back[k]=raw[:at]+a+raw[at+len(b):];need(pin(back[k])==e['whole_before'],'every complete inverse stage')
 need(back==before,'all110 source inverse reconstruction')
 M=load_parser(parser_raw);need(M.LIMITS==I['limits'],'the complete original parser14 limits')
 prior_raw=previous_groups['source82'][RUNTIME];current_raw=current_groups['source82'][RUNTIME]
 need(pin(prior_raw)==CURRENT_RUNTIME and pin(current_raw)==COPY_RUNTIME,'both exact runtime byte strings')
 PP=M.parse_source(prior_raw);CC=M.parse_source(current_raw)
 need(PP['signatures']==CC['signatures']and set(PP['definitions'])==set(CC['definitions']),'all4470 complete names and ABIs')
 need((PP['functions'],PP['blocks'],PP['instructions'])==(4470,44363,211358)and(CC['functions'],CC['blocks'],CC['instructions'])==(4470,44359,211317),'both actual full runtime parse counts')
 changes=sorted(n for n in PP['definitions']if PP['definitions'][n]!=CC['definitions'][n])
 need(changes==list(COPY_CHANGED)==D['actual_changed_functions']==sorted(patch['functions']),'exact copy-command and phase64 whole-body changes')
 for name,e in patch['functions'].items():need(PP['definitions'][name]==e['before_utf8'].encode()and CC['definitions'][name]==e['after_utf8'].encode(),'both complete declared function bodies')
 need(all(PP['calls'][n]==CC['calls'][n]for n in PP['definitions']if n not in COPY_CHANGED),'all other4468 complete direct call sets')
 def full_gate(groups,root):
  from pathlib import Path
  source_root=Path(root+'/candidate/source82/tools/current_runtime/source');reads=[]
  def read(path,expected):
   name='tools/current_runtime/source/'+path.relative_to(source_root).as_posix();raw=groups['source82'][name]
   need(pin(raw)['sha256']==expected,'original64 exact bound source read');reads.append(dict(name=name,whole=pin(raw)));return raw
  raw,units,summary=M.check_sources(parse(groups['source82'][MANIFEST]),source_root,read)
  need(len(units)==64 and len(reads)==65,'the complete original64 source parser population')
  return units,summary,reads
 old_units,old_summary,old_reads=full_gate(previous_groups,CURRENT_ROOT)
 new_units,new_summary,new_reads=full_gate(current_groups,COPY_ROOT)
 need(old_summary==D['original_summary']and new_summary==D['current_summary'],'both entire actual original64 gate summaries')
 signatures=[];external=[]
 for (old_entry,old_bytes,a),(new_entry,new_bytes,b)in zip(old_units,new_units):
  need(old_entry['name']==new_entry['name']and a['exports']==b['exports'],'all64 original unit order and ordered exports')
  need(set(a['signatures'])<=set(b['signatures'])and all(b['signatures'][n]==v for n,v in a['signatures'].items()),'all original complete unit signatures and effects')
  added=sorted(set(b['imports'])-set(a['imports']));need(added==(['native_parameterized_leaky_phase']if new_entry['name']=='hardswish_inplace_math_r46_v1'else[]),'only the one exact existing exported callee import')
  signatures.append(dict(name=new_entry['name'],before_signatures=len(a['signatures']),after_signatures=len(b['signatures']),exports=len(b['exports']),all_original_signatures_equal=True,ordered_exports_equal=True,added_imports=added))
 for units in(old_units,new_units):external.append(sum(sum(1 for target in M.CALL.findall(body)if target.decode()in u['imports'])for _,_,u in units for body in u['definitions'].values()))
 need(signatures==D['complete64_signature_relations']and dict(before=external[0],after=external[1])==D['complete64_external_call_occurrences']and external==[26480,26477],'all64 full declarations and every imported call occurrence')
 closures={}
 for name in COPY_ROOTS:
  old_names=closure(PP,[name]);new_names=closure(CC,[name]);need(old_names==new_names,'entire original model dependency population')
  old_rows=graph_rows(PP,old_names);new_rows=graph_rows(CC,new_names);need(old_rows==new_rows,'every full dependency body, header and callset')
  closures[name]=dict(count=len(old_names),previous=old_rows,current=new_rows,changed_intersection=sorted(set(old_names)&set(COPY_CHANGED)))
 proof=dict(schema='r54.copy-phase64.complete-physical-source-binding.v1',scope='SOURCE_BYTES_AND_ORIGINAL64_PARSE_ONLY',metadata={n:copy_row(n)for n in COPY_METADATA},previous_source_index=row('SOURCE_INDEX.json'),all110_members=whole_rows,changed_paths=changed,whole_source_steps=steps,all110_complete_forward_and_inverse=True,prior_runtime=CURRENT_RUNTIME,current_runtime=COPY_RUNTIME,previous_counts={k:PP[k]for k in('functions','blocks','instructions')},current_counts=counts,all4470_ABIs_equal=True,changed_functions=[dict(name=n,before=pin(PP['definitions'][n]),after=pin(CC['definitions'][n]),before_utf8=PP['definitions'][n].decode(),after_utf8=CC['definitions'][n].decode(),before_calls=sorted(PP['calls'][n]),after_calls=sorted(CC['calls'][n]))for n in COPY_CHANGED],unchanged_function_count=4468,all_other_callsets_equal=True,original64_summaries=dict(previous=old_summary,current=new_summary),original64_read_sequences=dict(previous=old_reads,current=new_reads),all64_complete_signature_relations=signatures,all_imported_call_occurrences=dict(previous=external[0],current=external[1]),three_complete_model_closures=closures,original14_limits=I['limits'],source_resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),full_SOURCE_admission=None,semantic_models_executed=False,compiler_linker_native_executed=False)
 return dict(parser=M,prior_parsed=PP,current_parsed=CC,source=I,origin=O,mapping=mapping,proof=proof)
