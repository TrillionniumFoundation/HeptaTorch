"""Explicit versioned constructor27 binding; original observers remain inputs."""
import hashlib,json,re,types
from pathlib import Path
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(v,m):
 if not v:raise ValueError("root64 constructor27 binding: "+m)
def derive(raw,edits):
 changed=raw
 for before,after in edits:
  before,after=before.encode(),after.encode()
  need(changed.count(before)==1 and after not in changed,"unique full-file edit")
  changed=changed.replace(before,after,1)
 reverse=changed
 for before,after in reversed(edits):
  before,after=before.encode(),after.encode()
  need(reverse.count(after)==1,"unique full-file inverse")
  reverse=reverse.replace(after,before,1)
 need(reverse==raw,"entire original source recovered")
 return changed,dict(before=dict(bytes=len(raw),sha256=sha(raw)),after=dict(bytes=len(changed),sha256=sha(changed)),
   edits=[dict(before=x,after=y,count=1) for x,y in edits],whole_file_inverse_exact=True)
def revised_pins(a,h,pins,G,V):
 old=json.loads(json.dumps(pins));pins=json.loads(json.dumps(pins));proof={}
 width=a["dtype_width"];cut=width.index(b"  complex_seven:u64");extension=width[cut:width.index(b"end\n",cut)]
 before=width[:cut]+b"  ret(v28)\nend\n"
 need(sha(before)==old["geometry"]["dtype_width"] and before.replace(b"  ret(v28)\n",extension,1)==width,"whole original dtype_width inverse")
 rows=[]
 for value,expected in enumerate((4,1,8,8,8,2,2)):
  ov=G.GuardVM({**a,"dtype_width":before});nv=G.GuardVM(a)
  need(ov.run("dtype_width",(value,))==nv.run("dtype_width",(value,))==expected and not ov.calls and not nv.calls,"all original scalar widths")
  rows.append(dict(dtype=value,width=expected,old=ov.evidence(),current=nv.evidence()))
 proof["dtype_width"]=dict(before_sha256=sha(before),after_sha256=sha(width),before="  ret(v28)\n",after=extension.decode(),whole_body_inverse_exact=True,all_old_dtypes=rows)
 pins["geometry"]["dtype_width"]=sha(width)
 cur=a["retainedlayout_leaf_valid"];start=cur.index(b"block start(")
 header=b"fn retainedlayout_leaf_valid(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)\n"
 before=header+cur[start:]
 need(sha(before)==old["private_chain"]["retainedlayout_leaf_valid"],"entire retainedlayout original body inverse")
 need(a["tensor_dtype"]==h["tensor_dtype"],"entire scalar dtype reader")
 proof["retainedlayout_leaf_valid"]=dict(before_sha256=sha(before),after_sha256=sha(cur),old_header=header.decode(),removed_prefix=cur[:start].decode(),whole_body_inverse_exact=True,required_dtype=0)
 pins["private_chain"]["retainedlayout_leaf_valid"]=sha(cur)
 cur=a["rankn_adview_common_private_base"];start=cur.index(b"block ng_root(");stop=cur.index(b"block private(",start)
 segment=cur[start:stop]
 old_branch=b"branch v6 private(extension_s,extension_node,extension_generation) ng_root(extension_s,extension_node,extension_generation)"
 new_branch=b"branch v6 private(extension_s,extension_node,extension_generation) zero()"
 need(cur.count(old_branch)==1,"one introduced fallback branch")
 before=(cur[:start]+cur[stop:]).replace(old_branch,new_branch,1)
 need(sha(before)==old["private_chain"]["rankn_adview_common_private_base"],"whole original common-private-base body inverse")
 proof["rankn_adview_common_private_base"]=dict(before_sha256=sha(before),after_sha256=sha(cur),added_block=segment.decode(),before=new_branch.decode(),after=old_branch.decode(),whole_body_inverse_exact=True,complete_readonly_guard_and_both_boolean_results_required=True)
 pins["private_chain"]["rankn_adview_common_private_base"]=sha(cur)
 for name in ("to_view_base_node","to_view_base_release"):
  raw=h[name];old_call=b'"function":"private_tensor"';new_call=b'"function":"rankn_adview_common_private_base"'
  need(raw.count(old_call)==1,"one historical private-base call")
  previous=raw.replace(old_call,new_call,1)
  need(sha(previous)==old["changed_and_aliases"][name],"entire prior admitted ViewInfo body")
  pins["changed_and_aliases"][name]=sha(a[name])
  proof[name]=dict(original_pin=sha(previous),actual_pin=sha(a[name]),prior_to_canonical=dict(before=new_call.decode(),after=old_call.decode(),count=1,whole_inverse_exact=True),actual_to_canonical=(V.base_node(a,h,G) if name=="to_view_base_node" else V.base_release(a,h,G))["inverse"])
 return pins,proof

