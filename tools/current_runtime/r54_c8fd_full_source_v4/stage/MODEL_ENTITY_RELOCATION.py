"""Explicit complete cross-host entity relation for the original 300 model inputs.
The original source entity and the destination entity are separately observed.
No source metadata is substituted for destination stat results.
"""
import copy,hashlib,json,os,stat
from pathlib import Path
INPUT_ROOT="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1"
SOURCE_FIELDS=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")
ACTUAL_FIELDS=SOURCE_FIELDS+("st_mode","st_nlink","st_uid","st_gid")
ORIGINAL_REPORT={"bytes":140633,"sha256":"5347dd349e2896bbd58e36fec03a3e2f6d26deae5496135d1985a54f9b7b3e49"}
ORIGINAL_PROGRAM={"bytes":11308,"sha256":"013f4378cda9fb2a6b0f763e3b344908fb5a7d79c74a4b756f2c165d102705f5"}
CONFIG_KEYS={"schema","origin_custody","copy_custody","aliases","original_program","current_program","original_report","original_file_count","original_bytes","resource","source_gate_kind","current_gate_kind","full_SOURCE_admission"}
COPY_KEYS={"schema","status","previous_aliases","current_aliases","original_source_custody","original_source_report","complete_file_count","original_file_count","all_original_alias_rows_preserved","all_inputs_unchanged","original300_count","rows","actual_destination_host","full_SOURCE_admission"}
ORIGIN_KEYS={"schema","status","source_work_root","previous_report","previous_report_utf8","original_model_contract","complete_old_aliases","complete_file_count","complete_bytes","all276_original_control_entities_equal","all110_modeled_paths_covered","all_source_entities_checked_before_and_after","all_source_bytes_checked_before_and_after","all_inputs_unchanged","rows","additional_aliases","transport","original_control_reads","original_entity_fields","actual_source_host","source_checks_are_actual_reads","AI_copy_checks_pending","full_SOURCE_admission"}
ROW_KEYS={"logical","actual","original_expected_entity","observed_source_entity","actual_entity","source_route"}
SOURCE_ROW_KEYS={"logical","original_expected_entity","observed_source_entity","route","donor"}
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):
 need(type(raw)is bytes,"complete bytes")
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(value):
 need(type(value)is dict and type(value.get("bytes"))is int and value["bytes"]>=0
  and type(value.get("sha256"))is str and len(value["sha256"])==64
  and all(x in"0123456789abcdef"for x in value["sha256"]),"complete exact byte identity")
 return {k:value[k]for k in("bytes","sha256")}
def path(value):
 need(isinstance(value,(str,os.PathLike)),"explicit path")
 text=os.fspath(value);p=Path(text)
 need(type(text)is str and p.is_absolute()and str(p)==text and not text.startswith("//")
  and "\0"not in text and ".."not in p.parts,"normalized absolute path")
 return p
def row(value):
 need(type(value)is dict and set(value)=={"path","bytes","sha256"},"complete pinned row with no unknown fields")
 return dict(path=str(path(value["path"])),**ident(value))
def entity(value,fields):
 need(type(value)is dict and set(value)==set(fields)
  and all(type(value[k])is int and value[k]>=0 for k in fields)
  and value["st_ino"]>0,"complete true integer entity fields")
 if fields==ACTUAL_FIELDS:
  need(stat.S_ISREG(value["st_mode"])and value["st_nlink"]==1,"single actual regular entity")
 return dict(value)
def observed(stat_result):return {k:getattr(stat_result,k)for k in ACTUAL_FIELDS}
def original_entity(value):return {k:value[k]for k in SOURCE_FIELDS}
def pairs(values):
 result={}
 for key,value in values:need(key not in result,"duplicate JSON field");result[key]=value
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def stable_read(value,expected):
 r=row(expected);p=path(value)
 need(str(p)==r["path"]and not any(x.is_symlink()for x in(p,*p.parents)),"known actual document and ordinary parents")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  before=observed(os.fstat(fd));entity(before,ACTUAL_FIELDS)
  with os.fdopen(fd,"rb",closefd=False)as f:raw=f.read()
  after=observed(os.fstat(fd));last=observed(p.stat())
  need(before==after==last,"complete stable destination document entity")
 finally:os.close(fd)
 need(pin(raw)==ident(r),"whole destination document bytes")
 return raw,before
