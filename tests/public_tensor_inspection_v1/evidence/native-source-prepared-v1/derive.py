#!/usr/bin/env python3
"""Derive a new ordinary public gate without editing any frozen predecessor."""
import ast,hashlib,json,pathlib,shutil
ROOT=pathlib.Path(__file__).resolve().parent
OUT=ROOT/'package'
OUT.mkdir(exist_ok=True)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def write(name,b):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(0o644)
def derive(name,basis,edits,basis_name=None):
    before=(ROOT/basis).read_bytes();s=before.decode();changes=[]
    for a,b,n in edits:
        assert s.count(a)==n,(name,a,s.count(a),n)
        s=s.replace(a,b);changes.append({'before':a,'after':b,'count':n})
    after=s.encode();rev=s
    for e in reversed(changes):
        assert rev.count(e['after'])==e['count'],(name,e['after'])
        rev=rev.replace(e['after'],e['before'])
    assert rev.encode()==before
    basis_name=basis_name or 'basis/'+name
    write(name,after);write(basis_name,before)
    record={'schema':'heptatorch.complete-public-consumer-inverse.v1','target':name,'basis':basis_name,
            'original':pin(before),'derived':pin(after),'changes':changes,'complete_forward':True,'complete_inverse':True}
    write('inverses/'+name+'.json',encode(record));return record

common_edits=[
('Complete immutable inputs for the public cumsum gate.','Complete immutable inputs for explicit versioned Tensor inspection.',1),
('b1fbc335bc28135e89211bf99328786d4a7cd0129de33cc85c225179f16d0eed','8176bb94e8549f69d37a7c8a82718ef63d834575f57d7c56c40f57899cd944f2',1),
('SOURCE_BYTES=11633942','SOURCE_BYTES=11958990',1),
('public-cumsum224: ','public-tensor-inspection: ',1),
('ENVIRONMENT=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/environment.json")','ENVIRONMENT=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/environment-v1/environment.json")',1),
('REFERENCE_PACKAGE=Path("/tmp/HeptaTorch-public-float-cumsum-reference-source-v1/repository/tests/public_float_cumsum_v1/reference")','REFERENCE_PACKAGE=Path("/tmp/HeptaTorch-public-tensor-inspection-leaf16-reference-H-v1/package")',1),
('CASE_PIN=dict(bytes=111155,sha256="9adf6ac799e1a53c128fe2b10482ec69587b11ae990a1f07abeafa48019c660f")',
 'CASE_PIN='+repr(pin((ROOT/'leaf/cases.json').read_bytes())),1),
('heptatorch.public-cumsum224.native-source.v2','heptatorch.public-tensor-inspection.native-source.v1',1)]
records=[derive('common.py','basis/common.py',common_edits)]

