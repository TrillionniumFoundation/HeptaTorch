"""Exact namespace projection to original pinned Owner VM read primitives.
The complete dptr HIA is retained unless the live end equals the cached end.
Ordinary Owner/gradient HIA is never shortcut. Full virtual traces are retained.
"""
import hashlib,json,marshal,re,types
VM_PIN={"bytes":16098,"sha256":"cb9740d5d275e52399b8c7a82809b6069138617bfca3acf2ab336f02f04fccf3"}
EXPECTED={"runtime__r43_local_getw_alpha_f64_partition_r39_v1":{"name":"r43_local_getw_alpha_f64_partition_r39_v1","canonical":"getw","source_pin":{"bytes":832,"sha256":"8ab673d40e54281fa40091dfc2eefa0aa83b12c94c001dcb1da1a7882189c260"}},"runtime__r43_local_getw_alpha_view_partition_r40_v1_extra_1":{"name":"r43_local_getw_alpha_view_partition_r40_v1_extra_1","canonical":"getw","source_pin":{"bytes":841,"sha256":"510ee6d98f47d8b5a38c68d278c2f092a99f2fb87b56ac65de5e5b55d64120ea"}},"runtime__r43_local_getw_f32_f64_fill_joint_partition_r40_v1":{"name":"r43_local_getw_f32_f64_fill_joint_partition_r40_v1","canonical":"getw","source_pin":{"bytes":841,"sha256":"12ca6e81048cf70edd9da1a6feed7e655a7a9722fb421f8646be24af552456bf"}},"runtime__r43_local_getw_f32_f64_fill_joint_partition_r40_v1_extra_1":{"name":"r43_local_getw_f32_f64_fill_joint_partition_r40_v1_extra_1","canonical":"getw","source_pin":{"bytes":849,"sha256":"fbe431f480ab1f3130b7b77d26dcf37538bffd030ada4d3ba30a443496aa57ac"}},"runtime__r43_local_getw_f64_bcast_union_r38_v1":{"name":"r43_local_getw_f64_bcast_union_r38_v1","canonical":"getw","source_pin":{"bytes":828,"sha256":"1d9c9688283e3e1f52bacca930020ef0d8a2d7dbe0cf918abd02d4ed11302fc6"}},"runtime__r43_local_getw_f64_view_dag_low_v1":{"name":"r43_local_getw_f64_view_dag_low_v1","canonical":"getw","source_pin":{"bytes":825,"sha256":"4fe83dcda5077eafa0e3be3640f8e2bde936ab88a2c1d1d977a817eb9304f46e"}},"runtime__r43_local_getw_integration3941_partition_r40_v1":{"name":"r43_local_getw_integration3941_partition_r40_v1","canonical":"getw","source_pin":{"bytes":838,"sha256":"e220e907d93c74d3cc9ade5c3af5edac82a600c1b1f720bbd25449ba9677a4cd"}},"runtime__r43_local_getw_resize_inplace_storage_v1":{"name":"r43_local_getw_resize_inplace_storage_v1","canonical":"getw","source_pin":{"bytes":831,"sha256":"21a7e20fd1aad3181d483451cf4e11ac9446109f758fb293fcd9e04a526c78de"}},"runtime__r43_local_getw_scan3920v1_02":{"name":"r43_local_getw_scan3920v1_02","canonical":"getw","source_pin":{"bytes":819,"sha256":"bf844587c67ec0b2ee02014b2d3f3cd7aba672fce1a86cbc21c720c005520b4c"}},"runtime__r43_local_getw_scan3920v1_04":{"name":"r43_local_getw_scan3920v1_04","canonical":"getw","source_pin":{"bytes":819,"sha256":"cfe89b2a2db3cbbe8ae10403ec124900a606b4de8c594cc0d9c6e32bdc1436a2"}},"runtime__r43_local_getw_scan3920v1_05":{"name":"r43_local_getw_scan3920v1_05","canonical":"getw","source_pin":{"bytes":819,"sha256":"d05fd0ef5190c758604c7e90548ac60d3525ea0a05ac1cae10510e3c308c5ea2"}},"runtime__r43_local_getw_scan3920v1_06":{"name":"r43_local_getw_scan3920v1_06","canonical":"getw","source_pin":{"bytes":819,"sha256":"f473f7be19e7660097be726aff600cdd628a687d1235a1a8a60492be26b58b5b"}},"runtime__r43_local_getw_scan3920v1_07":{"name":"r43_local_getw_scan3920v1_07","canonical":"getw","source_pin":{"bytes":819,"sha256":"a5d49e986a40f4584a44b527ffdc28692d7fe3e0bb8be82d058590d0c5e077b8"}},"runtime__r43_local_getw_scan3920v1_08":{"name":"r43_local_getw_scan3920v1_08","canonical":"getw","source_pin":{"bytes":819,"sha256":"594cb3847420d4f5f3c4c37e27ef89aea8b00e4a2bbad7d31202b3caac7005ad"}},"runtime__r43_local_getw_scan3920v1_09":{"name":"r43_local_getw_scan3920v1_09","canonical":"getw","source_pin":{"bytes":819,"sha256":"c1de4ef956bf57a111928846369d084abbd0bdd0d9786c73c35cc1e3e838b64a"}},"runtime__r43_local_getw_scan3920v1_10":{"name":"r43_local_getw_scan3920v1_10","canonical":"getw","source_pin":{"bytes":819,"sha256":"84fa0a7bbca7b06c0618327f53ca9e34a692fcbc80382f2d3ec95cc039c49ef1"}},"runtime__r43_local_getw_scan3920v1_11":{"name":"r43_local_getw_scan3920v1_11","canonical":"getw","source_pin":{"bytes":819,"sha256":"558488a9405412d9dd3f1eb469ad91dd433ce175b7f70033e844904d72e63fcd"}},"runtime__r43_local_getw_scan3920v1_12":{"name":"r43_local_getw_scan3920v1_12","canonical":"getw","source_pin":{"bytes":819,"sha256":"021e4a6d0f2a795a10d16b019a550b3cbeee9aa16c3a52ea8259d41f3642f0b0"}},"runtime__r43_local_getw_scan3920v1_13":{"name":"r43_local_getw_scan3920v1_13","canonical":"getw","source_pin":{"bytes":819,"sha256":"44714dcdd2d769c4d4d5ca9e03c504181d843a5968f691ffc8c7d1f44c4fae98"}},"runtime__r43_local_getw_scan3920v1_14":{"name":"r43_local_getw_scan3920v1_14","canonical":"getw","source_pin":{"bytes":819,"sha256":"00245417782ba756621c0fea4cebcc8370ca4cbe697a4727cb7db9932a0c116f"}},"runtime__r43_local_getw_scan3920v1_15":{"name":"r43_local_getw_scan3920v1_15","canonical":"getw","source_pin":{"bytes":819,"sha256":"7e1e8b00c59a9d26ddd4445b41aa4140cbaccd0e9b63a30aa109e5eccbdcdd62"}},"runtime__r43_local_getw_scan3920v1_16":{"name":"r43_local_getw_scan3920v1_16","canonical":"getw","source_pin":{"bytes":819,"sha256":"cd88fd1f48c97685de39ebd716e1ebac5141cb3908946b3360350f9cf53dc7f1"}},"runtime__r43_local_getw_scan3920v1_17":{"name":"r43_local_getw_scan3920v1_17","canonical":"getw","source_pin":{"bytes":819,"sha256":"c41c85aa2026b3df103c41e7a44c972e6b2da9444169a45da8f5fd76c924df44"}},"runtime__r43_local_getw_scan3920v1_19":{"name":"r43_local_getw_scan3920v1_19","canonical":"getw","source_pin":{"bytes":819,"sha256":"f0bd71b6b95dec99c5c552e11948a4ac24e8b254faae4e5b46ac23575c32a1ca"}},"runtime__r43_local_getw_scan3920v1_20":{"name":"r43_local_getw_scan3920v1_20","canonical":"getw","source_pin":{"bytes":819,"sha256":"3c53bc83cd3047d3420217cb11cc78e83611418cb25def3c23127ac2bc63a612"}},"runtime__r43_local_getw_scan3920v1_21":{"name":"r43_local_getw_scan3920v1_21","canonical":"getw","source_pin":{"bytes":819,"sha256":"834df4a04ba42698b816410804bca0b7a44e6b2e80819848b03d84a8888d91f0"}},"runtime__r43_local_getw_scan3920v1_23":{"name":"r43_local_getw_scan3920v1_23","canonical":"getw","source_pin":{"bytes":819,"sha256":"797fef02d817435628dd26225ef8f634883a614ff16e4db533f0835cde4cd1e6"}},"runtime__r43_local_getw_scan3920v1_24":{"name":"r43_local_getw_scan3920v1_24","canonical":"getw","source_pin":{"bytes":819,"sha256":"f6dd1f466552e916e1da6f6987454a5dc27d5ad768daa9cc2239903c13cc3f37"}},"runtime__r43_local_getw_scan3920v1_25":{"name":"r43_local_getw_scan3920v1_25","canonical":"getw","source_pin":{"bytes":819,"sha256":"c15d9ca4100a97a98c74c9b392935290e2a5052563e4ceba71ad7dbd780ef160"}},"runtime__r43_local_getw_scan3920v1_26":{"name":"r43_local_getw_scan3920v1_26","canonical":"getw","source_pin":{"bytes":819,"sha256":"be03885cc1c2cab23ebade4003153601c127d2b190eccb0190b46aadf75b44d0"}},"runtime__r43_local_getw_scan3920v1_27":{"name":"r43_local_getw_scan3920v1_27","canonical":"getw","source_pin":{"bytes":819,"sha256":"ec7fbdac39a59db590b5dc837c6cf4862bd4492c8db19d85e967cfc73d45158d"}},"runtime__r43_local_getw_silu_inplace_f32_forward_v1":{"name":"r43_local_getw_silu_inplace_f32_forward_v1","canonical":"getw","source_pin":{"bytes":833,"sha256":"fc34cf1a0c9a47dd36ca93417394e8bde3d773521f930ddefcc538d011873d47"}},"runtime__getw":{"name":"getw","canonical":"getw","source_pin":{"bytes":795,"sha256":"2f6a7b7f74b8c36a49e439d4760e03c9bdae8cd0e150471bb8a2bea945a4c317"}},"runtime__so_uget":{"name":"so_uget","canonical":"so_uget","source_pin":{"bytes":813,"sha256":"a8edf70b7ac20e2aff3d29f13c7a39859df14a2a640863ee302afc8feda1e1c4"}},"runtime__selfmul_getw_capacity_pub4_v1":{"name":"selfmul_getw_capacity_pub4_v1","canonical":"getw","source_pin":{"bytes":820,"sha256":"0dc86a2518c2a6129f02995b8dbd86d16311efa1a80a0382be251877b3bc0a4b"}},"runtime__dptr":{"name":"dptr","canonical":"dptr","source_pin":{"bytes":475,"sha256":"627f829d54a0c64dd485990989efbcb37d34f56b23d6e6e819dd110f9c12f038"}}}
DEPENDENCIES={"runtime__object_address":{"name":"object_address","pin":{"bytes":594,"sha256":"d81b2dd7c3659a804836ea9980d4bc10faece869f2234872076b748082e6212c"},"whole_utf8":"fn object_address(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf,v1:u64)\n  v2:u64 = const() {\"value\":9223372036854775808}\n  v3:bool = compare.ge(v1,v2)\n  branch v3 b1(v0,v1) b2(v1)\nblock b1(v4:mutbuf,v5:u64)\n  v8:u64 = const() {\"value\":139264}\n  v9:u64 = const() {\"value\":16}\n  v10:u64 = call(v4,v9) {\"function\":\"so_uget\"}\n  v11:u64 = call(v10) {\"function\":\"so_data_base\"}\n  v12:u64 = int.add.wrap(v8,v11)\n  v13:u64 = const() {\"value\":9223372036854775807}\n  v14:u64 = bit.and(v5,v13)\n  v15:u64 = int.add.wrap(v12,v14)\n  ret(v15)\nblock b2(v7:u64)\n  ret(v7)\nend\n"},"runtime__so_data_base":{"name":"so_data_base","pin":{"bytes":227,"sha256":"e01481f439eb4446995d12b0948145b7832d7ecaf870333bd5b50565761e57d5"},"whole_utf8":"fn so_data_base(v0:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:u64)\n  v1:u64 = const() {\"value\":552}\n  v2:u64 = int.mul.wrap(v0,v1)\n  v3:u64 = const() {\"value\":144}\n  v4:u64 = int.add.wrap(v2,v3)\n  ret(v4)\nend\n"},"runtime__so_uget":{"name":"so_uget","pin":{"bytes":813,"sha256":"a8edf70b7ac20e2aff3d29f13c7a39859df14a2a640863ee302afc8feda1e1c4"},"whole_utf8":"fn so_uget(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf,v1:u64)\n  v2:u64 = const() {\"value\":0}\n  jump b1(v0,v1,v2,v2)\nblock b1(v3:mutbuf,v4:u64,v5:u64,v6:u64)\n  v7:u64 = const() {\"value\":8}\n  v8:bool = compare.lt(v6,v7)\n  branch v8 b2(v3,v4,v5,v6) b3(v5)\nblock b2(v9:mutbuf,v10:u64,v11:u64,v12:u64)\n  v17:u64 = const() {\"value\":139264}\n  v18:u64 = int.add.wrap(v17,v10)\n  v19:u64 = int.add.wrap(v18,v12)\n  v20:usize = int.cast(v19) {\"mode\":\"wrap\"}\n  v21:u8 = buffer.load(v9,v20)\n  v22:u64 = int.cast(v21) {\"mode\":\"wrap\"}\n  v23:u64 = const() {\"value\":8}\n  v24:u64 = int.mul.wrap(v12,v23)\n  v25:u64 = int.shl.checked(v22,v24)\n  v26:u64 = bit.or(v11,v25)\n  v27:u64 = const() {\"value\":1}\n  v28:u64 = int.add.wrap(v12,v27)\n  jump b1(v9,v10,v26,v28)\nblock b3(v15:u64)\n  ret(v15)\nend\n"}}
GETW_BODY="fn getw(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf,v1:u64)\n  v2:u64 = call(v0,v1) {\"function\":\"object_address\"}\n  v3:u64 = const() {\"value\":0}\n  jump b1(v0,v2,v3,v3)\nblock b1(v4:mutbuf,v5:u64,v6:u64,v7:u64)\n  v8:u64 = const() {\"value\":8}\n  v9:bool = compare.lt(v7,v8)\n  branch v9 b2(v4,v5,v6,v7) b3(v6)\nblock b2(v10:mutbuf,v11:u64,v12:u64,v13:u64)\n  v18:u64 = int.add.wrap(v11,v13)\n  v19:usize = int.cast(v18) {\"mode\":\"wrap\"}\n  v20:u8 = buffer.load(v10,v19)\n  v21:u64 = int.cast(v20) {\"mode\":\"wrap\"}\n  v22:u64 = const() {\"value\":8}\n  v23:u64 = int.mul.wrap(v13,v22)\n  v24:u64 = int.shl.checked(v21,v23)\n  v25:u64 = bit.or(v12,v24)\n  v26:u64 = const() {\"value\":1}\n  v27:u64 = int.add.wrap(v13,v26)\n  jump b1(v10,v11,v25,v27)\nblock b3(v16:u64)\n  ret(v16)\nend\n"
DPTR_BODY="fn dptr(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf,v1:u64)\n  v2:u64 = const() {\"value\":4096}\n  v3:u64 = const() {\"value\":8}\n  v4:u64 = int.shr.checked(v1,v3)\n  v5:u64 = int.mul.wrap(v4,v3)\n  v6:u64 = int.add.wrap(v2,v5)\n  v7:u64 = call(v0,v6) {\"function\":\"getw\"}\n  v8:u64 = const() {\"value\":255}\n  v9:u64 = bit.and(v1,v8)\n  v10:u64 = const() {\"value\":672}\n  v11:u64 = int.mul.wrap(v9,v10)\n  v12:u64 = int.add.wrap(v7,v11)\n  ret(v12)\nend\n"
MASK=(1<<64)-1
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def code_map(V):return{n:getattr(V.VM,n).__code__ for n in("call","get","physical","address","node_pointer","parse")}
def restore_body(alias,functions,rows):
 need(alias in functions and alias in rows,"explicit source and alias row")
 row=rows[alias];need(alias==row["context"]+"__"+row["name"],"complete exact namespace identity")
 original=row["whole_utf8"];need(pin(original.encode())==row["pin"],"whole original body")
 expected_head="fn "+alias+"(";head="fn "+row["name"]+"("
 text=functions[alias];need(text.startswith(expected_head),"one exact function header")
 inverse={}
 for call in row["calls"]:
  target=call["context"]+"__"+call["name"];need(target in functions and target in rows,"same frozen callee universe")
  if target in inverse:need(inverse[target]==call["name"],"one exact callee identity")
  inverse[target]=call["name"]
 text=head+text[len(expected_head):];found=re.findall(r'"function":"([^"]+)"',text)
 need(set(found)==set(inverse),"all actual call attributes declared")
 text=re.sub(r'"function":"([^"]+)"',lambda m:'"function":"'+inverse[m[1]]+'"',text)
 need(text==original,"whole alias/callee inverse")
 return original,dict(alias=alias,context=row["context"],name=row["name"],original=pin(original.encode()),aliased=pin(functions[alias].encode()),whole_original_utf8=original,whole_aliased_utf8=functions[alias],callee_inverse=inverse)
