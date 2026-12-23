"""Additional joint-v6 source proof for the exact original F64 requires-grad leaf packet."""
import hashlib,json,itertools,difflib
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,m):
 if not ok:raise ValueError("exact original F64 factory source: "+m)
def prove(a,prior,canonical,E,G,P,repo,lookup_proof):
 need(lookup_proof['status']=='PASS_COMPLETE_CURRENT_LOOKUPS_ON_ORIGINAL_OWNER_DOMAIN','entire current lookup source-domain proof')
 class Domain(E.Domain):
  def __init__(self,*,family=0,public=1,work=(0,0,0)):
   super().__init__(family=family,dtype=4,public=public,work=work)
   self.node=G.Symbol("arbitrary-fresh-f64-leaf-index",minimum=1,maximum=65535);self.next=G.add(self.node,1)
   self.inc=G.Symbol("original-before-birth-clock",minimum=0,maximum=G.U64_MAX-1)
   self.fields.update({32:1,64:self.node,320:G.add(self.inc,1)})
   self.tables[1].update({40:16,48:self.node});self.tables[2].update({24:16,32:16})
  def getw(self,args):
   if args==(self.s,120):return G.add(self.inc,1)
   return super().getw(args)
 def marker(stage):print(json.dumps(dict(source_stage=stage)),flush=True)
 contract=json.loads((repo/"tests/f64_grad_factory_control/basis-source-contract.json").read_bytes())
 need(contract["source_sha256"]=="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2","same whole prior source independently read and pinned by the driver")
 fixed=sorted(n for n in contract["source_functions"]if a[n]==prior[n]);changed=sorted(set(contract["source_functions"])-set(fixed))
 need(changed==["gradient_get_public","retained_query","tensor_row_release","typed_from_wire"]and len(fixed)==9,"complete original13 source-root inventory")
 for name,want in contract["source_functions"].items():need(prior[name]==want["text"].encode()and len(prior[name])==want["bytes"]and sha(prior[name])==want["sha256"],"every whole original contract body "+name)
 domain=Domain();need(len(domain.fields)==84,"complete original84 constructor descriptor")
 model={i*8:0 for i in range(84)};model.update({0:1,8:2,16:domain.fields[16],32:1,64:domain.node,96:2,128:1,192:domain.handles[1],200:1,216:domain.handles[2],224:domain.handles[3],240:1,304:1,320:G.add(domain.inc,1),576:4})
 need(domain.fields==model,"exact all84 original F64 root words, with no assumed extra zeros")
 marker("full-constructor-model-and13-roots")
 basics=[];basic_instances={}
 for public,bits in itertools.product((0,1),range(8)):
  work=tuple((bits>>i)&1 for i in range(3));d=Domain(public=public,work=work);vm=d.vm();got=vm.run("scanad3845_basic",(d.s,d.node))
  need(got==1,"complete actual basic predicate accepts the original fresh leaf")
  basics.append(dict(public_count=public,work_zero_nonzero_classes=list(work),evidence=vm.evidence(),steps=vm.steps));basic_instances[(public,work)]=dict(d.fields)
 work_header_source=E.basic_header_classes()
 marker("complete-basic-sixteen-header-classes")
 def basic(d):
  def summary(args):
   need(args==(d.s,d.node),"same complete fresh leaf");need(d.fields==basic_instances[(d.fields[200],d.work)],"all84 exact proved fresh fields")
   return 1
  return summary
 contracts={};predicates=[]
 for name,expected in(("scanad3845_plain_body",0),("scanad3845_plain",0),("scanad3845_leaf_body",1),("scanad3845_leaf_strict",1),("scanad3845_leaf",1),("scanad3845_chain",1),("scanad3845_input",1),("scanad3845_selected",0),("scanad3845_gradient",0),("f64history_release_v1",2)):
  d=Domain();summaries={"scanad3845_basic":basic(d)}
  for target,value in contracts.items():
   def callback(args,value=value,target=target):
    need(args[:2]==(d.s,d.node)and(len(args)==2 or len(args)==3 and args[2]==0),"exact proven callee "+target);return value
   summaries[target]=callback
  vm=d.vm(summaries=summaries);args=(d.s,d.node,0)if name in("scanad3845_gradient","f64history_release_v1")else(d.s,d.node)
  got=vm.run(name,args);need(got==expected,"entire source predicate "+name)
  contracts[name]=expected;predicates.append(dict(function=name,result=got,evidence=vm.evidence()))
 marker("fresh-leaf-selector-contracts")
 results=[]
 for name in("gradient_get_public","retained_query"):
  actuals=[]
  for historical in(False,True):
   d=Domain();summaries={"scanad3845_basic":basic(d)}
   for target,value in contracts.items():
    def cb(args,target=target,value=value):
     need(args[:2]==(d.s,d.node)and(len(args)==2 or len(args)==3 and args[2]==0),"exact same leaf predicate "+target);return value
    summaries[target]=cb
   lookup_events=[]
   def published_lookup(args):
    need(args==(d.s,d.handles[1]),"same original independently published public handle");lookup_events.append(args);return d.node
   summaries.update({"rankn_previous_public_node":published_lookup,"public_node":published_lookup})
   need(a["rankn_previous_public_node"]==prior["rankn_previous_public_node"],"whole retained original public handle resolver")
   vm=d.vm(summaries=summaries)
   if historical:vm.bodies=dict(prior)
   try:got=vm.run(name,(d.s,d.handles[1]))
   except BaseException as error:raise ValueError(json.dumps(dict(root=name,historical=historical,error=str(error),path=vm.path[-15:])))from error
   need(got==0,"original public query result is absent without writes")
   expected_lookups=2 if historical and name=="gradient_get_public"else 1
   need(len(lookup_events)==expected_lookups,"every original guaranteed-public lookup call is read-only on the complete accepted domain")
   actuals.append(dict(evidence=vm.evidence(),positive_public_lookup_calls=len(lookup_events),all_lookups_same_owner_and_handle=True))
  results.append(dict(function=name,actual=actuals[0],previous=actuals[1],return_value=0,added_writes=False))
 marker("both-public-queries")
 wire=[];request=G.Symbol("complete-original-factory-wire");shape=G.Symbol("complete-original-shape-offset");payload=G.Symbol("complete-original-payload-offset");result=G.Symbol("opaque-unchanged-constructor-result")
 for historical in(False,True):
  d=Domain();args=(request,d.s,4,shape,payload);seen=[]
  def constructor(values):need(values==args,"all five original constructor arguments");seen.append(values);return result
  vm=d.vm(delegates={"scalar_previous_typed_from_wire":constructor})
  if historical:vm.bodies=dict(prior)
  need(vm.run("typed_from_wire",args)==result and seen==[args],"same complete original constructor delegation, argument order and result")
  wire.append(vm.evidence())
 marker("complete-original-wire-constructor-delegation")
 releases=[]
 for family in range(256):
  traces=[]
  for historical in(False,True):
   d=Domain(family=family,public=0);before=dict(d.fields);events=[];writes=[]
   def release(kind):
    def call(args):
     expected=(d.s,1,d.handles[1])if kind==1 else(d.s,d.handles[kind])
     need(args==expected,"every original owner release argument")
     events.append(dict(kind=kind,arguments=P.serial(args,G)));return 0
    return call
   def write(args):
    need(args==(d.s,G.add(d.p,240),0),"only complete original Tensor ownership retirement write")
    writes.append(P.serial(args,G));d.fields[240]=0;return 0
   summaries={}
   if not historical:
    summaries["scanad3845_basic"]=basic(d)
    for target,value in contracts.items():
     def pred(args,target=target,value=value):
      need(args[:2]==(d.s,d.node)and(len(args)==2 or len(args)==3 and args[2]==0),"same proven F64 leaf "+target);return value
     summaries[target]=pred
   delegates={"so_version_release":release(3),"so_storage_release":release(2),"so_slot_drop":release(1),"putw":write}
   vm=d.vm(delegates=delegates,summaries=summaries)
   if historical:vm.bodies=dict(prior)
   try:got=vm.run("tensor_row_release",(d.s,d.node))
   except BaseException as error:raise ValueError(json.dumps(dict(stage="release",family=family,historical=historical,error=str(error),path=vm.path[-18:])))from error
   need(got==1 and d.fields[240]==0 and d.fields[304]==1,"exact original row-only retirement")
   need({k:v for k,v in d.fields.items()if k!=240}=={k:v for k,v in before.items()if k!=240},"all83 other original descriptor words unchanged")
   traces.append(dict(return_value=got,events=events,writes=writes,fields=P.serial(d.fields,G),evidence=vm.evidence()))
  need({k:v for k,v in traces[0].items()if k!="evidence"}=={k:v for k,v in traces[1].items()if k!="evidence"},"actual and prior owner events, fields and write trace identical")
  need([r["kind"]for r in traces[0]["events"]]==[3,2,1],"complete original Version Storage Tensor release order")
  releases.append(dict(family=family,actual=traces[0],previous=traces[1]))
 marker("all256-original-family-release-partitions")
 for name in("so_version_release","so_storage_release","so_slot_drop","dptr","getw","putw"):need(a[name]==prior[name],"whole unchanged original owner boundary "+name)
 inverses={}
 for name in changed:
  old_lines=prior[name].splitlines(True);new_lines=a[name].splitlines(True);edits=[]
  old_offsets=[0];new_offsets=[0]
  for line in old_lines:old_offsets.append(old_offsets[-1]+len(line))
  for line in new_lines:new_offsets.append(new_offsets[-1]+len(line))
  for tag,i,j,k,l in difflib.SequenceMatcher(None,old_lines,new_lines,autojunk=False).get_opcodes():
   if tag!="equal":edits.append(dict(old_offset=old_offsets[i],new_offset=new_offsets[k],before_hex=b"".join(old_lines[i:j]).hex(),after_hex=b"".join(new_lines[k:l]).hex()))
  rebuilt=prior[name]
  for edit in reversed(edits):
   before,after=bytes.fromhex(edit["before_hex"]),bytes.fromhex(edit["after_hex"]);at=edit["old_offset"]
   need(rebuilt[at:at+len(before)]==before,"entire forward original root hunk");rebuilt=rebuilt[:at]+after+rebuilt[at+len(before):]
  need(rebuilt==a[name],"complete actual root reconstruction")
  for edit in reversed(edits):
   before,after=bytes.fromhex(edit["before_hex"]),bytes.fromhex(edit["after_hex"]);at=edit["new_offset"]
   need(rebuilt[at:at+len(after)]==after,"entire inverse actual root hunk");rebuilt=rebuilt[:at]+before+rebuilt[at+len(after):]
  need(rebuilt==prior[name],"every original root byte retained in complete source inverse")
  inverses[name]=dict(original_sha256=sha(prior[name]),actual_sha256=sha(a[name]),original_bytes=len(prior[name]),actual_bytes=len(a[name]),edits=edits,whole_forward_and_inverse_exact=True)
 case_bytes=(repo/"tests/f64_grad_factory_control/cases.py").read_bytes()
 need(sha(case_bytes)=="98815158743996c1d99e6de5ad6bea7325b111074de8405eb5248bc0edfb0e41","entire original exact public97 case and census")
 return dict(status="PASS_EXACT_ORIGINAL_F64_FACTORY13_SOURCE_DOMAIN",complete_original13_roots=dict(unchanged=fixed,changed=changed),complete_original_and_actual_declaration_inverses=inverses,complete_original_case_source_sha256=sha(case_bytes),basic=basics,complete_header_word_def_use=work_header_source,predicates=predicates,queries=results,complete_current_positive_public_lookup_proof=lookup_proof,wire_constructor=wire,release_family_partitions=releases,all84_descriptor_words=True,original1124_native_numerical_checks_still_required=True,numerical_qualification=False)

