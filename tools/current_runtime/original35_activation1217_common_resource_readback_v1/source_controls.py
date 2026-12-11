#!/usr/bin/env python3
"""Actual source-only controls for the new reader and its one coordinator callback.

All Owner/transport fixtures below are explicitly synthetic; no runtime or
resource PASS is granted and no native, Torch or compiler process is started.
"""
import argparse,ast,copy,hashlib,json,lzma,struct,sys,textwrap,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
T=ROOT/"tools/current_runtime"
MARKER=T/"original35_activation1217_common_resources_templates_v1/marker_proof1173.template.py"
MARKER_SHA="f462580925a5eed17e0e4396af445acc9b4382219d9d3feab23cb1204cdc6bc4"
PHYSICAL=T/"original35_activation1217_common_resources_templates_v1/physical_controls.py"
PHYSICAL_SHA="cdf54451f09063ca3b89e0d5905153962c1c5ce2205f638c098c46d12f0547b1"
OWNER=ROOT/"tests/differentiable_view_preserve_resource_review/owner_state.py"
OWNER_SHA="e6459b9545b416a95a42b894094754d617c9b6abf5c20c4e4693fc2351674fb1"
REWRITE=T/"canonical972_admission/metadata/rewrite.py"
REWRITE_SHA="0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
    if not v:raise AssertionError(m)
def load(path,name,digest=None):
    raw=path.read_bytes()
    need(digest is None or sha(raw)==digest,"complete control source: "+str(path))
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m,raw
def dump(path,value):path.write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n")
class Inputs:
    def bind(self,path,expected=None):
        raw=Path(path).read_bytes()
        need(expected is None or sha(raw)==expected,"physical file digest")
        return raw
def inverse(raw,proof):
    need(sha(raw)==proof["derived_sha256"],"whole derivative pin")
    value=raw.decode()
    for edit in reversed(proof["changes"]):
        at=edit["offset"]
        need(value[at:at+len(edit["after"])]==edit["after"],"whole source inverse slice")
        value=value[:at]+edit["before"]+value[at+len(edit["after"]):]
    need(value==proof["original_utf8"] and sha(value.encode())==proof["original_sha256"],
         "complete original inverse")
    return value.encode()