class Engine:
 def __init__(self,V,raw,functions,rows):
  need(pin(raw)==VM_PIN,"full unchanged original interpreter")
  need(V.PRIMITIVES["getw"]==pin(GETW_BODY.encode()),"exact approved getw body")
  need(V.PRIMITIVES["so_uget"]==DEPENDENCIES["runtime__so_uget"]["pin"],"exact approved Owner reader")
  self.V=V;self.functions=functions;self.rows=rows;self.before_code=code_map(V)
  self.bound={};self.relations={};self.fast={};self.fallback={};self.views={}
  for alias,record in EXPECTED.items():
   body,relation=restore_body(alias,functions,rows)
   need(rows[alias]["context"]=="runtime"and rows[alias]["name"]==record["name"]and pin(body.encode())==record["source_pin"],"only fixed full primitive names")
   if record["canonical"]=="getw":
    prefix="fn "+record["name"]+"(";need(body.startswith(prefix),"fixed reader header")
    canonical="fn getw("+body[len(prefix):];need(canonical==GETW_BODY,"whole reader differs only by its declared name")
   elif record["canonical"]=="so_uget":need(body==DEPENDENCIES["runtime__so_uget"]["whole_utf8"],"whole exact Owner reader")
   else:need(record["canonical"]=="dptr"and body==DPTR_BODY and pin(body.encode())==V.PRIMITIVES["dptr"],"whole exact original descriptor primitive")
   self.bound[alias]=functions[alias];self.relations[alias]=relation
  for alias,record in DEPENDENCIES.items():
   body,relation=restore_body(alias,functions,rows)
   need(body==record["whole_utf8"]and pin(body.encode())==record["pin"],"complete frozen address dependency")
   self.bound[alias]=functions[alias];self.relations[alias]=relation
  # Constructor allocation may change the end after VM.__init__. Such states
  # execute the full dptr HIA; only an equal live end permits the original VM primitive.
  need(self.relations["runtime__dptr"]["original"]==V.PRIMITIVES["dptr"],"unchanged full dptr source")
  self.steps_plain=21;self.steps_pool=41;self.steps_owner=19;self.steps_dptr=22
 def dispatch(self,vm,name,args,ordinary):
  if name not in EXPECTED:return ordinary(name,args)
  canonical=EXPECTED[name]["canonical"];keys=(name,*DEPENDENCIES)
  if canonical=="dptr":keys+=("runtime__getw",)
  for key in keys:need(vm.functions.get(key)==self.bound[key],"immutable full primitive/dependency at invocation")
  self.views[id(vm.functions)]=vm.functions
  eligible=type(args)is list and len(args)==2 and type(args[0])is int and args[0]==1 and type(args[1])is int and 0<=args[1]<=MASK
  pool=False;at=None
  if eligible:
   off=args[1]
   if canonical=="dptr":
    eligible=type(vm.end)is int and 0<=off<vm.end<=262144 and len(vm.memory)>=16
    eligible=eligible and vm.physical(8)==vm.end
    eligible=eligible and all(getattr(type(vm),n)is getattr(self.V.VM,n)for n in("get","physical","address"))
    at=4096+(off>>8)*8;steps=self.steps_dptr;reads=8
   elif canonical=="so_uget":at=139264+off;steps=self.steps_owner;reads=8
   else:
    pool=off>=1<<63
    if pool:
     slots=vm.physical(139280)
     eligible=slots==vm.slots and vm.pool_base==139264+552*slots+144 and vm.pool_base<=MASK
     at=(vm.pool_base+(off&((1<<63)-1)))&MASK
    else:at=off
    steps=self.steps_pool if pool else self.steps_plain;reads=16 if pool else 8
   eligible=eligible and 0<=at<=len(vm.memory)-8 and vm.steps+steps<=2500000
  if not eligible:
   self.fallback[name]=self.fallback.get(name,0)+1
   return ordinary(name,args)
  before_reads=vm.reads;before_steps=vm.steps
  if canonical=="dptr":result=self.V.VM.node_pointer(vm,args[1])
  else:result=self.V.VM.get(vm,args[1],canonical=="so_uget")
  need(vm.reads==before_reads+1 and vm.steps==before_steps,"original primitive counter contract")
  vm.reads+=reads-1;vm.steps+=steps
  chain=[name]
  if canonical=="dptr":chain.extend(("runtime__getw","runtime__object_address"))
  elif canonical=="getw":
   chain.append("runtime__object_address")
   if pool:chain.extend(("runtime__so_uget","runtime__so_data_base"))
  for callee in chain:vm.calls[callee]=vm.calls.get(callee,0)+1
  self.fast[name]=self.fast.get(name,0)+1
  return result
 def finish(self):
  need(code_map(self.V)==self.before_code,"all original VM executable bodies unchanged")
  for mapping in [self.functions,*self.views.values()]:
   for name,text in self.bound.items():need(mapping.get(name)==text,"every bound body unchanged at completion")
  return dict(schema="r47.fp8-exact-original-read-primitive-projection.v2",original_vm=VM_PIN,functions=self.relations,exact_name_table=EXPECTED,original_code_objects={n:pin(marshal.dumps(c))for n,c in self.before_code.items()},fast_calls=dict(self.fast),ordinary_fallback=dict(self.fallback),dynamic_memory_results_or_branch_outcomes_cached=False,ordinary_owner_or_gradient_function_shortcut=False,dptr_full_HIA_retained=False,dptr_full_HIA_fallback_retained=True,dptr_fast_requires_live_end_equal_cached_end=True,dptr_full_HIA_steps=22,full_HIA_calls_steps_reads_preserved=True,complete_immutable_source_recheck=True)