def domain_source(raw):
 before=raw.decode();start=before.index("    inverses = {}\n",before.index("def semantic_domain("));stop=before.index("    partition_path =",start)
 inverse_block=before[start:stop]
 edits=[
 ('CHANGED = ("graph_reset", "to_view_base_node", "to_view_base_release", "cross_entropy_probs")',
  'CHANGED = ("graph_reset", "to_view_base_node", "to_view_base_release", "cross_entropy_probs", "linear", "to_view_root_retain")'),
 ('    pins = json.loads(raw_pins)\n','    pins = json.loads(raw_pins)\n    pins, current_pin_proofs = CURRENT_CONSTRUCTOR27_PIN_PROVER(actual, historical, pins)\n'),
 (inverse_block,'    inverses, constructor27_domains = CURRENT_CONSTRUCTOR27_VIEWINFO(actual, historical)\n'),
 ('geometry = read_only_geometry(actual, guard, pins["geometry"])',
  'geometry = read_only_geometry(actual, guard, pins["geometry"])\n    leaf_purity = CURRENT_SCANAD_READONLY_PROVER(actual, guard, pins["geometry"])'),
 ('inline = set(pins["private_chain"]) | {"owned_rankn_adam_previous_private_tensor"}',
  'inline = set(pins["private_chain"]) | {"owned_rankn_adam_previous_private_tensor", "tensor_dtype"}'),
 ('                vm = guard.GuardVM(actual, readers={"getw": getw, "dptr": dptr},',
  '                def scanad_result(args):\n                    need(args == (state, node), "same complete read-only guard arguments")\n                    return guard.Symbol("whole-read-only-scanad-result", maximum=1)\n                vm = guard.GuardVM(actual, readers={"getw": getw, "dptr": dptr},'),
 ('GEOMETRY: geometry_result})','GEOMETRY: geometry_result, "scanad3845_leaf_strict": scanad_result})'),
 ('return dict(geometry=geometry, partitions=records,','return dict(geometry=geometry, additional_scanad_guard=leaf_purity, partitions=records,'),
 ('    probability = probability_module.prove(actual, historical, guard, partition)',
  '    probability = CURRENT_CONSTRUCTOR27_PROBABILITY.prove(actual, historical, guard, partition)'),
 ('selected_whole_bodies=27, unchanged_whole_bodies=23,','selected_whole_bodies=27, unchanged_whole_bodies=21,\n                          current_pin_proofs=current_pin_proofs, complete_constructor27_domains=constructor27_domains,')]
 return derive(raw,edits)

def probability_source(raw):
 return derive(raw,[
  ("fields={0:2,304:1,576:0}","fields={0:2,304:1,576:0,8:guard.Symbol('source-censused-positive-numel',minimum=1,maximum=12),96:guard.Symbol('source-censused-rows',minimum=1,maximum=3),104:guard.Symbol('source-censused-columns',minimum=3,maximum=4)}"),
  ("inline={'cross_entropy_probs','valid_f32','valid','rankn_previous_valid','tensor_dtype'},",
   "inline={'cross_entropy_probs','valid_f32','valid','rankn_previous_valid','tensor_dtype','resize_inplace_geometry_admit_v1'},")])