def run(output):
    need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize,"actual CPython3.12 source interpreter")
    output=Path(output).absolute();output.mkdir(parents=True,exist_ok=False)
    reader,reader_raw=load(HERE/"read_record.py","resource1173_control_reader")
    marker,marker_raw=load(MARKER,"resource1173_control_marker",MARKER_SHA)
    physical,physical_raw=load(PHYSICAL,"resource1173_control_physical",PHYSICAL_SHA)
    owner_raw=OWNER.read_bytes();need(sha(owner_raw)==OWNER_SHA,"whole original State")
    inherited=physical.run(marker,owner_raw)
    need(inherited["refusal_count"]==32,"all inherited same-Owner/request physical controls")
    own=json.loads((HERE/"read_record.derivation.json").read_bytes())
    original_reader=inverse(reader_raw,own);reader.reader_inverse(reader_raw,own)
    need(original_reader==(T/"successor_resource_allocation/read_record.py").read_bytes(),
         "whole original reader recovered from explicit source derivative")
    for path in sorted(HERE.glob("*.py")):compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0)
    refusals=[]
    def reject(name,call):
        try:call()
        except (AssertionError,ValueError,KeyError,IndexError,TypeError,struct.error,lzma.LZMAError) as error:
            refusals.append(dict(name=name,error_type=type(error).__name__,message=str(error)));return
        raise AssertionError("invalid source/control admitted: "+name)
    for name,old,new in [
        ("reader-missing-actual-request","record[\"actual_request_operands\"]","{}"),
        ("reader-skip-full-dictionary","canonical(record) == canonical(expected)","True"),
        ("reader-skip-Owner-equality","raw == owner","True"),
        ("reader-allow-extra-record-field","set(record) == set(checked) | EXTRA_RECORD_KEYS","True"),
        ("reader-skip-request-framing","at == len(requests)","True"),
        ("reader-skip-response-framing","at == len(responses)","True"),
        ("reader-skip-source800-replay","runtime.restore_canonical(actual_source, inputs.bind)","(b'', {})")]:
        need(old.encode() in reader_raw,"exact damaged full reader anchor")
        damaged=reader_raw.replace(old.encode(),new.encode(),1)
        reject(name,lambda v=damaged:reader.reader_inverse(v,own))
    bound=owner_raw
    for old,new in ((b"HTVAD003",b"HTSINT02"),(b"HTOVAD03",b"HTOSIN02")):
        need(bound.count(old)==1,"exact original State format tag");bound=bound.replace(old,new,1)
    decoder=types.ModuleType("readback_control_original_State")
    exec(compile(bound,str(OWNER),"exec",dont_inherit=True,optimize=0),decoder.__dict__)
    run_ast=next(n for n in ast.parse(physical_raw).body if isinstance(n,ast.FunctionDef) and n.name=="run")
    fixture_defs=[n for n in run_ast.body if isinstance(n,ast.FunctionDef) and n.name in ("handle","fixture")]
    need({n.name for n in fixture_defs}=={"handle","fixture"},"exact two inherited physical fixture helpers")
    fixture_ns=dict(struct=struct,BASE=139264)
    exec(compile(ast.Module(body=fixture_defs,type_ignores=[]),str(PHYSICAL),"exec",dont_inherit=True,optimize=0),fixture_ns)
    relation={"synthetic_source_only_relation":True};positives=[]
    for role in ("backward","r3"):
        owner,requests,nodes,data=fixture_ns["fixture"](role);owner=bytes(owner)
        raw,record=marker.physical_domain(decoder.State(owner),role,requests,nodes)
        compressed=lzma.compress(raw,preset=0)
        owner_path=output/(role+".owner.xz");owner_path.write_bytes(compressed)
        record.update(owner=dict(path=str(owner_path),bytes=len(raw),sha256=sha(raw),
            compressed_bytes=len(compressed),compressed_sha256=sha(compressed)),case_directory=str(output),
            predicate=relation,no_native_command_added=True,original_numeric_budget_unchanged=True)
        record=reader.canonical(record)
        checked=reader.replay_domain(decoder,marker,record,owner,relation)
        positives.append(dict(role=role,owner_sha256=sha(owner),bytes=len(owner),root=checked["root"]))
        def damaged_record(label,mutator):
            changed=copy.deepcopy(record);mutator(changed)
            reject(role+"-"+label,lambda:reader.replay_domain(decoder,marker,changed,owner,relation))
        for field in ("root","epoch_before","fresh_epoch","max_id","complete_scanned_descriptors","physical_owner_bytes"):
            damaged_record("wrong-"+field,lambda r,k=field:r.__setitem__(k,r[k]+1))
        damaged_record("missing-record-field",lambda r:r.pop("physical_owner_sha256"))
        damaged_record("unknown-record-field",lambda r:r.__setitem__("unbound_extra",True))
        damaged_record("wrong-owner-sha",lambda r:r["owner"].__setitem__("sha256","0"*64))
        damaged_record("wrong-owner-length",lambda r:r["owner"].__setitem__("bytes",len(owner)-1))
        damaged_record("different-source-predicate",lambda r:r.__setitem__("predicate",{}))
        damaged_record("changed-record-raw84Q",lambda r:r["actual_live_descriptors"][0]["raw84Q"].__setitem__(1,0))
        damaged_record("changed-context-root",lambda r:r["context"].__setitem__("root",1))
        damaged_record("changed-page-offset",lambda r:next(iter(r["physical_descriptor_pages"].values())).__setitem__("absolute_byte_offset",0))
        damaged_record("omitted-reachable-parent",lambda r:r.__setitem__("actual_reachable_nodes",[2]))
        damaged_record("changed-actual-request-root",lambda r:r["actual_request_operands"].__setitem__(
            "y" if role=="backward" else "root_tensor",fixture_ns["handle"](1)))
        changed=bytearray(owner);changed[64]=0
        reject(role+"-changed-full-Owner-header",lambda:reader.replay_domain(decoder,marker,record,bytes(changed),relation))
    # Execute the actual unchanged complete-XZ block from main, not a model of it.
    text=reader_raw.decode()
    first=text.index('            row = record["owner"]\n')
    last=text.index('            need(json.loads(inputs.bind(marker_directory',first)
    owner_block=textwrap.dedent(text[first:last])
    need("decoder_xz.eof" in owner_block and "not decoder_xz.unused_data" in owner_block,
         "actual full-XZ production assertions")
    base_record=record;packed=(output/"r3.owner.xz").read_bytes()
    def check_xz(record_value):
        ns=dict(record=record_value,adaptation=output,Path=Path,inputs=Inputs(),
                need=reader.need,lzma=lzma,sha=sha)
        exec(compile(owner_block,"actual-reader-owner-block","exec",dont_inherit=True,optimize=0),ns)
        return ns["owner"]
    need(check_xz(base_record)==owner,"complete original production archive block")
    for field,value in (("bytes",len(owner)-1),("bytes",len(owner)+1),("bytes",0),("bytes",(1<<28)+1),
                        ("compressed_bytes",len(packed)+1),("sha256","0"*64),("compressed_sha256","0"*64)):
        rr=copy.deepcopy(base_record);rr["owner"][field]=value
        reject("archive-"+field+"-"+str(value)[:12],lambda r=rr:check_xz(r))
    for label,value in (("truncated",packed[:-1]),("trailing",packed+b"unbound-tail")):
        path=output/(label+".xz");path.write_bytes(value);rr=copy.deepcopy(base_record)
        rr["owner"].update(path=str(path),compressed_bytes=len(value),compressed_sha256=sha(value))
        reject("archive-"+label,lambda r=rr:check_xz(r))

    transport_root=output/"transport-fixtures";transport_root.mkdir()
    suite_names={"r4":["entry_guards_and_relative_tokens","saved_scalar_and_temporary_lifetime","result_allocation_oom_recovery"],
      "backward":["backward_private_preserve_allocation_oom_recovery"],
      "r3":["tail_release_reuse","preserve_capacity_oom_recovery","tail_then_saved_error_prefix"]}
    image="a"*64;report={"suites":[]};h=fixture_ns["handle"]
    request_body=b"HTORCH03"+struct.pack("<3Q",1,96,0)+struct.pack("<8Q",58,h(2),h(4),0,0,0,0,0)
    response_body=b"HTORSP03"+struct.pack("<3Q",3,1,0)+struct.pack("<4Q",58,0,0,0)
    request=b"HTOWNR01"+struct.pack("<Q",len(request_body))+request_body
    response=b"HTOWNS01"+struct.pack("<Q",len(response_body))+response_body
    for suite,names in suite_names.items():
        rows=[]
        for case in names:
            folder=transport_root/suite/"actual"/case/"transport";folder.mkdir(parents=True)
            ledger=dict(executable_sha256=image,exit_code=0,responses_before_stdin_eof=True,
              frames=1,pid=1729,rows=[dict(frame=1,pid=1729,response_bytes=len(response_body),stdin_open=True)])
            dump(folder/"transport.json",ledger)
            (folder/"requests.frames.bin").write_bytes(request);(folder/"responses.frames.bin").write_bytes(response)
            rows.append(dict(case=case,frames=1,opcodes=[58],requests_sha256=sha(request),responses_sha256=sha(response)))
        report["suites"].append(dict(suite=suite,native_transports=rows))
    streams=reader.replay_transports(transport_root,report,Inputs(),image)
    need(len(streams)==7 and sum(row["frames"] for row in streams.values())==7,"all complete production transport loops")
    case_dir=transport_root/"r3/actual/tail_release_reuse"
    matching=copy.deepcopy(base_record);matching["case_directory"]=str(case_dir)
    need(reader.verify_request(matching,streams)["actual_backward_request_matches"]==1,"actual request-root equality")
    rr=copy.deepcopy(matching);rr["actual_request_operands"]["root_tensor"]=h(1)
    reject("request-root-not-in-recorded-58",lambda:reader.verify_request(rr,streams))
    rr=copy.deepcopy(matching);rr["case_directory"]=str(output)
    reject("request-case-outside-actual-original-seven",lambda:reader.verify_request(rr,streams))
    rr=copy.deepcopy(matching);rr["actual_request_operands"]["unknown"]=0
    reject("request-unknown-operand",lambda:reader.verify_request(rr,streams))
    rr=copy.deepcopy(report);rr["suites"].pop()
    reject("transport-missing-original-children",lambda:reader.replay_transports(transport_root,rr,Inputs(),image))

    first=transport_root/"r4/actual"/suite_names["r4"][0]/"transport"
    def transport_bad(label,file_name,value,row_change=None):
        path=first/file_name;prior=path.read_bytes();modified=copy.deepcopy(report)
        path.write_bytes(value)
        if row_change:modified["suites"][0]["native_transports"][0][row_change]=sha(value)
        try:reject("transport-"+label,lambda:reader.replay_transports(transport_root,modified,Inputs(),image))
        finally:path.write_bytes(prior)
    transport_bad("request-truncated","requests.frames.bin",request[:-1],"requests_sha256")
    transport_bad("request-trailing","requests.frames.bin",request+b"x","requests_sha256")
    transport_bad("request-wrong-magic","requests.frames.bin",b"INVALID0"+request[8:],"requests_sha256")
    transport_bad("response-truncated","responses.frames.bin",response[:-1],"responses_sha256")
    transport_bad("response-trailing","responses.frames.bin",response+b"x","responses_sha256")
    transport_bad("response-wrong-magic","responses.frames.bin",b"INVALID0"+response[8:],"responses_sha256")
    damaged=json.loads((first/"transport.json").read_bytes());damaged["rows"][0]["pid"]+=1
    transport_bad("ledger-pid-mismatch","transport.json",(json.dumps(damaged)+"\n").encode())
    damaged=json.loads((first/"transport.json").read_bytes());damaged["rows"][0]["stdin_open"]=False
    transport_bad("ledger-input-already-closed","transport.json",(json.dumps(damaged)+"\n").encode())
    damaged=json.loads((first/"transport.json").read_bytes());damaged["exit_code"]=1
    transport_bad("nonzero-native-terminal","transport.json",(json.dumps(damaged)+"\n").encode())
    damaged=copy.deepcopy(report);damaged["suites"][0]["native_transports"][0]["opcodes"]=[3]
    reject("transport-different-opcode-census",lambda:reader.replay_transports(transport_root,damaged,Inputs(),image))
    coordinator=ROOT/"tests/qualify_current_runtime.py"
    raw=coordinator.read_bytes()
    need(sha(raw)=="ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618",
         "complete unchanged original coordinator")
    outer=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name=="qualify_resource7")
    source_paths=[Path(__file__).resolve(),HERE/"read_record.py",HERE/"read_record.derivation.json",
                  HERE/"README.md",MARKER,PHYSICAL,OWNER,coordinator,T/"successor_resource_allocation/read_record.py"]
    manifest={str(p):dict(bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for p in source_paths}
    need(len({row["name"] for row in refusals})==len(refusals),"unique declared negative controls")

    result=dict(schema="heptatorch.original35.activation1173.resource-reader-source-controls.v1",
      status="PASS_SOURCE_ONLY_COMPLETE_READER_INVERSE_AND_PHYSICAL_CONTROLS",
      reader_sha256=sha(reader_raw),reader_derivation_sha256=sha((HERE/"read_record.derivation.json").read_bytes()),
      complete_original_reader_inverse=True,original_reader_sha256=reader.ORIGINAL_READER,
      original_coordinator_sha256=sha(raw),original_coordinator_modified=False,
      original_outer_resource_function_ast_sha256=sha(ast.dump(outer,include_attributes=False).encode()),
      local_refusals=len(refusals),refusals=refusals,inherited_physical_refusals=inherited["refusal_count"],
      inherited_physical_controls=inherited,positive_complete_Owner_domains=positives,
      complete_synthetic_transport_pairs=7,complete_synthetic_request_and_response_frames=7,
      original_numeric_OOM_or_deadlines_changed=False,source_inputs=manifest,
      production_main_executed=False,native_executed=False,Torch_executed=False,compiler_executed=False,
      synthetic_inputs_grant_no_runtime_or_resource_PASS=True,full_pytorch_rewrite_complete=False)
    dump(output/"report.json",result)
    print(json.dumps(dict(status=result["status"],local_refusals=len(refusals),
      inherited_refusals=inherited["refusal_count"],report_sha256=sha((output/"report.json").read_bytes())),sort_keys=True))
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True)
    run(p.parse_args().output)
if __name__=="__main__":main()
