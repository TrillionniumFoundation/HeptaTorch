#!/usr/bin/env python3
"""Complete original24 successor scope with explicit, invertible gate changes."""
import hashlib,json,stat,sys,types
from pathlib import Path

HERE=Path(__file__).resolve().parent
CORE_FILES=("core.py","scoped_cases.py","scoped_gate.py","qualify.py","read_record.py","run.py")
ORIGINAL_SUPPORT_SHA="5278cf84c614073a551f52a9dd4210a1f774bf3bf061e3801965f526c199723f"
ORIGINAL_REFERENCE_BINDING_SHA="23eed16b535d1cee498ce0334b4fcce944a777bd6c9540220a8080ed3000dad8"
SCOPES={213:("overlap_noncontiguous213",(7,8,19,20)),214:("empty_alias214",(9,10,21,22)),220:("automatic_leaf220",())}
REFERENCE_FILES=("reference-observations.jsonl","reference-report.json","reference-recipes.jsonl")
TRANSFORMS={
 "scoped_cases.py":("vjp_cases.py",1),
 "scoped_gate.py":("vjp_gate.py",2),
}
OLD='spec["implementation_domain"] == "supported"'
NEW='scope_extension.supported(spec)'

def need(ok,message):
 if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def identity(path):
 path=Path(path);before=path.lstat()
 need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary single-link complete producer: "+str(path))
 raw=path.read_bytes();after=path.lstat()
 fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mode,x.st_mtime_ns,x.st_ctime_ns,x.st_nlink)
 need(fields(before)==fields(after) and len(raw)==before.st_size,"stable complete producer")
 return dict(bytes=len(raw),sha256=sha(raw))
def load(path,name,namespace=None):
 path=Path(path);m=types.ModuleType(name);m.__file__=str(path)
 if namespace:m.__dict__.update(namespace)
 sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
 return m
def dump(path,value):
 path=Path(path)
 with path.open("x") as stream:stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def file_record(path):
 record=identity(path);s=Path(path).stat()
 return dict(**record,mode=stat.S_IMODE(s.st_mode),physical_metadata=[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink])

class WireAdapter:
 def __init__(self,original,opcodes):self.original=original;self.opcodes=opcodes;self.reverse={b:a for a,b in opcodes.items()}
 def __getattr__(self,name):return getattr(self.original,name)
 def packet(self,commands):return self.original.packet([(self.opcodes.get(c[0],c[0]),*c[1:]) for c in commands])
 def parse(self,raw):
  status,records=self.original.parse(raw)
  return status,[{**record,"opcode":self.reverse.get(record["opcode"],record["opcode"])} for record in records]

