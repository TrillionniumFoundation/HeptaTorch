"""Bind numeric485 to actual2019 source; all numerical and physical predicates remain original."""
import hashlib, importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
CORE={"predicate_bits":"0d7aea5376ba7f5c543bb75fef997d8dc51820a526b84390f664e4a712ab78e7","predicate_layout":"f9a17d456d082508b59798cbc782dd58f418268ede470b6d1fc1e7e71317865f","predicate_tensor":"e3778e86470d700ebc0cc5b72617fcff0febef374cef98feb7ab23a857401d9e"}
ROUTES=(("predicate_command",139,"floating_arg_axis_previous_command"),("floating_arg_axis_previous_command",138,"count_nonzero_previous_command"),("count_nonzero_previous_command",136,"integral_scan_axis_previous_command"),("integral_scan_axis_previous_command",132,"integral_arg_axis_previous_command"),("integral_arg_axis_previous_command",131,"integral_extrema_axis_previous_command"),("integral_extrema_axis_previous_command",130,"integral_axis_previous_command"))
def need(ok,label):
    if not ok:raise ValueError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def restore(source,bind):
    bind(Path(__file__).resolve())
    path=ROOT/"tests/common2019_sum_f32_v1/source_binding.py"
    raw=bind(path,"650cd15ff37432c8ee317e89a5bcda22b9e3073fdbf1794a352833e76345da35")
    spec=importlib.util.spec_from_file_location("numeric485_complete_source_inverse",path)
    m=importlib.util.module_from_spec(spec);exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    restored,complete=m.restore_canonical(source,bind)
    _,actual=m.functions(source,2019);_,original=m.functions(restored,800)
    for name,pin in CORE.items():
        need(actual[name]==original[name] and sha(actual[name])==pin,"whole original numerical function "+name)
    route_proof=[]
    for name,opcode,next_name in ROUTES:
        v="code" if opcode==138 else "axis_command"
        target="count(input,reply,s,at,out,extent)" if opcode==138 else "axis_start(input,reply,s,at,out,opcode)"
        prefix=(f"fn {name}(input:readbuf,reply:mutbuf,s:mutbuf,at:u64,out:u64,extent:u64) -> (u64) effects(read,write,trap) entry(route)\n"
          "block route(input:readbuf,reply:mutbuf,s:mutbuf,at:u64,out:u64,extent:u64)\n"
          '  opcode:u64 = call(input,at) {"function":"getr"}\n'
          f'  {v}:u64 = const() {{"value":{opcode}}}\n'
          f"  selected:bool = compare.eq(opcode,{v})\n"
          f"  branch selected {target} previous(input,reply,s,at,out,extent)\n").encode()
        previous=("block previous(ip:readbuf,rp:mutbuf,sp:mutbuf,ap:u64,op:u64,ep:u64)\n"
          f'  previous_result:u64 = call(ip,rp,sp,ap,op,ep) {{"function":"{next_name}"}}\n'
          "  ret(previous_result)\n").encode()
        body=actual[name]
        need(body.startswith(prefix) and body.count(previous)==1,"exact read-only selector and same-argument delegation "+name)
        need(opcode not in range(120,125),"new opcode cannot shadow original five predicates")
        route_proof.append(dict(function=name,sha256=sha(body),excluded_opcode=opcode,previous=next_name,all_six_arguments_in_order=True))
    last=actual["integral_axis_previous_command"]
    renamed=m.rename(last,"integral_axis_previous_command","predicate_command")
    insertion=('  abi:u64 = const() {"value":129}\n'
      "  match:bool = compare.eq(v6,abi)\n"
      "  branch match abi_command(v0,v1,v2,v3,v4,v6) previous(v0,v1,v2,v3,v4,v5,v6,predicate_admitted)\n"
      "block abi_command(ar:readbuf,ao:mutbuf,as0:mutbuf,ai:u64,ac:u64,ak:u64)\n"
      '  aa:u64 = call(ar,ao,as0,ai,ac,ak) {"function":"opt_in_unsqueeze_command"}\n'
      "  ret(aa)\n"
      "block previous(pr:readbuf,po:mutbuf,ps:mutbuf,pi:u64,pc:u64,pn:u64,pk:u64,pb:bool)\n"
      "  branch pb b1(pr,po,ps,pi,pc,pn,pk) b2(pr,po,ps,pi,pc,pn)\n").encode()
    old=b"  branch predicate_admitted b1(v0,v1,v2,v3,v4,v5,v6) b2(v0,v1,v2,v3,v4,v5)\n"
    need(renamed.count(insertion)==1,"single explicit opcode129 extension")
    need(renamed.replace(insertion,old,1)==original["predicate_command"],"whole original predicate dispatcher exact inverse")
    return restored,dict(schema="heptatorch.numeric485.actual2019.source-relation.v1",source_sha256=sha(source),restored_source_sha256=sha(restored),complete_current_to800=complete,unchanged_numerical_functions=CORE,dispatcher_routes=route_proof,final_opcode129_whole_original_inverse_exact=True,original_opcodes=[120,121,122,123,124],numerical_expectations_changed=False,physical_Owner_predicates_changed=False,source_relation_only=True,native_executed=False,runtime_qualification_transferred=False)