old=(ROOT/'basis/cold_admission.py').read_text()
start=old.index(' verifier=common.module(');end=old.index(' outer=json.loads(',start)
old_prefix=old[start:end]
new_prefix=''' S=common.module(package/"source_admission.py",inputs.bind(package/"source_admission.py"),"inspection_complete_physical_source")
 S.closed(package,inputs.bind,"native-source-manifest.json",PACKAGE_MANIFEST,20)
 build=root/"build"
 request=json.loads(inputs.bind(build/"processes/source/request.json"))
 argv=request["argv"]
 need(len(argv)==11 and argv[1:4]==["-I","-S","-B"] and Path(argv[4])==package/"source-package/compose.py",
      "entire actual versioned source phase invocation")
 flags=dict(zip(argv[5::2],argv[6::2],strict=True))
 need(set(flags)=={"--parent-output","--parent-native","--output"} and Path(flags["--output"])==build/"source",
      "exact actual source flag set and output root")
 parent_output=Path(flags["--parent-output"]);parent_native=Path(flags["--parent-native"])
 args,parent_request=S.check_arguments(parent_output,parent_native,inputs.bind)
 need(Path(args["--parent"])==parent and pin(inputs.bind(parent))==PARENT,"actual original Saved3595 parent argument")
 vflags={"basis-native":args["--basis-package"],"adam-native":Path("/tmp/HeptaTorch-adam-default-step3695-native-H-v1/package"),
         "common-native":args["--common-package"],"adam-package":args["--adam-package"],"mse-package":args["--mse-package"],
         "patch-package":args["--patch-package"],"parent":parent,"actual-parent":args["--actual-parent"],
         "actual-common":args["--actual-common"],"parent-output":parent_output,"parent-native":parent_native,"source-output":build/"source"}
 verifier=common.module(package/"verify_build.py",inputs.bind(package/"verify_build.py"),"inspection_all_original_build_inverses")
 original_stdout=io.StringIO()
 with contextlib.redirect_stdout(original_stdout):
  inverse_proof=verifier.main([item for name,value in vflags.items() for item in ("--"+name,str(value))])
 need(json.loads(original_stdout.getvalue())==inverse_proof and inverse_proof["status"]=="PASS_COMPLETE_VERSIONED_INSPECTION3710_BUILD_SOURCE_ONLY" and
      inverse_proof["source_files"]==20 and inverse_proof["source_component_files"]==10 and inverse_proof["total_build_inverses"]==18 and
      inverse_proof["original_parent_native_source_files"]==15 and inverse_proof["original_common_native_source_files"]==16 and
      inverse_proof["original_Adam_native_source_files"]==22 and inverse_proof["original_native_source_files"]==364 and
      len(inverse_proof["source_proof_corruption_controls"])==15 and len(inverse_proof["closed_directory_and_mode_controls"])==2 and
      inverse_proof["all_inputs_unchanged"] and inverse_proof["all_source_modes_preserved"] and
      inverse_proof["original1200s_phase_implementation_unchanged"] and inverse_proof["original3600s_resource_profile_unchanged"] and
      inverse_proof["whole_original_supervisor_and_resource_unchanged"] and inverse_proof["all_original_limits_and_terminal_predicates_unchanged"] and
      inverse_proof["original3675_builder_gate_still_required"],"all complete current and inherited builder gates")
 inherited,physical=S.admit(build/"source",package/"source-package",parent_output,parent_native,inputs.bind)
 physical_raw=inputs.bind(build/"complete-source-admission.json")
 need(json.loads(physical_raw)==physical and physical==inverse_proof["complete_physical_source_admission"] and
      inherited["status"]=="PASS_COMPLETE_CORE3675_SOURCE_ONLY" and inherited["source"]==S.COMMON,
      "entire actual original source chain and physical ledger")
 source_proof=json.loads(inputs.bind(build/"source/source-admission.json"))
 generated=inputs.bind(build/"source/aggregate.hepta",CANDIDATE)
 need(physical["source"]==CANDIDATE and source_proof["source"]==CANDIDATE and
      len(source_proof["all_seventeen_direct_whole_source_inverses"])==17,
      "whole actual source, all17 physical ancestor inverses and exact candidate identity")
'''
cold_edits=[
('CANDIDATE=dict(bytes=11633942,sha256=common.SOURCE)','CANDIDATE=dict(bytes=11958990,sha256=common.SOURCE)',1),
('PACKAGE_MANIFEST=dict(bytes=6646,sha256="cbbebf83d2f5930c9b3856857373ca1368ec94d50d06647a706288c29eb68fdf")','PACKAGE_MANIFEST=dict(bytes=3635,sha256="225c5bc7e56e324168f20d3c53a54f760edde92d0625479678d2744e3aa6f25e")',1),
('manifest["functions"]==3607 and len(manifest["files"])==41','manifest["functions"]==3710 and len(manifest["files"])==19',1),
(old_prefix,new_prefix,1),
('outer["functions"]==3607','outer["functions"]==3710',1),
('paired["functions"]==3607','paired["functions"]==3710',1),
('summary["functions"]==3607','summary["functions"]==3710',1),
('r["functions"]==3607 and r["native_sha256"]','r["functions"]==3710 and r["native_sha256"]',1),
('functions=3607,units=paired','functions=3710,units=paired',1),
('whole_3607_runtime_built','whole_3710_runtime_built',2),
('public_cumsum_API_qualified','combined_public_APIs_qualified',2),
(' need(inputs.bind(build/"source/aggregate.hepta")==generated and json.loads(inputs.bind(build/"source/source-admission.json"))==source_proof,"full actual source regeneration and all source predicates")',
 ' need(inputs.bind(build/"source/aggregate.hepta")==generated and json.loads(inputs.bind(build/"source/source-admission.json"))==source_proof and\n      paired["complete_source_admission"]==pin(physical_raw),"full actual source regeneration and all source predicates")',1),
('0<paired["units"]<=64,"actual full source partition")',
 'paired["units"]==32 and paired["units"]<=64,"actual full source partition")\n old=S.legacy(parent_native,inputs.bind);original_common=old.legacy(args["--common-package"],inputs.bind)\n original_common.capacity(part,CANDIDATE,3710)\n need(part["partition_capacity"]["external_call_sites"]<=32768,"complete original global link capacity")',1),
('PASS_COMPLETE_CUMSUM_PAIRED_COLD_READBACK','PASS_COMPLETE_INSPECTION_PAIRED_COLD_READBACK',1),
('all_source_and_process_and_product_predicates=True,numerical_qualification=False)',
 'all_source_and_process_and_product_predicates=True,complete_builder_verifier=inverse_proof,complete_physical_admission=physical,\n  complete_source_phase_request=request,original17_whole_source_inverses=True,original18_build_inverses=True,\n  original14_qualification=False,Owner_qualification=False,full35_qualification=False,numerical_qualification=False)',1)]