def admit(inputs,source):
 import base64,gzip,sys,types
 from pathlib import Path
 here=Path(__file__).resolve().parent;repo=here.parents[1];readset={}
 def read(path,pin=None):
  path=Path(path);raw=inputs.bind(path,pin)
  need(str(path)not in readset or readset[str(path)]==raw,"same whole helper bytes on repeated read")
  readset[str(path)]=raw;return raw
 def load(path,raw,name):
  module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
  exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__);return module
 need(len(source)==13054963 and sha(source)=="5d582fd8071689102005a5e6bf3da3d7c0f80538e23956238986bacf8d937379","whole frozen current3950 source")
 original=read(here/"basis-current-source-proof.py","4d09b9d3562d19dfd7e23b193a207afe0df79c77bca7f2faabec6a9059adf5f7")
 inverse=json.loads(read(here/"current-source-proof-inverse.json"));current=read(Path(__file__).resolve())
 need(sha(current)==inverse["derived_sha256"]and sha(original)==inverse["original_sha256"],"whole independently executed source-proof endpoints")
 tail=inverse["appended_suffix"].encode();need(current.endswith(tail),"only the explicit complete physical-admission suffix")
 restored=current[:-len(tail)]
 for edit in reversed(inverse["replacements"]):
  before,after=edit["before"].encode(),edit["after"].encode()
  need(restored.count(after)==1,"one complete original proof locator inverse");restored=restored.replace(after,before,1)
 need(restored==original,"every original actual proof assertion and all256 partitions retained")
 read(here/"basis-source-contract.json","53e929f0b4daf2a1f618a8abffc07fe1a64b3bf91ff36d627cb0571dfb9c5eac")
 read(here/"cases.py","98815158743996c1d99e6de5ad6bea7325b111074de8405eb5248bc0edfb0e41")
 fe=repo/"tools/current_runtime/retained800_owner_source_domains_v1";basis_path=fe/"basis-fe97/source_domains.py"
 S=load(basis_path,read(basis_path,"6951c70777373d16718cbc0628d09e998abed79a567506fe03edebad2dc6aa72"),"f64_factory_complete_original_fe_guard_basis")
 raw,derivation,P,G,unused_engine=S.package(read)
 canonical=read(repo/"tools/current_runtime/source/runtime.hepta","aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
 previous=gzip.decompress(read(fe/"previous-runtime.hepta.gz"))
 need(len(previous)==11423800 and sha(previous)=="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2","whole original3632 source remains exact")
 a,h,prior=S.functions(source),S.functions(canonical),S.functions(previous)
 need(len(a)==3950 and len(h)==800 and len(prior)==3632,"all complete source denominators")
 owner=json.loads(raw["owner-contract.json"]);tombstone=json.loads(raw["tombstone-contract.json"])
 engine_path=fe/"joint_engine.py"
 E=load(engine_path,read(engine_path,"96c8f2c842f1a1246ff0e5ce8d2346c8860598bb78641ae2ffc4e95d9ef9f70f"),"f64_factory_exact_current_owner_domain")
 capture=dict(actual={name:dict(body=body.decode())for name,body in a.items()},fe_names=S.selected_names(owner,tombstone),fe_contract=owner,tombstone_contract=tombstone)
 E.configure(capture,h,G,P)
 api_path=repo/"tools/current_runtime/successor_admission/command_domains_v1/api.py"
 api=load(api_path,read(api_path),"f64_factory_complete_current_public_lookup");CM,CC,CG,contents=api.load(read)
 lookup=CM["lookup"].prove(a,h,CG)
 proof=prove(a,prior,h,E,G,P,repo,lookup)
 need(proof["status"]=="PASS_EXACT_ORIGINAL_F64_FACTORY13_SOURCE_DOMAIN"and len(proof["release_family_partitions"])==256 and len(proof["complete_original13_roots"]["unchanged"])==9 and len(proof["complete_original13_roots"]["changed"])==4,"all source obligations actually executed")
 for path,expected in readset.items():need(inputs.bind(Path(path))==expected,"all complete source proof inputs remain unchanged")
 complete=(json.dumps(proof,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
 compressed=gzip.compress(complete,mtime=0);need(gzip.decompress(compressed)==complete,"lossless complete source proof representation")
 return dict(schema="heptatorch.original-F64-factory.current13-source-domain.v1",status=proof["status"],original_roots=13,unchanged_roots=9,changed_roots=4,original_family_release_partitions=256,
  all_original_assertions_and_source_inverses_preserved=True,all84_descriptor_words_checked=True,old_source_qualification_not_transferred=True,
  whole_guard_derivation=derivation,complete_proof=dict(encoding="base64-gzip",raw_bytes=len(complete),raw_sha256=sha(complete),compressed_bytes=len(compressed),compressed_sha256=sha(compressed),data=base64.b64encode(compressed).decode(),complete_lossless_roundtrip=True),
  original_case_or_expected_values_modified=False,native_execution_performed=False,numerical_qualification=False)