def boundary(V,raw,functions,rows):
 engine=Engine(V,raw,functions,rows);results=[]
 def original_memory_template():
  b=bytearray((i*17+3)&255 for i in range(180000));b[8:16]=(4).to_bytes(8,"little");b[139280:139288]=(64).to_bytes(8,"little");return b
 immutable_memory_template=bytes(original_memory_template())
 def memory():return bytearray(immutable_memory_template)
 def compare(name,args,label,mutate=None):
  a=V.VM(functions,memory());b=V.VM(functions,memory())
  if mutate is not None:mutate(a);mutate(b)
  original=bytes(a.memory)
  def run(vm,cached):
   try:
    value=engine.dispatch(vm,name,args,lambda n,a:V.VM.call(vm,n,a))if cached else V.VM.call(vm,name,args)
    outcome=dict(value=value)
   except (AssertionError,IndexError,KeyError,TypeError,ValueError)as error:outcome=dict(error=type(error).__name__,message=str(error))
   return outcome
  x=run(a,False);y=run(b,True)
  need(x==y and a.calls==b.calls and a.steps==b.steps and a.reads==b.reads and bytes(a.memory)==bytes(b.memory)==original,"full primitive trace/result/state equality "+label)
  results.append(dict(label=label,function=name,args=args,result=x,calls=a.calls,steps=a.steps,reads=a.reads,owner=pin(original),whole_memory_unchanged=True))
 for alias,record in EXPECTED.items():
  if record["canonical"]=="getw":
   compare(alias,[1,0],"complete fixed alias direct "+alias)
   compare(alias,[1,(1<<63)+1],"complete fixed alias pool "+alias)
  elif record["canonical"]=="so_uget":
   for offset in(0,16,64):compare(alias,[1,offset],"complete Owner offset "+str(offset))
  else:
   for node in(0,1,3):compare(alias,[1,node],"complete descriptor primitive "+str(node))
 for at in(179992,179993,(1<<63)+(180000-174736-8),(1<<64)-1,-1,True,1<<64):compare("runtime__getw",[1,at],"boundary read "+str(at))
 for at in(0,180000-139264-8,180000-139264-7,(1<<64)-139264,-1):compare("runtime__so_uget",[1,at],"boundary Owner read "+str(at))
 compare("runtime__getw",[1,1<<63],"slot mutation forces full HIA",lambda v:v.memory.__setitem__(slice(139280,139288),(65).to_bytes(8,"little")))
 compare("runtime__getw",[1,0],"full original bounded step failure",lambda v:setattr(v,"steps",2499999))
 compare("runtime__getw",[0,0],"nonmatching buffer identifier uses full HIA")
 def equal_end(v,end):
  v.memory[8:16]=end.to_bytes(8,"little");v.end=end
 def near_wrap_page(v):
  v.memory[4096:4104]=(MASK-21).to_bytes(8,"little")
 for node in(0,1,255,256,257,511,512,65535,262143):
  compare("runtime__dptr",[1,node],"exact page/slot split "+str(node),lambda v:equal_end(v,262144))
 compare("runtime__dptr",[1,1],"descriptor final addition wraps",near_wrap_page)
 compare("runtime__dptr",[1,4],"new live descriptor with stale cached end uses full HIA",lambda v:v.memory.__setitem__(slice(8,16),(5).to_bytes(8,"little")))
 compare("runtime__dptr",[1,3],"smaller live end uses full HIA",lambda v:v.memory.__setitem__(slice(8,16),(2).to_bytes(8,"little")))
 for node in(4,262144,MASK,-1,True,1<<64):
  compare("runtime__dptr",[1,node],"original invalid or unguarded descriptor path "+str(node))
 compare("runtime__dptr",[0,1],"nonmatching descriptor buffer uses full HIA")
 compare("runtime__dptr",[1,1],"descriptor original bounded step failure",lambda v:setattr(v,"steps",2499999))
 compare("runtime__dptr",[1,1],"descriptor byte range failure",lambda v:setattr(v,"memory",v.memory[:4100]))
 negative=[]
 def reject(name,operation):
  try:operation()
  except (AssertionError,KeyError,ValueError):negative.append(dict(name=name,detected=True))
  else:raise AssertionError("projection mutation undetected "+name)
 first=next(iter(EXPECTED))
 bad=dict(functions);bad[first]=bad[first].replace("buffer.load","buffer.len",1)
 reject("changed complete read operation",lambda:Engine(V,raw,bad,rows))
 bad=dict(functions);bad[first]=bad[first].replace('{"function":"runtime__object_address"}','{"function":"runtime__so_data_base"}',1)
 reject("changed exact callee",lambda:Engine(V,raw,bad,rows))
 bad=dict(functions);bad["runtime__so_data_base"]=bad["runtime__so_data_base"].replace('"value":552','"value":553',1)
 reject("changed complete dependency",lambda:Engine(V,raw,bad,rows))
 changed=dict(rows);r=dict(changed[first]);r["context"]="unknown";changed[first]=r
 reject("same suffix with wrong exact namespace",lambda:Engine(V,raw,functions,changed))
 e=Engine(V,raw,functions,rows);bad=dict(functions);bad[first]=bad[first]+" "
 vm=V.VM(bad,memory());reject("post-bind read mutation",lambda:e.dispatch(vm,first,[1,0],lambda n,a:V.VM.call(vm,n,a)))
 e=Engine(V,raw,functions,rows);bad=dict(functions);bad["runtime__so_data_base"]+=" "
 vm=V.VM(bad,memory());reject("post-bind dependency mutation",lambda:e.dispatch(vm,"runtime__getw",[1,0],lambda n,a:V.VM.call(vm,n,a)))
 e=Engine(V,raw,functions,rows);e.steps_plain=20
 def wrong_counter():
  a=V.VM(functions,memory());b=V.VM(functions,memory());x=V.VM.call(a,"runtime__getw",[1,0]);y=e.dispatch(b,"runtime__getw",[1,0],lambda n,a:V.VM.call(b,n,a));need(x==y and a.steps==b.steps and a.calls==b.calls and a.reads==b.reads,"complete counter equality")
 reject("wrong virtual step count",wrong_counter)
 bad=dict(functions);bad["runtime__dptr"]=bad["runtime__dptr"].replace('"value":672','"value":673',1)
 reject("changed full descriptor stride primitive",lambda:Engine(V,raw,bad,rows))
 bad=dict(functions);bad["runtime__dptr"]=bad["runtime__dptr"].replace('{"function":"runtime__getw"}','{"function":"runtime__so_uget"}',1)
 reject("changed complete descriptor callee",lambda:Engine(V,raw,bad,rows))
 bad=dict(functions);bad["runtime__selfmul_getw_capacity_pub4_v1"]=bad["runtime__selfmul_getw_capacity_pub4_v1"].replace("buffer.load","buffer.len",1)
 reject("changed full newly enumerated reader alias",lambda:Engine(V,raw,bad,rows))
 e=Engine(V,raw,functions,rows);bad=dict(functions);bad["runtime__dptr"]+=" "
 vm=V.VM(bad,memory());reject("post-bind complete descriptor mutation",lambda:e.dispatch(vm,"runtime__dptr",[1,1],lambda n,a:V.VM.call(vm,n,a)))
 e=Engine(V,raw,functions,rows);bad=dict(functions);bad["runtime__getw"]+=" "
 vm=V.VM(bad,memory());reject("post-bind descriptor read dependency mutation",lambda:e.dispatch(vm,"runtime__dptr",[1,1],lambda n,a:V.VM.call(vm,n,a)))
 e=Engine(V,raw,functions,rows);e.steps_dptr=21
 def wrong_descriptor_counter():
  a=V.VM(functions,memory());b=V.VM(functions,memory());x=V.VM.call(a,"runtime__dptr",[1,1]);y=e.dispatch(b,"runtime__dptr",[1,1],lambda n,a:V.VM.call(b,n,a));need(x==y and a.steps==b.steps and a.calls==b.calls and a.reads==b.reads,"complete descriptor counter equality")
 reject("wrong descriptor virtual block count",wrong_descriptor_counter)
 return dict(schema="r47.fp8-original-primitive-projection-boundary.v2",results=results,negative_controls=negative,projection=engine.finish(),new_function_or_population_removed=False)