class Relocation:
 def __init__(self,declaration):
  self.declaration=row(declaration);self.document_reads=[];self.calls=[];self.original_checks=[];self.bound=False
  def load(r):
   r=row(r);raw,e=stable_read(r["path"],r)
   self.document_reads.append(dict(row=r,entity=e))
   return raw
  self.configuration_raw=load(self.declaration);self.configuration=parse(self.configuration_raw);q=self.configuration
  need(type(q)is dict and set(q)==CONFIG_KEYS and q["schema"]=="r47.ai-source.complete-model-entity-relocation.v1","entire explicit migration configuration")
  need(q["original_program"]==ORIGINAL_PROGRAM and q["original_report"]==ORIGINAL_REPORT
   and q["original_file_count"]==300 and q["original_bytes"]==97308752,"complete original300 authority")
  need(q["resource"]==dict(cpu_seconds=30,address_space_bytes=2147483648,alarm_seconds=90)
   and q["source_gate_kind"]=="ORIGINAL_SAME_SOURCE_ENTITY"
   and q["current_gate_kind"]=="EXPLICIT_VERIFIED_CROSS_HOST_ENTITY_RELATION"
   and q["full_SOURCE_admission"]is None,"explicit unchanged-budget qualification boundary")
  ident(q["current_program"]);need(q["current_program"]!=ORIGINAL_PROGRAM,"explicit derived postcheck identity")
  origin_raw=load(q["origin_custody"]);copy_raw=load(q["copy_custody"]);alias_raw=load(q["aliases"])
  self.origin=parse(origin_raw);self.copies=parse(copy_raw);aliases=parse(alias_raw)
  origin,copies=self.origin,self.copies
  need(type(origin)is dict and set(origin)==ORIGIN_KEYS
   and origin["schema"]=="r47.ai-source.original300-source-entity-custody.v1"
   and origin["status"]=="PASS_ALL300_ORIGINAL_SOURCE_ENTITIES_AND_BYTES","entire actual original source custody")
  need(origin["complete_file_count"]==300 and origin["complete_bytes"]==97308752
   and origin["original_entity_fields"]==list(SOURCE_FIELDS)
   and origin["AI_copy_checks_pending"]is True and origin["full_SOURCE_admission"]is None,"source-only qualification remains source-only")
  for k in("all276_original_control_entities_equal","all110_modeled_paths_covered","all_source_entities_checked_before_and_after","all_source_bytes_checked_before_and_after","all_inputs_unchanged","source_checks_are_actual_reads"):
   need(origin[k]is True,"actual full source evidence "+k)
  self.previous_raw=origin["previous_report_utf8"].encode()
  need(pin(self.previous_raw)==ORIGINAL_REPORT==ident(origin["previous_report"]),"entire untouched original result")
  self.previous=parse(self.previous_raw)
  need(self.previous["status"]=="PASS_PHYSICAL_SEVEN_AND_EXACT32_PROJECTED_FP8_MODELS","actual original complete result")
  population=self.previous["all_inputs"]
  need(type(population)is dict and len(population)==300
   and sum(ident(v)["bytes"]for v in population.values())==97308752,"all original inputs, no population reduction")
  need(type(copies)is dict and set(copies)==COPY_KEYS
   and copies["schema"]=="r47.ai-source.complete-model300-copy-entity-custody.v1"
   and copies["status"]=="PASS_ALL1046_BYTES_AND300_ENTITY_RELOCATIONS_ONLY","entire actual destination custody")
  need(copies["original_source_custody"]==q["origin_custody"]
   and copies["current_aliases"]==q["aliases"]
   and copies["previous_aliases"]==origin["complete_old_aliases"]
   and copies["original_source_report"]==origin["previous_report"]
   and copies["complete_file_count"]==1046 and copies["original_file_count"]==857
   and copies["original300_count"]==300 and copies["all_original_alias_rows_preserved"]is True
   and copies["all_inputs_unchanged"]is True and copies["full_SOURCE_admission"]is None,"same complete source/destination evidence graph")
  need(type(aliases)is dict and aliases["schema"]=="r47.ai-source.complete-original300-input-aliases.v2"
   and len(aliases["aliases"])==1046 and aliases["full_SOURCE_admission"]is None,"actual complete1046 map")
  alias_map={};actual_set=set()
  for a in aliases["aliases"]:
   need(type(a)is dict and set(a)=={"logical","actual","complete_bytes_equal","evidence"}
    and a["complete_bytes_equal"]is True,"complete byte-identical alias evidence")
   logical,actual=row(a["logical"]),row(a["actual"])
   need(ident(logical)==ident(actual)and logical["path"]not in alias_map
    and actual["path"]not in actual_set and actual["path"]==INPUT_ROOT+"/logical"+logical["path"],
    "unique complete one-to-one alias relation at its declared actual hierarchy")
   alias_map[logical["path"]]=a;actual_set.add(actual["path"])
  source={}
  need(type(origin["rows"])is list and len(origin["rows"])==300,"all300 source observations")
  for s in origin["rows"]:
   need(type(s)is dict and set(s)==SOURCE_ROW_KEYS,"no unknown source observation fields")
   logical=row(s["logical"]);p=logical["path"]
   need(p in population and p not in source and set(population[p])=={"bytes","sha256","physical"}
    and ident(population[p])==ident(logical),"one original source observation per exact input")
   expected=entity(s["original_expected_entity"],SOURCE_FIELDS);actual=entity(s["observed_source_entity"],ACTUAL_FIELDS)
   need(expected==population[p]["physical"]==original_entity(actual)
    and expected["st_size"]==logical["bytes"],"actual source retains original physical identity")
   source[p]=s
  self.rows={};destination_entities=set()
  need(type(copies["rows"])is list and len(copies["rows"])==300,"all300 destination observations")
  for r in copies["rows"]:
   need(type(r)is dict and set(r)==ROW_KEYS,"no unknown destination relation fields")
   logical,actual=row(r["logical"]),row(r["actual"]);p=logical["path"]
   entity(r["original_expected_entity"],SOURCE_FIELDS);entity(r["observed_source_entity"],ACTUAL_FIELDS)
   need(p in source and p not in self.rows and logical==source[p]["logical"]
    and r["original_expected_entity"]==source[p]["original_expected_entity"]
    and r["observed_source_entity"]==source[p]["observed_source_entity"]
    and r["source_route"]==source[p]["route"],"entire source-to-destination relation")
   need(p in alias_map and alias_map[p]["logical"]==logical and alias_map[p]["actual"]==actual
    and ident(actual)==ident(logical),"destination is the one declared complete alias")
   current=entity(r["actual_entity"],ACTUAL_FIELDS);e=(current["st_dev"],current["st_ino"])
   need(current["st_size"]==logical["bytes"]and e not in destination_entities,
    "one real independent destination entity per original path")
   destination_entities.add(e);self.rows[p]=copy.deepcopy(r)
  need(set(self.rows)==set(source)==set(population),"entire original300 relation domain")
  binding_row=row(self.previous["binding"]);need(binding_row["path"]in self.rows,"full original binding is in complete300")
  br=self.rows[binding_row["path"]];binding_raw,be=stable_read(br["actual"]["path"],br["actual"])
  need(be==br["actual_entity"]and ident(binding_row)==pin(binding_raw),"independent complete actual original binding read")
  binding=parse(binding_raw);self.original_control_entities=binding["complete_control_inputs"]
  need(type(self.original_control_entities)is dict and len(self.original_control_entities)==276
   and all(p in population and population[p]==e for p,e in self.original_control_entities.items()),"all276 complete original source predicates")
  self.binding_read=dict(logical=binding_row,actual=br["actual"],actual_entity=be,result=pin(binding_raw))
  controls=[x for x in origin["original_control_reads"]if x["name"]=="original_postcheck"]
  need(len(controls)==1 and ident(controls[0]["row"])==ORIGINAL_PROGRAM,"one preserved original full postcheck program")
  logical_program=row(controls[0]["row"]);need(logical_program["path"]in alias_map
   and alias_map[logical_program["path"]]["logical"]==logical_program,"unchanged original program in complete alias graph")
  self.original_program_raw=load(alias_map[logical_program["path"]]["actual"])
  need(pin(self.original_program_raw)==ORIGINAL_PROGRAM,"whole unchanged original program actually read")
  self.program_verified=False
 def verify_program(self,current_raw,original_raw):
  need(pin(current_raw)==self.configuration["current_program"]
   and pin(original_raw)==ORIGINAL_PROGRAM,"complete actual derived program and preserved original")
  self.program_verified=True
 def bind_reader(self,delegate,seen,current_raw):
  need(not self.bound and callable(delegate)and type(seen)is dict and not seen,"bind once before original input reads")
  self.verify_program(current_raw,self.original_program_raw);self.bound=True;self.seen=seen
  def relocated(value,expected=None):
   p=str(path(value));need(p in self.rows,"unknown original postcheck input "+p)
   r=self.rows[p];actual=r["actual"];ap=path(actual["path"])
   need(not any(x.is_symlink()for x in(ap,*ap.parents)),"ordinary actual destination and parents")
   before=observed(ap.stat());need(before==r["actual_entity"],"original destination entity before every delegated full read")
   if expected is not None:need(ident(expected)==ident(r["logical"]),"expected original content identity")
   need(actual["path"]not in seen,"destination key never impersonates logical source")
   raw=delegate(actual["path"],expected if expected is not None else actual)
   need(actual["path"]in seen,"original full reader records its real actual path")
   returned=seen.pop(actual["path"])
   need(type(returned)is dict and set(returned)=={"bytes","sha256","physical"}
    and ident(returned)==pin(raw)==ident(r["logical"])
    and returned["physical"]==original_entity(r["actual_entity"]),"original reader returns real destination metadata")
   after=observed(ap.stat());need(before==after==r["actual_entity"],"same pinned actual entity after every delegated read")
   seen[p]=returned
   self.calls.append(dict(ordinal=len(self.calls),logical=r["logical"],actual=actual,
    actual_entity=after,result=pin(raw),original_full_reader_called=True))
   return raw
  return relocated
 def check_entity(self,p,original,actual):
  need(p in self.rows and type(original)is dict and set(original)=={"bytes","sha256","physical"}
   and type(actual)is dict and set(actual)=={"bytes","sha256","physical"},"complete explicit original entity predicate")
  r=self.rows[p]
  entity(original["physical"],SOURCE_FIELDS);entity(actual["physical"],SOURCE_FIELDS)
  need(original==self.previous["all_inputs"][p]
   and original["physical"]==r["original_expected_entity"]==original_entity(r["observed_source_entity"])
   and actual["physical"]==original_entity(r["actual_entity"])
   and ident(original)==ident(actual)==ident(r["logical"]),"original predicate checked on source and separately observed destination")
 def require_original_entity(self,p,original,actual):
  need(p in self.original_control_entities and p not in self.original_checks
   and original==self.original_control_entities[p],"one actual original predicate per276 bound input")
  self.check_entity(p,original,actual);self.original_checks.append(p)
 def check_documents(self):
  for item in self.document_reads:
   raw,e=stable_read(item["row"]["path"],item["row"])
   need(e==item["entity"],"unchanged exact configuration entity on final full read")
 def finish(self,seen):
  need(self.bound and self.program_verified and seen is self.seen and set(seen)==set(self.rows),"all original300 inputs actually read")
  counts={p:0 for p in self.rows}
  for c in self.calls:
   p=c["logical"]["path"];need(c["ordinal"]==sum(counts.values()),"complete unchanged read order");counts[p]+=1
  need(all(n>=2 for n in counts.values()),"each original input read initially and at final original readback")
  need(self.original_checks==list(self.original_control_entities),"all276 original entity predicates executed once in original order")
  for p,r in self.rows.items():self.check_entity(p,self.previous["all_inputs"][p],seen[p])
  self.check_documents()
  return dict(schema="r47.ai-source.actual-original300-entity-relocation-proof.v1",
   status="PASS_ACTUAL_SOURCE_AND_DESTINATION_ENTITIES_WITH_ORIGINAL_COMPLETE_READS",
   configuration=self.declaration,original_program=ORIGINAL_PROGRAM,current_program=self.configuration["current_program"],
   original_report=ORIGINAL_REPORT,original_file_count=300,original_bytes=97308752,
   actual_original_reader_calls=len(self.calls),calls=self.calls,read_count_by_logical_path=counts,
   entity_relations=[self.rows[p]for p in sorted(self.rows)],configuration_document_reads=self.document_reads,
   original_entity_predicate_order=list(self.original_checks),independent_binding_declaration_read=self.binding_read,
   all_original_source_entities_verified=True,all_destination_entities_actually_read=True,
   all300_initial_and_final_original_reads_retained=True,all276_original_source_entity_predicates_preserved=True,
   no_original_stat_substituted_for_destination=True,unknown_inputs_rejected=True,
   original_strict_inplace_gate_executed_on_AI=False,
   migration_gate_kind="EXPLICIT_VERIFIED_CROSS_HOST_ENTITY_RELATION",full_SOURCE_admission=None)
 def compare_report(self,current_raw,previous_raw,proof_raw):
  need(self.program_verified and pin(previous_raw)==ORIGINAL_REPORT and previous_raw==self.previous_raw,"same complete original result")
  previous=parse(previous_raw);current=parse(current_raw);proof=parse(proof_raw)
  need(type(current)is dict and set(current)==set(previous),"no new, missing or unknown complete report field")
  self.validate_proof(proof)
  changing={"started_ns","finished_ns","all_inputs"}
  for k in("started_ns","finished_ns"):
   need(type(current[k])is int and type(previous[k])is int and current[k]>=0,"only original two integer time values may differ")
  need(current["finished_ns"]>=current["started_ns"],"actual complete result time ordering")
  need(enc({k:v for k,v in current.items()if k not in changing})==enc({k:v for k,v in previous.items()if k not in changing}),
   "all complete non-location model results and populations exactly equal")
  need(type(current["all_inputs"])is dict and set(current["all_inputs"])==set(previous["all_inputs"])==set(self.rows),
   "exact original input domain and logical paths")
  for p in self.rows:self.check_entity(p,previous["all_inputs"][p],current["all_inputs"][p])
  self.check_documents()
  return dict(schema="r47.ai-source.original-postcheck-complete-result-relocation-relation.v1",
   original_report=pin(previous_raw),current_report=pin(current_raw),actual_entity_proof=pin(proof_raw),
   all_original_report_fields_compared=True,all300_content_identities_equal=True,
   allowed_field_relations=dict(original_time_fields=["started_ns","finished_ns"],
    physical_fields=list(SOURCE_FIELDS),physical_parent_paths=[["all_inputs",p,"physical"]for p in sorted(self.rows)]),
   all_other_complete_values_equal=True,unknown_or_extra_fields_rejected=True,
   original_source_entities_verified_separately=True,destination_metadata_is_actual=True,
   original_strict_inplace_gate_executed_on_AI=False,migration_gate_kind="EXPLICIT_VERIFIED_CROSS_HOST_ENTITY_RELATION",
   full_SOURCE_admission=None)
 def validate_proof(self,proof):
  fixed=dict(schema="r47.ai-source.actual-original300-entity-relocation-proof.v1",
   status="PASS_ACTUAL_SOURCE_AND_DESTINATION_ENTITIES_WITH_ORIGINAL_COMPLETE_READS",
   configuration=self.declaration,original_program=ORIGINAL_PROGRAM,current_program=self.configuration["current_program"],
   original_report=ORIGINAL_REPORT,original_file_count=300,original_bytes=97308752,
   entity_relations=[self.rows[p]for p in sorted(self.rows)],configuration_document_reads=self.document_reads,
   original_entity_predicate_order=list(self.original_control_entities),independent_binding_declaration_read=self.binding_read,
   all_original_source_entities_verified=True,all_destination_entities_actually_read=True,
   all300_initial_and_final_original_reads_retained=True,all276_original_source_entity_predicates_preserved=True,
   no_original_stat_substituted_for_destination=True,unknown_inputs_rejected=True,
   original_strict_inplace_gate_executed_on_AI=False,
   migration_gate_kind="EXPLICIT_VERIFIED_CROSS_HOST_ENTITY_RELATION",full_SOURCE_admission=None)
  varying={"actual_original_reader_calls","calls","read_count_by_logical_path"}
  need(type(proof)is dict and set(proof)==set(fixed)|varying,"no missing or unknown complete migration proof field")
  need(enc({k:proof[k]for k in fixed})==enc(fixed),"all complete source/copy/control facts agree")
  calls=proof["calls"];need(type(calls)is list and type(proof["actual_original_reader_calls"])is int
   and len(calls)==proof["actual_original_reader_calls"],"complete actual original read sequence")
  counts={p:0 for p in self.rows}
  for ordinal,c in enumerate(calls):
   need(type(c)is dict and set(c)=={"ordinal","logical","actual","actual_entity","result","original_full_reader_called"}
    and type(c["ordinal"])is int and c["ordinal"]==ordinal and c["original_full_reader_called"]is True,
    "no unknown, missing or reordered original read observation")
   logical=row(c["logical"]);p=logical["path"];need(p in self.rows,"only declared original input")
   r=self.rows[p]
   row(c["actual"]);entity(c["actual_entity"],ACTUAL_FIELDS)
   need(type(c["result"])is dict and set(c["result"])=={"bytes","sha256"},"entire actual read result pin");ident(c["result"])
   need(logical==r["logical"]and c["actual"]==r["actual"]and c["actual_entity"]==r["actual_entity"]
    and c["result"]==ident(logical),"every observed original full read has the real destination entity and complete bytes")
   counts[p]+=1
  need(proof["read_count_by_logical_path"]==counts and all(n>=2 for n in counts.values()),
   "all300 original initial and final read calls represented without population reduction")
