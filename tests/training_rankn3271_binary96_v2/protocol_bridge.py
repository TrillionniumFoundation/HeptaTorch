"""Complete four-protocol successor proof for exact3271; no numerical predicates change."""
import copy,hashlib,importlib.util,json,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(rb'"function"\s*:\s*"(\w+)"')
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 path=Path(path);before=path.lstat()
 need(path.is_file() and not path.is_symlink() and before.st_nlink==1,"whole ordinary source input")
 raw=path.read_bytes();after=path.lstat()
 need(all(getattr(before,n)==getattr(after,n) for n in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"complete source stable during read")
 return raw
def parsed(raw,count):
 need(raw.startswith(HEADER),"entire HIA envelope")
 cursor=len(HEADER);table={}
 for m in FUNCTION.finditer(raw):
  name=m[1].decode();need(m.start()==cursor and name not in table,"all top-level bytes and unique declarations")
  table[name]=m[0];cursor=m.end()
 need(cursor==len(raw) and len(table)==count,"entire source count and EOF")
 return table
def renamed(raw,old,new):
 before=("fn "+old+"(").encode();after=("fn "+new+"(").encode()
 need(raw.startswith(before) and raw.count(before)==1,"one complete declaration alias")
 result=raw.replace(before,after,1)
 need(result.replace(after,before,1)==raw,"whole declaration-only inverse")
 return result
def closure(table,roots):
 selected=set();external=set();pending=list(roots)
 while pending:
  name=pending.pop()
  if name in selected:continue
  if name not in table:external.add(name);continue
  selected.add(name);pending.extend(n.decode() for n in CALL.findall(table[name]))
 return {n:pin(table[n]) for n in sorted(selected)},sorted(external)
def source_spec():
 spec=json.loads(read(HERE/"protocol-bridge.json"))
 need(spec["schema"]=="heptatorch.training-rankn3271.binary-protocol-bridge.v2","explicit successor protocol scope")
 for relative,expected in spec["complete_evidence_files"].items():
  need(pin(read(HERE/relative))==expected,"complete frozen protocol evidence "+relative)
 return spec
def population(rows,observed):
 need(len(rows)==96 and [r["id"] for r in rows]==list(range(96)),"entire unchanged96 ordered population")
 need(sum(r["scope"]=="both_grad_same_shape" for r in rows)==84 and sum(r["scope"]=="unchanged_single_grad_route_control" for r in rows)==8 and sum(r["scope"]=="future_broadcast_reference" for r in rows)==4,"all original scope domains retained")
 ranks=[]
 for row in rows:
  need(len(row["tensors"])==2,"both complete original inputs")
  for tensor in row["tensors"]:
   need(tensor["dtype"]==4 and len(tensor["shape"])==len(tensor["strides"])<=4,"entire original input domain reaches the previous gradient-public route")
   ranks.append(len(tensor["shape"]))
 actual=[]
 def visit(value):
  if isinstance(value,dict):
   if "shape" in value:
    shape=value["shape"]
    need(isinstance(shape,list) and len(shape)<=4 and all(type(x)is int and x>=0 for x in shape),"every complete actual reference shape remains in the previous public-gradient domain")
    actual.append(len(shape))
   for child in value.values():visit(child)
  elif isinstance(value,list):
   for child in value:visit(child)
 if observed is not None:
  need(len(observed)==96,"complete actual96 reference rows")
  visit(observed);need(actual,"actual complete physical-reference tensor snapshots")
 return dict(cases=96,input_tensors=len(ranks),maximum_input_rank=max(ranks),actual_reference_shapes=len(actual),maximum_actual_reference_rank=max(actual) if actual else None,rank5_plus_qualification_claimed=False)
def tables_check(tables,contract,rows,observed,spec):
 old=tables["training3168"];high=tables["rankn3227"];current=tables["current3271"]
 need(contract["complete_original_functions"]==spec["original_four_contract"],"entire original four-function contract retained")
 results={}
 for name,expected in contract["complete_original_functions"].items():
  need(pin(old[name])==expected,"entire original four bodies independently verified "+name)
  need(current[name]==high[name],"whole current public body retained from exact3227 "+name)
  equal=current[name]==old[name]
  if name=="gradient_get_public":
   need(not equal,"the original v1 public identity failure is retained")
   alias="ranknmmad3128_previous_gradient_get_public"
   need(renamed(current[alias],alias,name)==old[name],"whole original1010B getter recovered without any callee/body change")
   need(current[name]==read(HERE/"bodies/gradient_get_public.hepta"),"complete actual1229B rank selector and all fallback/zero branches")
   need(old[name]==read(HERE/"bodies/original-gradient_get_public.hepta"),"complete original1010B evidence")
   need(current["public_node"]==old["public_node"]==read(HERE/"bodies/public_node.hepta"),"complete original public-node rank guard")
   need(current["rankn_previous_public_node"]==old["rankn_previous_public_node"]==read(HERE/"bodies/rankn_previous_public_node.hepta"),"complete original handle/public-count/live-row parser")
  else:need(equal,"all other original protocol bodies remain byte-identical "+name)
  results[name]=dict(original=expected,current=pin(current[name]),original_public_identity_pass=equal,whole_current_high_parent_body_equal=True)
 # These three distinct GC/public entry aliases keep the complete training bodies.
 alias_proofs={}
 for public,alias in spec["complete_training_aliases"].items():
  need(renamed(current[alias],alias,public)==old[public],"whole training entry retained in current alias "+public)
  alias_proofs[public]=dict(alias=alias,original=pin(old[public]),current_alias=pin(current[alias]),whole_declaration_inverse=True)
 expected=json.loads(read(HERE/"complete-closure-pins.json"));all_closures={};externals={}
 for label,table in tables.items():
  roots=set(contract["complete_original_functions"])
  if label=="current3271":roots.add("ranknmmad3128_previous_gradient_get_public")
  pins,ext=closure(table,roots)
  need(pins==expected[label],"every full inherited protocol dependency "+label)
  need(ext==["rng_next64","rng_unit64"],"exact original support import boundary "+label)
  all_closures[label]=pins;externals[label]=ext
 oc=all_closures["training3168"];cc=all_closures["current3271"]
 need(set(oc)<=set(cc),"no original protocol dependency disappeared")
 changed=sorted(n for n in oc if oc[n]!=cc[n])
 need(changed==spec["changed_inherited_closure"],"exact complete inherited dependency changes")
 need(all(current[n]==high[n] for n in changed),"every changed inherited public body is the actual high-parent body")
 domain=population(rows,observed)
 return results,dict(original_four_identity_results=results,complete_training_entry_aliases=alias_proofs,complete_declared_closures=all_closures,exact_external_support_symbols=externals,changed_inherited_closure=changed,added_inherited_closure=sorted(set(cc)-set(oc)),old_protocol_identity_failure_relabelled_as_pass=False,domain=domain)
def corruption_controls(tables,contract,rows,observed,spec):
 tests=[]
 def reject(label,mutate):
  t={k:dict(v) for k,v in tables.items()};c=copy.deepcopy(contract);r=copy.deepcopy(rows)
  mutate(t,c,r)
  try:tables_check(t,c,r,observed,spec)
  except (ValueError,KeyError,IndexError,TypeError):tests.append(label)
  else:raise ValueError("accepted protocol-bridge corruption: "+label)
 def change_getter(t,c,r):
  b=t["current3271"]["gradient_get_public"];a=b'{"value":4}';z=b'{"value":5}'
  need(b.count(a)==1,"one rank cutoff corruption");t["current3271"]["gradient_get_public"]=b.replace(a,z,1)
 reject("current getter rank cutoff",change_getter)
 reject("missing whole previous getter",lambda t,c,r:t["current3271"].pop("ranknmmad3128_previous_gradient_get_public"))
 reject("changed previous getter callee",lambda t,c,r:t["current3271"].update(ranknmmad3128_previous_gradient_get_public=t["current3271"]["ranknmmad3128_previous_gradient_get_public"].replace(b'"function":"gradient_binding"',b'"function":"public_node"',1)))
 reject("hidden inherited whole dependency",lambda t,c,r:t["current3271"].update(getw=t["current3271"]["getw"]+b"\n"))
 reject("lost one original protocol assertion",lambda t,c,r:c["complete_original_functions"].pop("typed_fill"))
 reject("rank5 input cannot borrow rank4 route",lambda t,c,r:r[0]["tensors"][0].update(shape=[1]*5,strides=[1]*5))
 need(len(tests)==6,"all six concrete route/custody corruptions rejected")
 return tests
def verify(raw,aggregate,contract,rows,observed):
 spec=source_spec();before={};raws={}
 need(str(Path(aggregate).resolve())==spec["sources"]["current3271"]["path"],"actual3271 source path from the original paired receipt")
 for label,entry in spec["sources"].items():
  body=read(entry["path"]);need(pin(body)==entry["identity"],"complete exact physical source "+label)
  before[entry["path"]]=pin(body);raws[label]=body
 need(raw==raws["current3271"],"same whole source read by original checker")
 tables={label:parsed(raws[label],spec["sources"][label]["functions"]) for label in ("training3168","rankn3227","current3271")}
 # Execute the entire frozen root graft, including both whole parent inverses.
 path=HERE/"basis-root-graft.py";sp=importlib.util.spec_from_file_location("binary96_whole_original3271_graft",path)
 graft=importlib.util.module_from_spec(sp);sys.modules[sp.name]=graft;sp.loader.exec_module(graft)
 reconstructed,original_graft_proof=graft.generate(raws["base3112"],raws["training3168"],raws["rankn3227"])
 need(reconstructed==raws["current3271"],"entire actual3271 image reconstructed from all three original parents")
 results,proof=tables_check(tables,contract,rows,observed,spec)
 proof["corruption_controls"]=corruption_controls(tables,contract,rows,observed,spec)
 after={entry["path"]:pin(read(entry["path"])) for entry in spec["sources"].values()}
 need(before==after,"all four whole physical sources unchanged")
 proof.update(schema="heptatorch.training-rankn3271.binary-protocol-bridge-proof.v2",status="PASS_COMPLETE_PROTOCOL_SOURCE_BRIDGE",source_inputs=before,all_inputs_unchanged=True,complete_original_root_graft=original_graft_proof,original_numeric_Owner_reference_and_resource_predicates_unchanged=True,native_executed=False,Torch_executed=False,numerical_qualification=False)
 return {name:pin(tables["current3271"][name]) for name in contract["complete_original_functions"]},proof
