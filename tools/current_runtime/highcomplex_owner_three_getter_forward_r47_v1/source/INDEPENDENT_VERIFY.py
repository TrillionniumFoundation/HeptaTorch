"""Independent typed whole-call refinement. The HIA body is changed; original VM primitives are not."""
import copy,hashlib,re
NAMES={"r45_leaf_view_getw":"alpha_view_partition_r40_v1","f64selection_state_word_v1":"scan3920v1_03","f64selection_low_state_word_r43_v1":"scan3920v1_01"}
CANONICAL=dict(bytes=795,sha256="2f6a7b7f74b8c36a49e439d4760e03c9bdae8cd0e150471bb8a2bea945a4c317")
DEPS={"object_address":dict(bytes=594,sha256="d81b2dd7c3659a804836ea9980d4bc10faece869f2234872076b748082e6212c"),"so_data_base":dict(bytes=227,sha256="e01481f439eb4446995d12b0948145b7832d7ecaf870333bd5b50565761e57d5"),"so_uget":dict(bytes=813,sha256="a8edf70b7ac20e2aff3d29f13c7a39859df14a2a640863ee302afc8feda1e1c4")}
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def verify(S):
 need(S["schema"]=="r47.highcomplex-owner-three-getter-forwarders.v1","component schema")
 need(set(S["functions"])==set(NAMES)and set(S["owners"])==set(NAMES.values()),"complete exact function/owner domain")
 canon=S["canonical"];need(ident(canon)==CANONICAL and pin(canon["whole_utf8"].encode())==CANONICAL and canon["name"]=="getw"and canon["provider"]=="scan3920v1_00","whole unchanged canonical provider")
 need(set(S["dependencies"])==set(DEPS),"complete read closure")
 for n,p in DEPS.items():
  e=S["dependencies"][n];need(e["name"]==n and e["pin"]==p and pin(e["whole_utf8"].encode())==p,"whole exact physical read dependency")
 rows=[]
 for name,owner in NAMES.items():
  e=S["functions"][name];need(e["owner"]==owner,"same owner")
  old=e["before"]["whole_utf8"];new=e["after"]["whole_utf8"]
  need(pin(old.encode())==ident(e["before"])and pin(new.encode())==ident(e["after"]),"whole bodies")
  oldhead=old.splitlines()[0];newhead=new.splitlines()[0]
  expected_head="fn "+name+"(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)"
  need(oldhead==newhead==expected_head,"complete same typed ABI and entry")
  need(re.sub(r"^fn \w+\(","fn getw(",old,count=1)==canon["whole_utf8"],"entire old body equals canonical modulo one function-name token")
  expected=expected_head+'\nblock b0(v0:mutbuf,v1:u64)\n  v2:u64 = call(v0,v1) {"function":"getw"}\n  ret(v2)\nend\n'
  need(new==expected,"only typed direct call with identical ordered arguments and result")
  need(e["exact_edits"]==[dict(offset=0,before_utf8=old,after_utf8=new)],"complete one-span function inverse")
  rows.append(dict(name=name,owner=owner,before=ident(e["before"]),after=ident(e["after"]),canonical=CANONICAL,same_argument_order=True,same_result=True,same_effects=True,unchanged_physical_byte_read_sequence=True,one_additional_full_HIA_call=True,native_stack_requires_original_gate=True))
 need(S["expected_deltas"]==dict(functions=0,blocks=-9,instructions=-39,scan3920v1_01_signatures=1,all_other_owner_signatures=0,clients_changed=0),"exact source deltas")
 return dict(schema="r47.three-getter-complete-call-refinement.v1",rows=rows,full_HIA_equivalence="One wrapper call followed by the exact same complete function body; all physical reads, arithmetic, return/trap order remain unchanged.",primitive_whitelist_modified=False,Owner_checks_modified=False,native_resource_qualification=False)
def negative_controls(S):
 mutants=[]
 def add(label,change):
  x=copy.deepcopy(S);change(x);mutants.append((label,x))
 name="r45_leaf_view_getw"
 def body_mutation(x,side,a,b):
  e=x["functions"][name][side];raw=e["whole_utf8"].replace(a,b,1);e.update(pin(raw.encode()),whole_utf8=raw)
 add("different ordered arguments",lambda x:body_mutation(x,"after","call(v0,v1)","call(v1,v0)"))
 add("different return",lambda x:body_mutation(x,"after","ret(v2)","ret(v1)"))
 add("different callee",lambda x:body_mutation(x,"after",'"function":"getw"','"function":"so_uget"'))
 add("different old read count",lambda x:body_mutation(x,"before",'"value":8','"value":7'))
 add("different effects",lambda x:body_mutation(x,"after","effects(read,write,trap)","effects(read)"))
 add("wrong provider",lambda x:x["canonical"].update(provider="scan3920v1_01"))
 add("wrong owner",lambda x:x["functions"][name].update(owner="scan3920v1_01"))
 add("missing complete function",lambda x:x["functions"].pop("f64selection_state_word_v1"))
 result=[]
 for label,mutant in mutants:
  try:verify(mutant)
  except (AssertionError,KeyError,TypeError,ValueError)as e:result.append(dict(name=label,rejected=True,error=type(e).__name__,message=str(e)))
  else:raise AssertionError("semantic mutation not rejected "+label)
 need(len(result)==8,"all declared structural negatives")
 return result
