#!/usr/bin/env python3
"""Complete-parent HIA F64 leaf broadcast-gradient producer; no runtime/reference execution."""
import argparse,ast,base64,gzip,hashlib,json,re,stat,sys,types
from pathlib import Path
PARENT=dict(bytes=11161855,sha256="3f534214e1577ff18213972d8291356b902b37ba293bc2e1bdf12fa4d0546c75")
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
CHANGED=("binary","f64binaryad_node_valid","f64binaryad_backward")
ADDED=("f64broadcastad_axis","f64broadcastad_shape","f64broadcastad_sum_to","f64broadcastad_add_leaf","f64broadcastad_computed_leaf")
BOUND={}
AUDIT=dict(process_attempts=0,network_attempts=0)
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path,expected=None):
    path=Path(path).absolute();a=path.lstat()
    need(path.resolve()==path and not path.is_symlink() and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary complete input "+str(path))
    raw=path.read_bytes();b=path.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input "+str(path))
    actual=pin(raw);need(expected is None or actual==expected,"whole frozen input "+str(path))
    need(str(path) not in BOUND or BOUND[str(path)]==actual,"source input identity changed")
    BOUND[str(path)]=actual;return raw
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:stream.write(raw)
    need(path.read_bytes()==raw,"whole output readback "+str(path));return pin(raw)
def save(path,value):return write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def functions(raw):
    need(raw.startswith(HEADER),"unchanged complete HIA header");result={};offset=len(HEADER)
    for m in re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",raw,re.M|re.S):
        name=m[1].decode();need(m.start()==offset and name not in result,"contiguous unique complete functions")
        result[name]=m[0];offset=m.end()
    need(offset==len(raw) and HEADER+b"".join(result.values())==raw,"entire HIA source reconstruction");return result
def module(path,name,expected):
    raw=read(path,expected);value=types.ModuleType(name);value.__file__=str(path);sys.modules[name]=value
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__);return value
def audit(event,args):
    if event in ("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp"):
        AUDIT["process_attempts"]+=1;raise RuntimeError("source-only producer forbids child execution")
    if event.startswith("socket."):
        AUDIT["network_attempts"]+=1;raise RuntimeError("source-only producer forbids network execution")


