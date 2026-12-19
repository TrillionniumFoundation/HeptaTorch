#!/usr/bin/env python3
"""Closed source-only gate; never imports Torch or executes a native process."""
import argparse,ast,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
counts=dict(process_attempts=0,Torch_import_attempts=0)
def audit(event,args):
    if event in("subprocess.Popen","os.system","os.posix_spawn","os.fork","os.forkpty","os.exec"):
        counts["process_attempts"]+=1;raise RuntimeError("source-only gate forbids process creation")
    if event=="import" and args and(str(args[0])=="torch"or str(args[0]).startswith("torch.")):
        counts["Torch_import_attempts"]+=1;raise RuntimeError("source-only gate forbids Torch")
sys.addaudithook(audit)
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main(a):
    if not(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):raise AssertionError("original isolated settings")
    S=load(HERE/"support.py","check_support");gate=S.source_check();origins=json.loads((HERE/"original-sources.json").read_bytes())
    checked=[]
    for name,row in origins["files"].items():
        raw=(HERE/name).read_bytes()
        S.need(S.pin(raw)=={k:row[k]for k in("bytes","sha256")},"complete original source "+name)
        blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
        S.need(blob==row["git_sha"],"original Git whole blob "+name);checked.append(name)
    for path in HERE.rglob("*.py"):ast.parse(path.read_bytes(),str(path))
    contract=json.loads((HERE/"basis1437/source-contract.json").read_bytes())
    S.need(contract["session_timeout_seconds"]==120 and contract["proposed_native_outer_timeout_seconds"]==7200
        and contract["reference_observations_sha256"]==origins["integer_reference"]["sha256"],"complete original declared budget and missing reference pin")
    N,A,wire,observe,G=S.framework()
    recipes=load(HERE/"basis1437/cases.py","check_original_recipes")
    oracle=load(HERE/"integer_oracle.py","check_independent_integer_oracle");oracle_report=oracle.source_check(recipes)
    proto=load(HERE/"run_protocol.py","check_protocol")
    domains=proto.changed_domains()
    S.need(len(domains)==31 and sum(v==0 for v in domains.values())==21 and sum(v==2 for v in domains.values())==10,"exact31 floating domain declarations")
    join=load(HERE/"run_join_controls.py","check_original_join")
    JN,Jw,Jo,s,d,C,functions=join.framework()
    reference,rows=s.reference(Path(a.reference))
    # Exact integer-to-F32 midpoint and sign vectors independent of the native.
    vectors=[(0,0),(1,0x3f800000),(-1,0xbf800000),(1<<24,0x4b800000),
        ((1<<24)+1,0x4b800000),((1<<24)+3,0x4b800002),
        (-(1<<24)-1,0xcb800000),((1<<63)-1,0x5f000000),(-(1<<63),0xdf000000)]
    for value,expected in vectors:S.need(join.i64_to_f32_word(value)==expected,"exact promotion vector")
    function_bytes={}
    for filename,names in(("run_recovered.py",("create","command","execute")),("controls_recovered.py",("lifetime","protocol","resources"))):
        raw=(join.ORIGINAL/filename).read_text();tree=ast.parse(raw);full={n.name:ast.get_source_segment(raw,n)for n in tree.body if isinstance(n,ast.FunctionDef)}
        function_bytes[filename]={name:S.pin(full[name].encode())for name in names}
    S.need(function_bytes["run_recovered.py"]==functions["driver"] and function_bytes["controls_recovered.py"]==functions["controls"],"whole reused function source equals original independent AST extraction")
    result=dict(schema="heptatorch.storagegrowth3845.original-controls.source-gate.v1",
        status="PASS_COMPLETE_SOURCE_ORIGINAL_WHOLE_FUNCTIONS_AND_INPUT_ORACLES",
        source_gate=gate,original_files=len(checked),original_paths=sorted(checked),
        integer_oracle=oracle_report,original_input_sha256=recipes.digest(recipes.rows()),
        original_protocol_cases=140,retained_protocol_refusals=109,new_float_domain_cases=31,
        new_float_successes=21,new_float_axis_refusals=10,original_late_transactions=8,
        unchanged_late_refusals=7,legacy_reference_cases=len(rows),legacy_reference_successes=reference["successes"],
        legacy_reference_errors=reference["errors"],legacy_reference_sha256=s.REFERENCE_SHA,
        legacy_reference_complete_installation_custody_claimed=False,
        original_join_control_refusals=55,retained_join_control_refusals=54,changed_join_promotion_control=1,
        original_resource_address_limit_bytes=24<<20,original_session_timeout_seconds=120,
        original_integer_outer_timeout_seconds=7200,whole_reused_join_functions=function_bytes,
        complete_1437_source_or_qualification_transferred=False,historical_integer_Torch_reference_missing=True,
        audit=counts.copy(),native_executed=False,Torch_executed=False,whole_PyTorch_rewrite_complete=False)
    S.need(counts==dict(process_attempts=0,Torch_import_attempts=0),"complete source-only audit")
    S.save(a.output,result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--reference",required=True);p.add_argument("--output",required=True);main(p.parse_args())