records.append(derive('cold_admission.py','basis/cold_admission.py',cold_edits))

leaf=(ROOT/'leaf/run.py').read_text()
head=leaf[leaf.index('def main():'):leaf.index('    result={')]
new_head='''def admit(environment,reference_package,reference_root,gate_inputs):
    global HERE
    HERE=Path(reference_package).resolve(strict=True)
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated supervisor")
    a=types.SimpleNamespace(environment=Path(environment).resolve(strict=True),
        environment_sha256="b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241",
        source_manifest_sha256="b9ce49a6b9b80801b7d64e7a5b19998daedf6c87b4408311b1f63b1f3b5efd62")
    out=Path(reference_root).resolve(strict=True)
    archived_outer=json.loads(gate_inputs.bind(out/"report.json",dict(bytes=20022,sha256="cc20ea88f8dd9563e18209a57f1d605c7b614c69bb12872c69ed5b9ba09372b9")))
'''
old_lock=leaf[leaf.index('        receipt=None'):leaf.index('        need(receipt is not None')]
new_lock='''        receipt=json.loads(T.read(directory/"runner.json"))
        before_raw=gate_inputs.bind(out/"complete-private-before.json",T.simple(archived_outer["before"]))
        after_raw=gate_inputs.bind(out/"complete-private-after.json",T.simple(archived_outer["after"]))
        need(before_raw==after_raw,"entire actual captured before and after custody bytes")
        original.equal_files(out/"complete-private-before.json",out/"complete-private-after.json")
        current_custody=custody.verify(a.environment,a.environment_sha256)
        need(current_custody==json.loads(before_raw),"all17467 actual files and12567 official members match captured custody")
        del current_custody,before_raw,after_raw
        need(T.identity(lock_path)==lock_before,"original full lock unchanged")
'''
old_end=leaf[leaf.index('    (out/"report.json").write_text'):]
new_end='''    need(result.get("status")=="PASS_FIXED_TORCH_LEAF_SEMANTICS_AND_FULL_CUSTODY" and not result.get("error"),
         "complete original leaf reference admission: "+str(result.get("error")))
    need(result==archived_outer,"whole original successful capture summary reproduced from complete records")
    return data,dict(status="PASS_COMPLETE_EXISTING_LEAF16_REFERENCE_AND_CURRENT_CUSTODY",original_outer=pin(gate_inputs.bind(out/"report.json")),
        full_raw=pin(data_raw),cases=16,snapshots=56,private_files=17467,official_members=12567,
        original_eleven_predicates=True,entire_original_capture_summary_equal=True,current_complete_custody_matches_capture=True,
        HIA_expected_fields_used=False,Torch_executed=False,native_executed=False,original14_qualified=False)
'''
reference_edits=[
('Hold the original fixed Torch lock across complete custody and independent Tensor leaf observations.','Read complete existing leaf observations and recheck current custody; execute no Torch.',1),
('import argparse,fcntl,hashlib,importlib.util,json,sys,traceback','import argparse,fcntl,hashlib,importlib.util,json,sys,traceback,types',1),
(head,new_head,1),
('        original=load(basis,"amsgrad_original_reference_coordinator");T=original.common\n',
 '        gate_inputs.bind(package/"common.py",dict(bytes=4977,sha256="a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471"))\n        original=load(basis,"amsgrad_original_reference_coordinator");T=original.common\n        original_read=T.read\n        def read_bound(path,expected=None):\n            raw=original_read(path,expected)\n            need(type(raw) is bytes and gate_inputs.bind(path,expected)==raw,"every original complete immutable read in current ledger")\n            return raw\n        T.read=read_bound\n',1),
('directory=out/"process";directory.mkdir()','directory=out/"process"',1),
('intent={"argv":command,"cwd":str(repository),"timeout_seconds":1200};T.save(directory/"request-intent.json",intent)','intent={"argv":command,"cwd":str(repository),"timeout_seconds":1200}',1),
(old_lock,new_lock,1),(old_end,new_end,1)]
records.append(derive('reference_admission.py','leaf/run.py',reference_edits,'basis/leaf-reference-run.py'))