class Context:
 def __init__(self,profile_path,inherited_path,mode):
  self.profile_path=Path(profile_path).resolve(strict=True);self.inherited_path=Path(inherited_path).resolve(strict=True)
  self.profile=load(self.profile_path,"fixed_original24_scope_profile")
  p=self.profile
  need(p.OPCODE in SCOPES and (p.SCOPE,tuple(p.NEW_INDICES))==SCOPES[p.OPCODE],"one explicit complete four-case successor scope")
  need(mode in ("extension","inherited212"),"explicit successor or inherited212 mode")
  need(p.OPCODE!=220 or mode=="inherited212","220 adapter only runs original212 inheritance")
  self.mode=mode;self.added=tuple(p.NEW_INDICES) if mode=="extension" else ()
  self.opcodes={163:201,164:202,165:211,166:p.OPCODE if mode=="extension" else 212}
  need(identity(self.inherited_path/"support.py")["sha256"]==ORIGINAL_SUPPORT_SHA,"whole fixed original212 support")
  need(identity(self.inherited_path/"reference_binding.py")["sha256"]==ORIGINAL_REFERENCE_BINDING_SHA,"whole fixed original212 reference reader")
  self.original=load(self.inherited_path/"support.py","support")
  self.original.original_inventory()
  self.reference_binding=load(self.inherited_path/"reference_binding.py","fixed_original24_reference_binding")
  original=self.original.framework()
  self.original_framework=original
  self.inverse={}
  for filename,(original_name,count) in TRANSFORMS.items():
   raw=(HERE/filename).read_bytes();before=(self.inherited_path/"original"/original_name).read_bytes()
   need(before.count(OLD.encode())==count and raw.count(NEW.encode())==count,"exact declared supported-decision substitution count")
   need(raw.replace(NEW.encode(),OLD.encode())==before,"complete original gate/cases byte inverse")
   self.inverse[filename]=dict(original=identity(self.inherited_path/"original"/original_name),successor=identity(HERE/filename),supported_decision_substitutions=count,complete_byte_inverse=True)
  self.extension=types.SimpleNamespace(supported=self.supported)
  if mode=="extension":
   cases=load(HERE/"scoped_cases.py","successor_fixed24_cases",{"scope_extension":self.extension})
   gate=load(HERE/"scoped_gate.py","successor_fixed24_gate",{"scope_extension":self.extension})
   facade=types.ModuleType("successor_fixed24_reference_facade")
   facade.__dict__.update(original.reference.__dict__)
   facade.comparison=self.comparison
   facade.compare_normalized_native_output=self.compare_output
   gate.cases=cases;gate.reference=facade
  else:cases,gate=original.cases,original.gate
  self.framework=types.SimpleNamespace(native=original.native,cases=cases,gate=gate,reference=original.reference,observe=original.observe,wire=WireAdapter(original.wire.original,self.opcodes))
  self.raw_reader=load(self.inherited_path/"original/replay.py","successor_original_pure_replay")
  self.description=dict(scope=p.SCOPE,mode=mode,opcodes={str(k):v for k,v in self.opcodes.items()},new_supported_indices=list(self.added),original_domain_counts=dict(supported=12,unsupported=12),scope_supported=12+len(self.added),scope_refused=12-len(self.added),original_inputs_and_labels_unchanged=True,original_gate_byte_inverse=self.inverse,explicit_generated_module_bindings=dict(cases="scoped_cases.py" if self.added else "original/vjp_cases.py",reference="original reference plus explicit four-case supplement" if self.added else "original/reference_records_v4.py",supported="original label or exact fixed new index"))
 def supported(self,spec):
  need(type(spec["index"]) is int and 0<=spec["index"]<24 and spec["implementation_domain"] in ("supported","unsupported"),"original whole fixed24 recipe")
  return spec["implementation_domain"]=="supported" or spec["index"] in self.added
 def inventory(self):
  files={"core/"+name:identity(HERE/name) for name in CORE_FILES}
  files["profile.py"]=identity(self.profile_path)
  self.original.original_inventory()
  for p in sorted(self.inherited_path.rglob("*")):
   if p.is_file():
    files["inherited/"+str(p.relative_to(self.inherited_path))]=identity(p)
  return files
 def source_paths(self):
  result={"core/"+name:HERE/name for name in CORE_FILES}
  result["profile.py"]=self.profile_path
  for p in sorted(self.inherited_path.rglob("*")):
   if p.is_file():result["inherited/"+str(p.relative_to(self.inherited_path))]=p
  return result
 def bind_build(self,repository,report,binary):
  p=self.profile;path=Path(repository).resolve(strict=True)/p.BUILD_READER
  before=identity(path);need(before["sha256"]==p.BUILD_READER_SHA,"fixed whole successor build reader")
  reader=load(path,"fixed_successor_complete_build_reader")
  result=reader.bind_current(report,binary)
  need(result["functions"]==p.FUNCTIONS and result["source_sha256"]==p.SOURCE_SHA and result["native_sha256"]==p.NATIVE_SHA,"exact current successor source and ELF")
  need(all(result.get(k) is True for k in ("complete_build_custody_rechecked","all_external_build_inputs_rechecked","complete_parent_and_original_source_inverses_rechecked")),"all current and ancestor source, tools and114 artifacts")
  need(identity(path)==before,"entire current build reader unchanged")
  return result
 def new_projection(self,spec):
  need(spec["index"] in self.added and spec["implementation_domain"]=="unsupported","only newly qualified original refusal label")
  return self.profile.project(spec,self.original_framework.reference)
 def comparison(self,record,spec):
  original=self.original_framework.reference
  if spec["index"] not in self.added:return original.comparison(record,spec)
  need(original.canonical(record["spec"])==original.canonical(spec) and record["implementation_domain"]=="unsupported","entire original reference recipe and original label")
  need(record["status"]=="ok" and record["stage"]=="complete","actually successful fresh reference for added scope")
  need(original.inputs(record,spec)["unchanged"],"all actual complete input images unchanged")
  raw,export=record["raw_gradient17"],record["export_gradient17"]
  original.validate_snapshot(raw,"additional actual raw gradient17")
  original.validate_snapshot(export,"additional actual normalized gradient17")
  projection=self.new_projection(spec)
  raw_matches=raw["shape"]==projection["expected_shape"] and raw["dtype"]==projection["expected_dtype"] and raw["element_width"]==2 and raw["logical_hex"]==projection["numerical_expected"]
  mismatches=original.diff(original.expected_export(projection),export)
  return dict(projection=projection,raw_math_compared=True,raw_math_matches=raw_matches,raw_gradient17_retained=raw,raw_layout_not_normalized_in_place=True,export17_compared=True,export17_mismatches=mismatches,math_and_export_consistent=raw_matches and not mismatches,original_implementation_domain=spec["implementation_domain"],explicit_new_scope=self.profile.SCOPE,native_qualification=False,Owner_qualification=False)
 def compare_output(self,decoded,record,spec):
  original=self.original_framework.reference
  if spec["index"] not in self.added:return original.compare_normalized_native_output(decoded,record,spec)
  result=self.comparison(record,spec)
  need(result["math_and_export_consistent"],"all added exact-word mathematics and actual normalized17 reference fields")
  original.validate_snapshot(decoded,"additional decoded native normalized17")
  mismatches=original.diff(record["export_gradient17"],decoded)
  need(not mismatches,("all17 additional normalized output fields",mismatches))
  need(decoded["logical_hex"]==result["projection"]["numerical_expected"],"independent additional exact-word VJP")
  return dict(status="PASS_ADDITIONAL_SCOPE_OUTPUT_SUBCHECK_ONLY",index=spec["index"],fields=17,output=original.identity(bytes.fromhex(decoded["physical_hex"])),scope=self.profile.SCOPE,original_implementation_domain=spec["implementation_domain"],complete_native_replay=False,physical_Owner_qualified=False)
 def bind_rows(self,recipes,observed,reference_report):
  rows,validation=self.framework.cases.bind_rows(recipes,observed,reference_report)
  need(len(rows)==24 and [r["index"] for r in rows]==list(range(24)),"all original24 rows in original order")
  added=[]
  for row in rows:
   if row["index"] in self.added:
    check=self.comparison(row["original"],row["spec"])
    need(check["math_and_export_consistent"],("new original reference exact mathematics and normalized17",row["index"],check))
    added.append(dict(index=row["index"],comparison=check,original_record=row["original_record"]))
  need(tuple(x["index"] for x in added)==self.added,"all and only four newly supported reference outputs")
  need(sum(self.supported(r["spec"]) for r in rows)==12+len(self.added),"unchanged original24 denominator and explicit successor split")
  return rows,validation,dict(scope=self.profile.SCOPE,mode=self.mode,original12_validation_unchanged=True,added_cases=added,all_added_raw_math_and_export17_compared=True,actual_reference_bytes_and_original_labels_unchanged=True)
 def complete_counts(self,counts,children,plan):
  totals=plan["totals"];supported=12+len(self.added)
  for actual,planned in (("snapshots","snapshot_positions"),("tensors_created","tensors_created"),("tensors_released","tensors_released"),("exported_gradients","planned_exported_gradients"),("domain_refusals","planned_domain_refusals"),("late_vjp_rollbacks","planned_late_vjp_rollbacks")):
   need(counts[actual]==totals[planned],("entire original24 successor plan",actual))
  need(set(counts)=={"snapshots","AD_base_snapshots","AD_view_snapshots","noAD_snapshots","readonly_query_packets","committed_views","exported_gradients","domain_refusals","late_vjp_rollbacks","base_first_orders","view_first_orders","tensors_created","tensors_released"},"all actual counters")
  expected=dict(snapshots=216+4*supported,frames=288+3*supported,owners=1008+10*supported,events=1296+13*supported,queries=96+supported,tensors=72+supported)
  need(counts["AD_base_snapshots"]+counts["AD_view_snapshots"]+counts["noAD_snapshots"]==counts["snapshots"]==expected["snapshots"],"every original17 image in the complete successor plan")
  need(counts["readonly_query_packets"]==expected["queries"] and counts["committed_views"]==24 and counts["base_first_orders"]==counts["view_first_orders"]==12,"all original public groups and both release orders")
  need(counts["exported_gradients"]==counts["late_vjp_rollbacks"]==supported and counts["domain_refusals"]==24-supported and counts["tensors_created"]==counts["tensors_released"]==expected["tensors"],"all supported exports/rollbacks, refusals and exact reclamation")
  need(len(children)==24 and [x["geometry_index"] for x in children]==list(range(24)),"all original24 separate processes")
  for name,key,total in (("frames","planned_exchange_frames","frames"),("owner_observations","planned_owner_observations","owners")):
   need(sum(x[name] for x in children)==totals[key]==expected[total],("whole frame and Owner denominators",name))
  need(sum(x["final"]["ordered_events"] for x in children)==totals["planned_ordered_events"]==expected["events"],"all actual ordered events")
  return expected