class Products:
 def __init__(self,consumer,native,output,Q,inputs):
  self.C,self.N,self.O,self.Q,self.I=consumer,native,output,Q,inputs
  self.HERE=Path(__file__).absolute().parent
  output.mkdir(parents=True,exist_ok=False);self.derivations={}
  self.current={};self.physical={}
  S=consumer/"tools/current_runtime/successor_admission"
  def module(logical,raw,role,filename=None):
   path=output/(filename or (role+".py"))
   with path.open("xb") as stream:stream.write(raw)
   inputs.bind(path,sha(raw));self.physical[role]=str(path)
   return Q.module(logical,raw,"constructor27_"+role,path)
  def original(path,pin):
   raw=inputs.bind(path,pin);return raw
  def helper(name):
   p=self.HERE/name;raw=inputs.bind(p);return Q.module(p,raw,"constructor27_"+p.stem)
  self.V=helper("viewinfo_domain.py");self.L=helper("linear_domain.py");self.Census=helper("source_census.py");self.Readonly=helper("readonly_scanad.py")
  raw=original(S/"constructor_domain.py","77455d48b09397d5addceb2756ba711e45375e9f1997f9719fd386a4551294b0")
  D=Q.module(S/"constructor_domain.py",raw,"constructor27_original_domain")
  pp=consumer/"tools/current_runtime/successor_image16_v1/fe_partition.py"
  gp=pp.with_name("bounded_guard.py")
  inputs.bind(pp,D.PARTITION_SHA);inputs.bind(gp,"573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6")
  P=D.load_partition(pp);G=P.load_guard(gp);self.G=G
  changed,proof=domain_source(raw);self.derivations["domain"]=proof
  ND=module(S/"constructor_domain.py",changed,"domain")
  def pinned(a,h,pins):return revised_pins(a,h,pins,G,self.V)
  ND.CURRENT_CONSTRUCTOR27_PIN_PROVER=pinned
  ND.CURRENT_SCANAD_READONLY_PROVER=lambda a,g,p:self.Readonly.prove(a,g,D,p)
  probpath=S/"probability_domain.py";old=original(probpath,"0ab06231e5f08be23e945799fc318b6e9526e15d35f5a8a97df87b6a5126642c")
  prob,proof=probability_source(old);self.derivations["probability"]=proof
  NP=module(probpath,prob,"probability");ND.CURRENT_CONSTRUCTOR27_PROBABILITY=NP
  def view_domains(a,h):
   v=self.V.prove(a,h,G);linear=self.L.prove(a,h,G)
   census=self.Census.prove_sources(NP,inputs.bind);mode=self.Census.prove_mode(a,G)
   rows={}
   for name,key in (("to_view_base_node","base_node"),("to_view_base_release","base_release")):
    row=v[key]["inverse"]
    rows[name]=dict(actual_sha256=sha(a[name]),historical_sha256=sha(h[name]),
     whole_body_inverse_exact=row["whole_reverse_exact"],all_other_instructions_and_old_writes_unchanged=True,
     complete_versioned_old_domain_proof=v[key])
   return rows,dict(ViewInfo=v,linear=linear,original35_sources=census,grad_mode_selector=mode,
                     all_original_owner_and_physical_journal_predicates_still_required=True)
  ND.CURRENT_CONSTRUCTOR27_VIEWINFO=view_domains
  self.domain=ND
  binding_path=consumer/"tests/current_runtime_original35/binding.py"
  binding_raw=original(binding_path,"29d25567c08e309c25d96d56f4476e3842ceda164c9647eb5c9397a04fad181a")
  self.binding=module(binding_path,binding_raw,"binding")
  import sys
  sys.modules["binding"]=self.binding
  transition_path=self.HERE/"originals/constructor_transition.py"
  transition_raw=original(transition_path,"08ce9c057886ff43329e227a08c948d202661f38379ead700713c0e86e7733e3")
  self.transition=module(transition_path,transition_raw,"constructor_transition")
  sys.modules["constructor_transition"]=self.transition
  helper_path=S/"constructor.py"
  old=original(helper_path,"18777e2d82193f13cedc51a21284f41836611ab0f92df6154857f0658645c620")
  edits=[('    domain = load(domain_path, inputs.bind(domain_path), "successor_actual_constructor_domain")',
          '    domain = CURRENT_CONSTRUCTOR27_DOMAIN'),
         ('    original_transition_path = repository / data["transition"]["relative"]',
          '    original_transition_path = CURRENT_CONSTRUCTOR27_TRANSITION_PATH')]
  raw,proof=derive(old,edits);self.derivations["constructor"]=proof
  ctor=module(helper_path,raw,"constructor")
  ctor.CURRENT_CONSTRUCTOR27_DOMAIN=ND;ctor.CURRENT_CONSTRUCTOR27_TRANSITION_PATH=transition_path
  self.constructor=ctor

  vp=S/"remaining33_domains_v1/viewinfo_binding.py"
  raw=original(vp,"5ea42d7122941721fb1381771fe74b005bbf8aa453b6f7be537401f4bd7d37d6")
  edits=[
   ("8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2","9895a14325a580929cc72416e346b2d9899af3a06f5003c170bc2cce1beb8324"),
   ("b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057","d50f69524d9217e791082347bc155174f070a09e04dd69a1806aa95f8b79017a"),
   ('proof["actual_functions"]==3632 and proof["actual_units"]==31','proof["actual_functions"]==3965 and proof["actual_units"]==42'),
   ('domain["unchanged_whole_bodies"]==23','domain["unchanged_whole_bodies"]==21'),
   ('{"graph_reset","to_view_base_node","to_view_base_release","cross_entropy_probs"}',
    '{"graph_reset","to_view_base_node","to_view_base_release","cross_entropy_probs","linear","to_view_root_retain"}'),
   ('    return {name:current[name]for name in ROOTS}',
    '    root = domain["complete_constructor27_domains"]["ViewInfo"]["root_retain"]\n'
    '    need(root["original_core_whole_bytes_equal"] is True and root["extra_success_writes"] == 0\n'
    '         and root["inverse"]["whole_reverse_exact"] is True\n'
    '         and root["required_source_flags"] == [0,1,3] and root["required_grad_mode_word4080"] == 0,\n'
    '         "complete new root-retain proof under original owner and source premises")\n'
    '    return {name:current[name]for name in ROOTS}')]
  raw,proof=derive(raw,edits);self.derivations["viewinfo_binding"]=proof
  vb=module(vp,raw,"viewinfo_binding")
  op=consumer/"tests/current_runtime_original35/observer.py"
  original_observer=original(op,"b45d14f848daf65fce29c662bd5d26bda75d1c9ef1af2eade877c73d88508509")
  layer_path=S/"remaining33_domains_v1/observer.py"
  layer=original(layer_path,"62f84576322bdce2dc23e390e7739f2cb39a90c2973e6f75cf9fbdf08b92bffa")
  # Record the complete already-published constructor/roots adapter inverse,
  # including every unmodified original function, before the new namespace.
  self.derivations["original_observer_to_published_layer"]=self.V.inverse(original_observer,layer)
  edits=[
   ('    current_constructor_admission = load(\n        ROOT / "tools/current_runtime/successor_admission/constructor.py",\n        "successor_original35_constructor_admission")',
    '    current_constructor_admission = CURRENT_CONSTRUCTOR27_ADMISSION'),
   ('    viewinfo_source_binding = load(\n        ROOT / "tools/current_runtime/successor_admission/remaining33_domains_v1/viewinfo_binding.py",\n        "remaining33_original_viewinfo_source_binding")',
    '    viewinfo_source_binding = CURRENT_CONSTRUCTOR27_VIEWINFO_BINDING'),
   ('    state = source_tag(bodies, "init_state", "state_header")',
    '    actual_checker, checker_proof = CURRENT_CONSTRUCTOR27_HEADER_PROOF.prove_state_tag_checker(bodies)\n'
    '    state = source_tag(bodies, "init_state", actual_checker)'),
   ('        constructor_bodies_checked=constructor_pins,',
    '        constructor_bodies_checked=constructor_pins, actual_owner_checker_source_proof=checker_proof,')]
  raw,proof=derive(layer,edits);self.derivations["observer"]=proof
  ob=module(op,raw,"observer")
  header_path=self.HERE.parent/"source_metadata10/owner_header_fragment.py"
  header=original(header_path,"6e906166893fad317e9a69a08f8adb5712c30f52499c05ed0134fac718f861f4")
  HP=Q.module(header_path,header,"constructor27_actual_header_proof")
  ob.CURRENT_CONSTRUCTOR27_ADMISSION=ctor
  ob.CURRENT_CONSTRUCTOR27_VIEWINFO_BINDING=vb
  ob.CURRENT_CONSTRUCTOR27_HEADER_PROOF=HP
  self.observer=ob
  Q.save(output/"binding.json",dict(schema="heptatorch.root64.constructor27.complete-binding.v1",
    derivations=self.derivations,logical_consumer=str(consumer),physical_modules=self.physical,
    native_executed=False,numerical_qualification=False,all_original35_physical_predicates_still_required=True))

 def restore_observer(self,relative,consumer_original,bind,runtime):
  # Reuse the entire unchanged original reader in a separate metadata namespace.
  # Its registration, stage digests, unique inverse anchors and original path
  # predicates all execute. The original runtime/registry files are untouched.
  need(relative=="tests/current_runtime_original35/observer.py","one explicit versioned observer")
  def both(path,expected=None):
   x=self.I.bind(path,expected);need(bind(path,expected)==x,"outer and original reader share exact physical input");return x
  config,inventory=runtime.configuration(both)
  registered=runtime.original_source_pins(config,inventory)
  need(relative in registered and sha(consumer_original)==registered[relative],"original complete registered observer")
  previous_path=runtime.HERE/"derivations.json"
  previous_raw=both(previous_path,config["derivations_sha256"])
  previous=json.loads(previous_raw)
  need(relative not in previous["files"],"original registered observer was unchanged, not falsely derived")
  published_path=runtime.HERE/"remaining33_domains_v1/observer.py"
  published=both(published_path,"62f84576322bdce2dc23e390e7739f2cb39a90c2973e6f75cf9fbdf08b92bffa")
  executed_path=Path(self.physical["observer"]);executed=both(executed_path)
  proof=self.derivations["observer"]
  need(sha(published)==proof["before"]["sha256"] and sha(executed)==proof["after"]["sha256"],"whole executed versioned observer")
  first=dict(original_sha256=sha(consumer_original),derived_sha256=sha(published),
             replacements=[dict(before=consumer_original.decode(),after=published.decode(),count=1)])
  second=dict(original_sha256=sha(published),derived_sha256=sha(executed),replacements=proof["edits"])
  current=json.loads(previous_raw)
  current["files"][relative]=dict(original_sha256=sha(consumer_original),derived_sha256=sha(executed),stages=[first,second])
  need({k:v for k,v in current["files"].items() if k!=relative}==previous["files"],"every previous derivation unchanged")
  root=self.O/"identity-runtime";root.mkdir(exist_ok=False)
  raw=(json.dumps(current,indent=2,sort_keys=True)+"\n").encode()
  with (root/"derivations.json").open("xb") as f:f.write(raw)
  both(root/"derivations.json",sha(raw))
  new_config=dict(config);new_config["derivations_sha256"]=sha(raw)
  need({k for k in config if config[k]!=new_config[k]}=={"derivations_sha256"},"one explicit metadata identity changes")
  implementation=both(runtime.HERE/"runtime.py",config["runtime_implementation_sha256"])
  scoped=self.Q.module(runtime.HERE/"runtime.py",implementation,"constructor27_unchanged_inverse_reader")
  need(scoped.restore_observer.__code__==runtime.restore_observer.__code__,"entire original inverse reader code")
  scoped.HERE=root
  def scoped_configuration(reader=None):
   c,i=runtime.configuration(reader)
   need(c==config and i==inventory,"complete original configuration and registration unchanged")
   both(root/"derivations.json",new_config["derivations_sha256"])
   return dict(new_config),i
  scoped.configuration=scoped_configuration
  scoped.original_path=runtime.original_path
  original,result=scoped.restore_observer(relative,executed,both)
  need(original==consumer_original,"full executed observer inverse restores registered original bytes")
  result=dict(result,versioned_metadata_namespace=str(root),actual_executed_source_path=str(executed_path),
    original_runtime_implementation_sha256=sha(implementation),entire_original_inverse_reader_code_unchanged=True,
    original_derivations_sha256=sha(previous_raw),only_added_derivation=relative,
    every_original_derivation_and_source_registration_unchanged=True,
    original_runtime_registry_files_modified=False)
  self.Q.save(root/"binding.json",dict(result,config_before=config,config_after=new_config,
                  new_observer_derivation=current["files"][relative]))
  both(root/"binding.json")
  return original,result

def bind_preflight(raw):
 return derive(raw,[
  ("            binding = load(here / 'binding.py', 'binding')",
   "            binding = CURRENT_CONSTRUCTOR27_PRODUCTS.binding"),
  ("            transition = load(here / 'constructor_transition.py', 'constructor_transition')",
   "            transition = CURRENT_CONSTRUCTOR27_PRODUCTS.transition"),
  ("            observer = load(here / 'observer.py', 'canonical_preflight_actual_original35_observer')",
   "            observer = CURRENT_CONSTRUCTOR27_PRODUCTS.observer"),
  ("            original_observer, original_inverse = runtime.restore_observer(\n                'tests/current_runtime_original35/observer.py', actual_observer, inputs.bind)",
   "            original_observer, original_inverse = CURRENT_CONSTRUCTOR27_PRODUCTS.restore_observer(\n                'tests/current_runtime_original35/observer.py', actual_observer, inputs.bind, runtime)")])
