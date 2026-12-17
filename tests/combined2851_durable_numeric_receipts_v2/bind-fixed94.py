#!/usr/bin/env python3
"""Bind the exact original94 comparator to only two newly supported literal F64 AD inputs."""
import sys
AUDIT=dict(process_attempts=0,torch_import_attempts=0)
def audit(event,args):
    if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp','pty.spawn') or event.startswith(('os.exec','os.spawn')):
        AUDIT['process_attempts']+=1;raise RuntimeError('strict reader derivation starts no processes')
    if event=='import' and args and (str(args[0])=='torch' or str(args[0]).startswith('torch.')):
        AUDIT['torch_import_attempts']+=1;raise RuntimeError('strict reader derivation imports no Torch')
sys.addaudithook(audit)
import argparse,hashlib,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,'ordinary single-link binding input')
    b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable complete input');return b
def save(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
def dump(p,v):save(p,(json.dumps(v,sort_keys=True,indent=2)+'\n').encode())
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual -I -S -B')
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--source-index-sha256',required=True)
    for n in ('native-report','pure-report','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();ix=read(HERE/'source-index.json');need(pin(ix)['sha256']==a.source_index_sha256,'whole frozen source index')
    index=json.loads(ix);need({q.relative_to(HERE).as_posix() for q in HERE.rglob('*') if q.is_file()}==set(index['files'])|{'source-index.json'},'whole frozen source population')
    for name,w in index['files'].items():need(pin(read(HERE/name))==w,'every frozen source')
    nr=read(a.native_report);n=json.loads(nr);pr=read(a.pure_report);pure=json.loads(pr)
    identity=json.loads(read(HERE/'build-identity.json'))
    need(n['status']=='PASS_ALL_NORMAL_CASES_AND_COMPLETE_SELECTED_OWNER' and n['cases']==len(n['rows'])==94 and n['failed_cases']==[] and n['frames']==2332 and n['complete_Owner_endpoints']==4664 and n['predecessor'] is False,'whole completed bounded94')
    need(n['source']==dict(bytes=identity['source_bytes'],sha256=identity['source']) and n['native']['sha256']==identity['image'],'exact same-image2851')
    need(pure['status']=='PASS_ALL94_COMPLETE_RAW_NUMERICAL_METADATA_OWNER_REPLAY' and pure['cases']==94 and pure['frames']==2332 and pure['Owner_endpoints']==4664 and pure['original_report']==pin(nr) and pure['source']==n['source'] and pure['native']==n['native'] and pure['error'] is None and pure['audit']==dict(process_attempts=0,torch_import_attempts=0) and pure['all_inputs_unchanged'] is True and pure['complete_original_case_reports_equal'] is True,'complete independent current pure94')
    raw=read(HERE/'basis-strict94/compare.py').decode();need(pin(raw.encode())==dict(bytes=12369,sha256='e60002ad7554b845829962398083ddb61c9318f532451d386ca55a7311979a2d'),'entire original comparator')
    original=raw;edits=[]
    def change(before,after,count=1,scope='explicit identity or bounded exact-two support'):
        nonlocal raw
        need(raw.count(before)==count,'exact original comparator context '+before[:80])
        raw=raw.replace(before,after);edits.append(dict(before=before,after=after,count=count,scope=scope))
    change('import argparse,base64,gzip,hashlib,json,os,stat,traceback','import argparse,ast,base64,gzip,hashlib,json,os,stat,traceback')
    change('    p.add_argument("--output",type=Path,required=True)',
           '    p.add_argument("--output",type=Path,required=True)\n    p.add_argument("--pure-report",type=Path,required=True)\n    p.add_argument("--reference-relocations",type=Path,required=True)')
    change('heptatorch.combined2806.complete-native94-Torch-join.v1','heptatorch.combined2851.exact-two-supported-complete-native94-Torch-join.v1')
    change('relocation_raw=bind(a.reference/"whole-relocations.json",dict(bytes=3669,sha256="ed119aefaa2292bb73c40315d19942f51084ed126252996f4176bb3ef2af5361"))',
           'relocation_raw=bind(a.reference_relocations)')
    change('dict(bytes=18841105,sha256="647f5472f8566f01bd400e117e21615b9ce484fb835d5b0db7e7fe3bb348c4d5")',
           'dict(bytes=%d,sha256="%s")'%(len(nr),pin(nr)['sha256']))
    change('n["frames"]==2218 and n["complete_Owner_endpoints"]==4436','n["frames"]==2332 and n["complete_Owner_endpoints"]==4664')
    change('"5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e"','"'+identity['source']+'"')
    change('"94dd3682562b496905272314393f7e11ade119b237a7007139c08e5a173d79ac"','"'+identity['image']+'"')
    pure_block='''        pure_raw=bind(a.pure_report,dict(bytes=%d,sha256="%s"));pure=json.loads(pure_raw)
        need(pure["status"]=="PASS_ALL94_COMPLETE_RAW_NUMERICAL_METADATA_OWNER_REPLAY" and pure["cases"]==94
             and pure["frames"]==2332 and pure["Owner_endpoints"]==4664 and pure["original_report"]==pin(native_raw)
             and pure["source"]==n["source"] and pure["native"]==n["native"] and pure["error"] is None
             and pure["all_inputs_unchanged"] is True and pure["complete_original_case_reports_equal"] is True
             and pure["native_executed"] is False and pure["Torch_executed"] is False
             and pure["audit"]==dict(process_attempts=0,torch_import_attempts=0),
             "complete same-image independent raw frame and full Owner replay")
        for path,want in pure["inputs"].items():bind(path,want)
        bounded_raw=bind(a.native_sources/"bounded-ad-case2.json",dict(bytes=1508,sha256="3d88df0c595911b4479f3405d0889dda961590bc12e83ad7631889cc4a1f4646"))
        bounded=json.loads(bounded_raw);bounded_cases={r["name"]:r for r in bounded["cases"]}
        need(set(bounded_cases)=={"reject-F64-grad-left","reject-F64-grad-right"} and len(bounded["cases"])==2,
             "all and only two fixed complete supported F64 literal specs")
'''%(len(pr),pin(pr)['sha256'])
    change('        plan=json.loads(plan_raw)\n','        plan=json.loads(plan_raw)\n'+pure_block)
    change('        del before,after\n','''        custody=json.loads(before)
        need(custody["status"]=="PASS_COMPLETE17467_AND_OFFICIAL12567_NEW_CI_PREFIX"
             and custody["files"]==len(custody["whole_private_installation"])==17467
             and custody["official_members"]==len(custody["whole_official_member_comparisons"])==12567
             and custody["logical_bytes"]==1143467578 and custody["original_file_modes_and_all_single_links_checked"] is True
             and custody["all_complete_inputs_unchanged"] is True and custody["processes_started"]==0,
             "complete original17467 and official12567 custody records")
        need(sum(v["bytes"] for v in custody["whole_private_installation"].values())==custody["logical_bytes"],"all original private logical bytes")
        for name,v in custody["whole_private_installation"].items():
            need(v["nlink"]==1 and v["path"]==custody["private_prefix"]+"/"+name and stat.S_ISREG(v["identity"][3])
                 and stat.S_IMODE(v["identity"][3])==v["mode"],"all complete original ordinary identities and modes")
        for name,v in custody["whole_official_member_comparisons"].items():
            installed=custody["whole_private_installation"]["lib/python3.12/site-packages/"+name]
            need(simple(installed)==simple(v) and installed["mode"]==v["installed_original_CI_mode"],"every full official member comparison")
        del before,after
''',scope='Strengthen full original custody census without changing original predicates.')
    check_block='''        intent=json.loads(bind(a.reference/"process/request-intent.json"))
        need(intent==suite["request_intent"] and intent["argv"]==receipt["argv"] and intent["timeout_seconds"]==receipt["timeout_seconds"]
             and prov["actual_process"]["cwd"]==t["actual_process"]["cwd"]==intent["cwd"],"complete original actual request and cwd")
        fixedpins_path=next(k for k in suite["fixed_sources"] if k.endswith("/pins.json"))
        fixedpins=json.loads(bind(fixedpins_path,suite["fixed_sources"][fixedpins_path]))
        env_path=prov["environment_path"];env_raw=bind(env_path,prov["environment"]);env=json.loads(env_raw)
        need(pin(env_raw)==suite["environment"] and custody["config_sha256"]==pin(env_raw)["sha256"]
             and custody["config_path"]==env_path and env["private_prefix"]==custody["private_prefix"]==prov["actual_sys_prefix"]
             and env["reference_repository"]==custody["reference_repository"]==intent["cwd"]
             and receipt["argv"][0]==env["private_prefix"]+"/bin/python3.12","complete original Python, environment and source repository")
        reference_repository=env["reference_repository"]
        for path,want in prov["inputs"].items():
            if path in suite["inputs"] or path in suite["fixed_sources"]:bind(path,want)
            else:
                if path.startswith(env["private_prefix"]+"/"):record=custody["whole_private_installation"][path[len(env["private_prefix"])+1:]]
                else:record=custody["whole_source_inputs"][path]
                need(simple(record)==simple(want) and record["mode"]==want["mode"] and record["nlink"]==want["nlink"]==1,
                     "every actual original provenance input bound by whole custody")
        need(simple(prov["actual_process"]["python"])==simple(fixedpins["python"])
             and simple(prov["actual_process"]["python"])==simple(custody["whole_private_installation"]["bin/python3.12"]),
             "complete original actual Python executable identity")
        for name,want in fixedpins["reference_sources"].items():
            bind(Path(__file__).parent/"original-oracle"/name,want)
            need(simple(prov["inputs"][reference_repository+"/"+name])==simple(want),"every actual original oracle source")
        oracle_raw=bind(Path(__file__).parent/"original-oracle/tests/pytorch_oracle.py")
        lock_raw=bind(Path(__file__).parent/"original-oracle/compatibility/pytorch-oracle-lock.json")
        lock=json.loads(lock_raw);inventory=json.loads(bind(Path(__file__).parent/"original-oracle/compatibility/upstream-lock.json"))
        provenance=prov["oracle_provenance"];upstream="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
        need(lock["format"]=="heptatorch.pytorch-oracle-lock.v1" and lock["inventory_commit"]==inventory["commit"]==upstream
             and lock["inventory_tag"]=="v2.15.0" and lock["release_source_equivalence"]["inventory_commit"]==upstream
             and lock["release_source_equivalence"]["wheel_build_commit"]==lock["oracle"]["git_commit"],"unchanged original oracle lock")
        need(provenance["expected"]==lock["oracle"] and provenance["release_source_equivalence"]==lock["release_source_equivalence"]
             and provenance["lock_sha256"]==pin(lock_raw)["sha256"] and provenance["lock_path"]==reference_repository+"/compatibility/pytorch-oracle-lock.json"
             and provenance["metadata_error"] is None,"complete actual original expected oracle")
        original=oracle_raw.decode();begin=original.index("DIRECT = OBSERVED.get(");end=original.index("PROVENANCE = ",begin)
        original_checks=original[begin:end];tree=ast.parse(original_checks)
        need([x.targets[0].id for x in tree.body]==["DIRECT","DOWNLOAD","CHECKS"] and all(isinstance(x,ast.Assign) for x in tree.body),
             "unchanged original eleven-predicate expression")
        context=dict(OBSERVED=provenance["observed"],EXPECTED=lock["oracle"])
        exec(compile(original_checks,"unchanged-original-eleven-checks","exec"),context,context)
        need(context["CHECKS"]==provenance["checks"] and len(context["CHECKS"])==11 and all(v is True for v in context["CHECKS"].values()),
             "all11 original predicates independently recomputed")
'''
    change('        fields=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version",',check_block+'        fields=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version",',scope='Add independent original11 evaluation and exact complete actual custody/input joins.')
    change('            need(nr["status"]=="PASS_NORMAL_REQUEST_AND_COMPLETE_SELECTED_OWNER"',
           '            bounded_supported=spec["name"] in bounded_cases\n            if bounded_supported:need(spec==bounded_cases[spec["name"]],"exact full original supported specification")\n            need(nr["status"]=="PASS_NORMAL_REQUEST_AND_COMPLETE_SELECTED_OWNER"')
    change('and nr["observed_matmul_status"]==spec["error"] and tr["actual_pid"]==receipt["pid"]',
           'and nr["observed_matmul_status"]==(0 if bounded_supported else spec["error"]) and tr["actual_pid"]==receipt["pid"]')
    change('            if spec["error"]==0:','            if spec["error"]==0 or bounded_supported:')
    change('(successes,exceptions,grad,values)==(70,18,6,408),"whole fixed70+18+6 and408 values"',
           '(successes,exceptions,grad,values)==(72,18,4,416),"whole fixed72+18+4 and416 values"')
    change('whole_report_native_frames=2218,whole_report_Owner_endpoints=4436','whole_report_native_frames=2332,whole_report_Owner_endpoints=4664')
    change('                      entire_before_after_custody_equal=True)',
           '                      entire_before_after_custody_equal=True,independent_pure_report=pin(pure_raw),\n                      all11_original_predicates_independently_recomputed=True,original11_expression=pin(original_checks.encode()),\n                      complete_original_private_records=17467,complete_original_official_records=12567,\n                      all_current_pure_inputs_reread=True,exact_two_new_supported_forward_cases=2,\n                      exact_two_backward_fixed_Torch_reference_present=False,same_image_AD48_strict_is_separate=True)')
    change('PASS_ALL70_FORWARD_NUMERICS_AND_ALL94_EXPLICIT_SCOPE_WITH_ACTUAL_FIXED_TORCH','PASS_ALL72_FORWARD_NUMERICS_AND_ALL94_EXPLICIT_SCOPE_WITH_ACTUAL_FIXED_TORCH',count=2)
    reverse=raw
    for e in reversed(edits):
        need(reverse.count(e['after'])==e['count'],'exact comparator inverse context');reverse=reverse.replace(e['after'],e['before'])
    need(reverse==original,'whole original94 comparator inverse');compile(raw,'derived-strict94','exec',dont_inherit=True)
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);save(out/'compare.py',raw.encode());save(out/'basis-original-compare94.py',original.encode())
    for name in ('tests/pytorch_oracle.py','compatibility/pytorch-oracle-lock.json','compatibility/upstream-lock.json'):save(out/'original-oracle'/name,read(HERE/'original-oracle'/name))
    dump(out/'whole-original-comparator-inverse.json',dict(basis=pin(original.encode()),derived=pin(raw.encode()),edits=edits,whole_inverse=True,original92_numeric_semantic_comparisons_unchanged=True,exact_new_original_literal_F64_cases=2,all14_fields_unchanged=True,actual_native=pin(nr),actual_pure=pin(pr)))
    dump(out/'source-index.json',dict(schema='heptatorch.combined2851.strict94-actual-report-bound-source.v1',files={p.relative_to(out).as_posix():pin(read(p)) for p in sorted(out.rglob('*')) if p.is_file()},actual_native=pin(nr),actual_pure=pin(pr)))
    need(read(a.native_report)==nr and read(a.pure_report)==pr and AUDIT==dict(process_attempts=0,torch_import_attempts=0),'all complete actual inputs unchanged and no execution')
    print(json.dumps(dict(status='PASS_ORIGINAL94_WHOLE_COMPARATOR_INVERSE_AND_BOUNDED_TWO_LITERAL_SUPPORT',source_index=pin(read(out/'source-index.json')),audit=AUDIT,native_or_Torch_executed=False)),flush=True)
if __name__=='__main__':main()
