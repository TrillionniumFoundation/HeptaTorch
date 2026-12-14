#!/usr/bin/env python3
"""Local text/AST and original-evidence validation only; never runs the cold main or tools."""
from pathlib import Path
import ast,copy,hashlib,json,sys

def need(value,message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def main():
    review=json.loads(Path(sys.argv[1]).read_bytes())
    files=review["files"]
    for name,row in files.items():
        need(pin(row["text"].encode())==row["pin"],"whole review member "+name)
    def raw(name):return files[name]["text"].encode()
    def obj(name):return json.loads(raw(name))
    old=raw("origin/controller.py").decode();new=raw("candidate/controller.py").decode()
    deriv=obj("candidate/controller-derivation.json")
    need({k:deriv["before"][k]for k in("bytes","sha256","git_blob_sha1")}==pin(old.encode())and {k:deriv["after"][k]for k in("bytes","sha256","git_blob_sha1")}==pin(new.encode()),"whole derivation endpoints")
    forward=old
    for row in deriv["edits"]:
        need(forward.count(row["before"])==1,"unique forward "+row["label"])
        forward=forward.replace(row["before"],row["after"])
    need(forward==new,"whole forward")
    inverse=new
    for row in reversed(deriv["edits"]):
        need(inverse.count(row["after"])==1,"unique inverse "+row["label"])
        inverse=inverse.replace(row["after"],row["before"])
    need(inverse==old,"whole inverse")
    parsed={}
    for name,row in files.items():
        if name.endswith(".py"):
            tree=ast.parse(row["text"],filename=name)
            compile(tree,name,"exec",dont_inherit=True,optimize=0)
            parsed[name]=tree
    before={n.name:n for n in parsed["origin/controller.py"].body if isinstance(n,ast.FunctionDef)}
    after={n.name:n for n in parsed["candidate/controller.py"].body if isinstance(n,ast.FunctionDef)}
    need(list(before)==list(after)and len(before)==10,"same ten definitions")
    helpers=["need","sha","js","read","write","mod","bound_source","verify_source_authority"]
    for name in helpers:
        need(ast.get_source_segment(old,before[name])==ast.get_source_segment(new,after[name]),"whole helper "+name)
        need(ast.dump(before[name],include_attributes=False)==ast.dump(after[name],include_attributes=False),"helper AST "+name)
    need(set(deriv["changed_definitions"])=={"source_configuration","main"},"only two definition changes")
    constants={}
    for node in parsed["candidate/controller.py"].body:
        if isinstance(node,ast.Assign)and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
            name=node.targets[0].id
            if isinstance(node.value,ast.Call)and isinstance(node.value.func,ast.Name)and node.value.func.id=="Path":
                constants[name]=Path(ast.literal_eval(node.value.args[0]))
            elif isinstance(node.value,ast.BinOp)and isinstance(node.value.op,ast.Div):
                constants[name]=constants[node.value.left.id]/ast.literal_eval(node.value.right)
            else:
                constants[name]=ast.literal_eval(node.value)
    cfg=obj("candidate/configuration.json");oldcfg=obj("origin/configuration.json")
    cd=obj("candidate/configuration-derivation.json")
    inv=copy.deepcopy(cfg)
    for row in cd["edits"]:
        need(inv[row["key"]]==row["after"]and oldcfg[row["key"]]==row["before"],"whole config field "+row["key"])
        inv[row["key"]]=row["before"]
    need((json.dumps(inv,indent=2,ensure_ascii=False)+"\n").encode()==raw("origin/configuration.json"),"complete config bytes inverse")
    need(cfg["limits"]==oldcfg["limits"],"all resource limits unchanged")
    req=obj("candidate/exact-intent.json");oldintent=obj("origin/exact-intent.json")
    restored=copy.deepcopy(req["request"])
    restored["args"][3]=oldintent["request"]["args"][3]
    restored["idempotency_key"]=oldintent["request"]["idempotency_key"]
    need(restored==oldintent["request"],"request only script path and key")
    need(obj("origin/actual16093-H.json")["request"]==oldintent["request"],"whole original actually executed request")
    canonical=json.dumps(req["request"],sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
    need(hashlib.sha256(canonical).hexdigest()==req["request_canonical_sha256"],"new exact request digest")
    need(req["session_timeout_seconds"]==120 and req["request"]["timeout_seconds"]==3600 and
         req["request"]["cpu_quota_percent"]==100 and req["request"]["memory_max_bytes"]==17179869184 and
         req["request"]["env"]=={},"original exact request resources")
    original=raw("actual174c5/authority-original.json");standard=raw("actual174c5/authority-standard.json")
    ad=obj("candidate/authority-derivation.json")
    converted=original
    for edit in ad["edits"]:
        a,b=edit["before"].encode(),edit["after"].encode()
        need(converted.count(a)==1,"one authority schema before")
        converted=converted.replace(a,b)
    need(converted==standard,"entire standard envelope derived only by schema")
    auth=json.loads(standard);oa=json.loads(original)
    need(set(auth)==set(oa)=={"schema","request","job_id","launch_raw","terminal_raw","output_pages_raw"},"all six authority fields")
    for name in set(auth)-{"schema"}:need(auth[name]==oa[name],"unchanged original H field "+name)
    source_intent=obj("actual174c5/source-intent.json");report=obj("actual174c5/report.json")
    namespace=dict(Path=Path,json=json,hashlib=hashlib,**constants)
    def bound_config(path,expected=None):
        need(Path(path)==constants["CONFIG_PATH"],"only fixed configuration text read by local helper")
        data=raw("candidate/configuration.json")
        need(expected is None or hashlib.sha256(data).hexdigest()==expected,"whole local config")
        return data
    namespace["read"]=bound_config
    helpers_module=ast.Module(body=[after[n]for n in("need","sha","verify_source_authority","source_configuration")],type_ignores=[])
    exec(compile(helpers_module,"review-only-source-metadata-helpers","exec",dont_inherit=True,optimize=0),namespace)
    actual_cfg,actual,config_raw=namespace["source_configuration"]()
    need(actual_cfg==cfg and config_raw==raw("candidate/configuration.json"),"actual18-role source_configuration")
    need(namespace["verify_source_authority"](auth,source_intent,report,actual)==auth["job_id"],"unchanged full original authority helper")
    contract=obj("actual174c5/source-contract.json");build=obj("actual174c5/source-build-contract.json")
    proof=obj("actual174c5/source-proof.json");controls=obj("actual174c5/source-controls.json")
    typed=obj("actual174c5/typed-ssa14.json");partition=obj("actual174c5/partition/partition.json")
    manifest=obj("actual174c5/partition/manifest.json");inventory=obj("actual174c5/input-inventory.json")
    package=obj("actual174c5/package-source-manifest.json")
    need(auth["request"]==source_intent["request"]and auth["request"]["stdin"].encode()==raw("actual174c5/source-config.json"),"entire actual config and request")
    need(auth["request"]["args"][4].encode()==raw("sources/source-controller.py"),"actual complete original SOURCE controller")
    need(len(package)==len({r["path"]for r in package})==len(proof["inputs"])==216 and len(contract["local_inputs"])==215,"entire current source216/215")
    need((report["source_variants"],report["source_identity_refusals"],report["captured_identity_positive_checks"],report["typed_SSA_bodies"])==(14,28,2,14),"actual14/28/2/14")
    need(len(controls["controls"])==14 and sum(len(r["refusals"])for r in controls["controls"])==28 and
         controls["captured_positive_checks"]==2 and controls["final_full_physical_recheck_required"],"all actual controls")
    need(len(typed["checked_bodies"])==14 and raw("actual174c5/typed-ssa14.json")==raw("sources/local-ssa1555-v1.json"),"whole frozen typed result")
    need(manifest==build["expected_manifest"]and partition["summary"]==report["partition_summary"]and
         partition["limits"]==build["limits"]==report["fixed_limits"],"whole manifest partition and original limits")
    need(build["actual_SOURCE"]is None and build["actual_cold"]is None and build["actual_ELF"]is None,"frozen source contract slots unchanged")
    need(set(report["outputs"])==set(constants["SOURCE_OUTPUTS"]),"all14 exact output roles")
    for role,row in report["outputs"].items():
        need(row==actual["files"][role],"entire actual physical role "+role)
        name="actual174c5/"+role
        if name in files:
            data=raw(name);need(len(data)==row["bytes"]and hashlib.sha256(data).hexdigest()==row["sha256"],"complete physical body "+role)
    pp=proof["parent_proof"];pc=obj("sources/parent1542-source-contract.json");pr=obj("sources/parent15e7c-report.json")
    need(pp==obj("origin/parent15e7c-source-proof.json"),"entire original parent proof")
    need(pp["functions"]==1542 and pp["unchanged_parent_functions"]==1514 and pp["whole_function_derivations"]==17,"original whole1542 predicates")
    need(pp["parent_actual_SOURCE"]==pr["parent_actual_SOURCE"]and
         (pp["parent_actual_SOURCE"]["source_variants"],pp["parent_actual_SOURCE"]["identity_refusals"],pp["parent_actual_SOURCE"]["typed_parser_roundtrips"])==(97,194,71),"all original1524 SOURCE predicates")
    need(pc["AD_view_source_cases"]==[36,37,38,39]and pc["native_numerical_view_cases_executed"]==[],"historical1542 source-only view boundary")
    need(proof["operation_data_path_closure_functions"]==72 and proof["complete_delegation_closure_functions"]==1302 and proof["readonly_lookup_complete_inverse"],"whole current closure")
    inherited=dict(build["parent_actual_SOURCE"]);del inherited["root_closure"]
    need(inherited==proof["parent_actual_SOURCE"]==report["parent_actual_SOURCE"],"same whole source/build parent")
    for key in("native_qualification_transferred","native_executed","compiler_executed","reference_executed","HIA_interpreted","full_upstream_contract_qualified"):
        for value in(proof,contract,pp,pc,pp["parent_proof"]):need(value[key]is False,"no numerical qualification "+key)
    expected={}
    def add(path,row):
        value={k:row[k]for k in("bytes","sha256","mode")}
        need(path not in expected or expected[path]==value,"whole union collision "+path)
        expected[path]=value
    for row in package:add(row["source_path"],row)
    for row in actual["files"].values():add(row["path"],row)
    for name in("controller","configuration"):
        add(req[name]["path"],dict(req[name],mode=384))
    add(str(constants["S"]/"source-controller.py"),dict(pin(raw("sources/source-controller.py")),mode=420))
    for row in[manifest["runtime"]]+manifest["units"]:
        path=str(constants["S"]/"partition"/row["path"])
        need(inventory[path]["sha256"]==row["sha256"],"actual partition row")
        add(path,inventory[path])
    for relative,row in build["support_and_tools"].items():
        add(str(constants["S"]/"portable/HeptaTorch"/relative),dict(row,mode=420))
    old_inventory=obj("origin/actual16093-inventory.json")
    for path,row in old_inventory.items():
        if path.endswith("/stack-module-compiler")or path.endswith("/generator-session-linker"):add(path,row)
    census=obj("candidate/planned-input-census.json")
    need(expected=={r["path"]:{k:r[k]for k in("bytes","sha256","mode")}for r in census["rows"]}and len(expected)==274,"complete274 planned input union")
    need(census["planned_final_controller_input_count"]==276,"only build.json and result ELF added after build")
    result=dict(schema="heptatorch.typed-vjp1555.own-cold-local-review.v1",
                status="PASS_COMPLETE_TEXT_AST_INVERSES_AND_ORIGINAL_SOURCE_BINDINGS_ONLY",
                controller=pin(new.encode()),whole_edits=len(deriv["edits"]),parsed_Python_files=len(parsed),
                unchanged_helpers=helpers,changed_definitions=["source_configuration","main"],
                source_job=auth["job_id"],source_files=216,local_inputs=215,source_variants=14,source_identity_refusals=28,
                planned_preflight_inputs=274,planned_final_inputs=276,original_parent_request_bound=True,
                original_control_resources_unchanged=True,main_executed=False,compiler_executed=False,
                HIA_executed=False,Tensor_executed=False,Torch_executed=False,remote_H_launched=False)
    encoded=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
    if len(sys.argv)>2:
        with Path(sys.argv[2]).open("xb")as handle:handle.write(encoded)
    sys.stdout.buffer.write(encoded)

if __name__=="__main__":main()