for name in ['cases.py','protocol.py','wire.py','transport.py']:
    write(name,(ROOT/'draft'/name).read_bytes())
write('abi_engine.py',(ROOT/'draft/engine.py').read_bytes())
write('runtime_admission.py',(ROOT/'basis/runtime_admission.py').read_bytes())
write('basis/wire_original.py',(ROOT/'basis/wire_original.py').read_bytes())
write('basis/leaf-cases.json',(ROOT/'leaf/cases.json').read_bytes())

run_edits=[
('All224 fixed float and I64 cumsum cases, complete paired admission, ordinary public I/O and exact replay.',
 'All156 ABI cases and16 independent Torch leaf graphs, complete paired admission and exact public replay.',1),
('The complete ordinary224 observer is engine.Observer; original192 observer is retained as the full inverse basis.',
 'The ordinary ABI observer is unchanged; independent Torch leaf fields are compared by engine.Observer.',1),
('complete actual224 reference root','complete actual independent16 reference root',1),
('heptatorch.public-cumsum224.independent.v1','heptatorch.public-tensor-inspection172.independent.v1',1),
('public_cumsum_existing_reference','public_inspection_existing_reference',1),
('        cases=json.loads(inputs.bind(common.REFERENCE_PACKAGE/\'cases.json\',common.CASE_PIN))[\'cases\']',
 '        from engine import population\n        leaf_cases=json.loads(inputs.bind(common.REFERENCE_PACKAGE/\'cases.json\',common.CASE_PIN))[\'cases\']\n        cases,rows=population(leaf_cases,reference)',1),
('len(cases) == 224 and len(reference[\'rows\']) == 224','len(cases) == 172 and len(rows) == 172',1),
('enumerate(reference[\'rows\'])','enumerate(rows)',1),
('len(report[\'cases\']) == 224','len(report[\'cases\']) == 172',1),
('all224 actual public results and original error outcomes','all156 ABI cases and16 independently referenced Tensor graphs',1),
('PASS_PUBLIC_CUMSUM224','PASS_PUBLIC_INSPECTION172',3),
('FAIL_PUBLIC_CUMSUM224','FAIL_PUBLIC_INSPECTION172',1),
('accepted=sum(row[\'observation\'][\'accepted\'] for row in report[\'cases\']),\n                          expected_errors=sum(not row[\'observation\'][\'accepted\'] for row in report[\'cases\']),',
 'abi_cases=sum(row[\'observation\'][\'kind\']==\'abi\' for row in report[\'cases\']),\n                          leaf_cases=sum(row[\'observation\'][\'kind\']==\'leaf\' for row in report[\'cases\']),\n                          independent_leaf_snapshots=sum(row[\'observation\'].get(\'snapshot_count\',0) for row in report[\'cases\']),',1)]
records.append(derive('run.py','basis/run.py',run_edits))
wrapper_edits=[
('heptatorch.public-cumsum224.original-supervisor.v1','heptatorch.public-tensor-inspection172.original-supervisor.v1',1),
('PUBLIC_CUMSUM224','PUBLIC_INSPECTION172',5),
('len(native[\'cases\']) == 224','len(native[\'cases\']) == 172',1),
('cases=224,\n                          accepted=native[\'accepted\'], expected_errors=native[\'expected_errors\'],',
 'cases=172,\n                          abi_cases=native[\'abi_cases\'], leaf_cases=native[\'leaf_cases\'], independent_leaf_snapshots=native[\'independent_leaf_snapshots\'],',1)]
records.append(derive('wrapper.py','basis/wrapper.py',wrapper_edits))
write('derivations.json',encode({'schema':'heptatorch.inspection-public-native.complete-derivations.v1','records':records,
    'original_runtime_transport_supervisor_and_resource_limits_unchanged':True,'native_executed':False,'Torch_executed':False}))
print(json.dumps({'status':'SOURCE_DERIVED_NOT_EXECUTED','whole_inverses':len(records),'files':len([p for p in OUT.rglob('*')if p.is_file()])}))