def exact_function(raw,name):
    source=raw.decode();nodes=[x for x in ast.parse(source).body if isinstance(x,ast.FunctionDef) and x.name==name]
    need(len(nodes)==1,"one complete original admission helper "+name)
    return ast.get_source_segment(source,nodes[0]).encode()

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated checked broadcast-gradient source admission")
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--config",type=Path,required=True);p.add_argument("--config-sha256",required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();config_raw=read(a.config);need(pin(config_raw)["sha256"]==a.config_sha256,"complete frozen source configuration")
    c=json.loads(config_raw);here=Path(__file__).resolve().parent;self_raw=read(Path(__file__).resolve(),c["producer"])
    need(c["schema"]=="heptatorch.f64-broadcast-leaf.source-config.r158.v1","separate bounded broadcast-gradient candidate")
    for name,wanted in c["files"].items():
        need(not Path(name).is_absolute() and ".." not in Path(name).parts,"bounded source input");read(here/name,wanted)
    basis=read(here/"basis-parent-producer.py",c["files"]["basis-parent-producer.py"])
    original_helpers={}
    for name in ("need","pin","read","write","save","functions","module","audit"):
        before=exact_function(basis,name);after=exact_function(self_raw,name)
        need(before==after,"complete original admission utility unchanged "+name);original_helpers[name]=pin(before)
    need(c["oracle_provenance"]["version"]=="2.15.0+cpu" and c["oracle_provenance"]["git_commit"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","exact existing fixed215 wheel source")
    source_raw=read(Path(c["parent_path"]),PARENT);old=functions(source_raw)
    need(len(old)==3400,"whole frozen 3f534 parent")
    sys.addaudithook(audit)
    D=module(here/"derive.py","f64broadcast_r158_frozen_derivation",c["files"]["derive.py"])
    D.need=need;D.pin=pin;D.CHANGED=CHANGED;D.ADDED=ADDED
    D.CHANGES=json.loads(read(here/"changes.json",c["files"]["changes.json"]))
    current,inverses=D.derive(old);result_raw=HEADER+b"".join(current.values())
    checked=functions(result_raw)
    need(D.CHANGES["parent"]==PARENT and D.CHANGES["candidate"]==pin(result_raw),"whole declared parent and candidate source bytes")
    need(len(checked)==3405 and list(checked)==list(old)+list(ADDED) and checked==current,"complete original-order 3400 parent plus five new complete helpers")
    restored=HEADER+b"".join(inverses[n]["original_text"].encode() if n in CHANGED else current[n] for n in old)
    need(restored==source_raw,"entire immediate parent byte inverse")
    def gate(filename,name):return module(here/"gates"/filename,name,c["files"]["gates/"+filename])
    S=gate("basis-source-checker.py","broadcast_r158_original_ssa");A=gate("basis-call-checker.py","broadcast_r158_original_calls")
    P=gate("basis-dense-parser.py","broadcast_r158_original_parser");V=gate("basis-ssa-slot-checker.py","broadcast_r158_original_slots")
    provenance=[]
    for name,body in current.items():
        S.check_function(name,body);highest=V.highest_slot(body);need(highest<=2047,"original native slot bound "+name)
        provenance.append(dict(function=name,before=pin(old[name]) if name in old else None,after=pin(body),changed=name not in old or body!=old[name],highest_ssa_slot=highest))
    parsed=P.parse_source(result_raw)
    need(parsed["definitions"]==current and not parsed["imports"] and not parsed["exports"],"complete original standalone parser")
    calls=A.check_calls({n:b.decode() for n,b in old.items()},{n:b.decode() for n,b in current.items()})
    old_calls=set(x.decode() for name in CHANGED for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',old[name]))
    new_calls=set(x.decode() for name in CHANGED for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',current[name]))
    replaced_leaf={"f64binaryad_add_leaf","f64binaryad_computed_leaf"}
    new_leaf={"f64broadcastad_shape","f64broadcastad_add_leaf","f64broadcastad_computed_leaf"}
    need(new_calls==((old_calls-replaced_leaf)|new_leaf),"only declared broadcast guards and reduction wrappers replace direct leaf calls")
    helper_calls=set(x.decode() for name in ADDED for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',current[name]))
    need(all(current[n]==old[n] for n in old_calls|new_calls|helper_calls if n in old and n not in CHANGED),"all complete existing primitive, layout, geometry and leaf helper bodies unchanged")
    normalized=current["f64binaryad_backward"].replace(b'{"function":"f64broadcastad_add_leaf"}',b'{"function":"f64binaryad_add_leaf"}').replace(b'{"function":"f64broadcastad_computed_leaf"}',b'{"function":"f64binaryad_computed_leaf"}')
    need(normalized==old["f64binaryad_backward"],"entire old backward algebra, Saved checks, order and failure propagation unchanged")
    for name in ("f64broadcastad_axis","f64broadcastad_shape"):
        helpers=set(x.decode() for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',current[name]))
        need(helpers <= {"dptr","getw","f64broadcastad_axis"},"new whole shape predicates perform reads only")
    need(current["f64broadcastad_sum_to"].count(b'{"function":"typed_store"}')==2 and current["f64broadcastad_sum_to"].count(b'{"function":"f64_scalar_binary"}')==1,"bounded zero initialization and original F64 addition only")
    retained=("record_body","f64inplacead_record","f64binaryad_computed_leaf","f64binaryad_sum_computed","f64subad_negate_seed","f64divad_divide_tensor","f64inplacead_leaf_valid","f64inplacead_constant_valid","f64divad_constant_leaf_valid","f64binaryad_add_leaf","release_backward_saved","ranknmmad3128_previous_tensor_row_release","ranknmmad3128_previous_dtype_original_graph_node_release")
    for name in retained:need(current[name]==old[name],"complete original Saved/Version/leaf/release implementation unchanged "+name)
    need(current["f64binaryad_backward"].count(b'{"function":"f64divad_divide_tensor"}')==3,"original fixed215 grad/right and (left/right)/right order")
    need(current["f64binaryad_backward"].count(b'{"function":"f64subad_negate_seed"}')==3,"unchanged both-gradient subtraction/division plus the explicit right-only subtraction seed")
    need(len([x for x in provenance if x["changed"]])==8 and len(old)-len(CHANGED)==3397,"complete unchanged parent population")
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    inverse_pin=save(out/"whole-function-inverses.json",inverses);provenance_pin=save(out/"function-provenance.json",provenance)
    source_pin=write(out/"aggregate.hepta",result_raw);archive=gzip.compress(result_raw,compresslevel=9,mtime=0)
    need(gzip.decompress(archive)==result_raw,"complete candidate gzip round trip")
    archive_pin=write(out/"aggregate.hepta.gz.b64",base64.b64encode(archive)+b"\n")
    for path,wanted in list(BOUND.items()):need(pin(read(Path(path)))==wanted,"every frozen source input reread")
    need(AUDIT==dict(process_attempts=0,network_attempts=0),"source-only admission executed no child or network")
    result=dict(schema="heptatorch.f64-broadcast-leaf.source-admission.r158.v1",status="PASS_FULL3405_SOURCE_AND_COMPLETE_3F534_PARENT_INVERSE",
        parent=PARENT,source=source_pin,parent_functions=3400,functions=3405,changed_functions=list(CHANGED),added_functions=list(ADDED),unchanged_parent_functions=3397,
        whole_parent_inverse_exact=True,whole_function_inverses=inverse_pin,function_provenance=provenance_pin,all_original_SSA_function_checks=3405,
        highest_SSA_slot=max(x["highest_ssa_slot"] for x in provenance),original_call_ABI_and_DAG=calls,strict_original_parser={k:parsed[k] for k in ("functions","blocks","instructions")},
        original_admission_helpers=original_helpers,full_original_record_and_Saved_layouts_unchanged=True,existing_constant_leaf_admission_whole_byte_unchanged=True,
        division_backward_order=dict(left="grad / other",right="(-grad) * ((self / other) / other)",shared_parent="unchanged computed-gradient two-edge accumulation",unrequested_leaf="no derivative computation or accumulation"),
        division_saved_dependencies=dict(left="required exactly when right requires gradients",right="required for either gradient"),
        linear_backward_order=dict(add_single="original add_right block with requested leaf",sub_left="original add_right block without negation",sub_right="negative seed then original sub_right computed-leaf block",both="original add/sub blocks and complete accumulation order"),
        linear_saved_dependencies=dict(left=False,right=False,original_release_block_unchanged=True),
        multiplication_backward_order=dict(left_only="seed * right then original computed_leaf",right_only="seed * left then original computed_leaf",both="unchanged complete original mul_left/mul_right/mul_kind order",unrequested_leaf="no derivative computation or accumulation"),
        multiplication_saved_dependencies=dict(left="exactly when right requires gradients",right="exactly when left requires gradients",freed="original both-Saved-zero predicate",original_record_and_release_byte_unchanged=True),
        no_new_primitive_opcode=True,source_archive=dict(base64=archive_pin,gzip=pin(archive),source=source_pin),
        input_domain=dict(dtype=4,operations=[1,2,3,4],at_least_one_requires_grad=True,leaf_only=True,maximum_rank=4,maximum_input_and_output_numel=256,nonempty_new_broadcast_domain=True,old_same_shape_dispatch_and_leaf_accumulation_unchanged=True,prior_full_gradient_leaf_admission_unchanged=True,entire_existing_constant_leaf_admission_unchanged=True,nonleaf_fallback_unchanged=True),
        broadcast_reduction=dict(ordinary_fixed215_sum_to=True,source_commit=c["oracle_provenance"]["git_commit"],whole_upstream_sources=c["broadcast_contracts"],same_shape_uses_original_leaf_helpers=True,shape_difference_uses_fresh_zero_initialized_sum_then_original_computed_leaf=True,all_same_shape_arithmetic_and_Saved_order_unchanged=True),
        source_contracts=c["contract_provenance"],fixed215_source=c["oracle_provenance"],inputs=BOUND,all_inputs_unchanged=True,audit=AUDIT,
        native_compilation_executed=False,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,default_runtime_promoted=False,full_pytorch_rewrite_complete=False,
        remaining="Independent actual fixed-compiler paired cold and complete original-observer/fixed215 differential validation remain required.")
    save(out/"source-admission.json",result)
    print(json.dumps({k:result[k] for k in ("status","source","functions","changed_functions","added_functions")}),flush=True)
if __name__=="__main__":main()
