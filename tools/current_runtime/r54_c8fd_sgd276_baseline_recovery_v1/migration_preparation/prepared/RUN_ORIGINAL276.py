#!/usr/bin/env python3
"""Run the unchanged dual-custody 276 cases under the original900-second supervisor."""
import ast,hashlib,json,os,stat,sys,time,traceback
from pathlib import Path,PurePosixPath
FIXED=json.loads(r'''{"schema":"r54.c8fd.sgd276.original900-supervisor.v1","controller_path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-sgd276-migration-controls-v1/RUN_ORIGINAL276.py","repository":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-sgd276-static-v1/inputs/repository","output":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-sgd276-dual-custody-actual-v1","baseline":{"index":{"bytes":23205,"sha256":"6ca4eb49ca8245fd5a1c7c22095b808cc4e7f361f65095f22b6f5eae890515f5"},"build":{"bytes":107522,"sha256":"055a1dc855907db7df69e0b854269759616ab135717c0ca10e364b3cf84e1614"},"native":{"bytes":16764928,"sha256":"b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6"}},"base_root":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-sgd276-b7c2-baseline-v1","current":{"schema":"r54.c8fd.original3043.exact-target.v1","pinned_main":"ca3d16e57d63428af40847d411b5047fe1c87838","composition":{"bytes":22939,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-candidate-source-v5b/SOURCE_INDEX.json","sha256":"c8fd9ba14e923944698af07fe164892645bd7074c628b1cf19a483e5ead4e98a"},"canonical_source_index":{"bytes":41463,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/CANONICAL_SOURCE_INDEX.json","sha256":"e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672"},"origin_source_index":{"bytes":41460,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/ORIGIN_SOURCE_INDEX.json","sha256":"0dd9e43aae796df57d0469b4817ad83385351ab8da82d34f75885e708214273e"},"member_path_map":{"bytes":96385,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/MEMBER_PATH_MAP.json","sha256":"60ccb3bdcd74ff4d55f79be3ac76faa6f442eaebb7916162557a890020f6a22d"},"limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096},"native":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-cold-v4/native/heptatorch","bytes":16773120,"sha256":"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef"},"counts":{"functions":4470,"blocks":44361,"instructions":211340,"external_calls":26478,"unit_count":64},"client_roots":{"matching":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/candidate/client14","canonical":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/candidate/canonical-client14"},"cold_builds":[{"native":{"bytes":16773120,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-cold-v4/native/heptatorch","sha256":"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef"},"report":{"bytes":109077,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-cold-v4/native/build.json","sha256":"c958e7c2c8780429c99aecb705535ddc22ffb7922df9522654f755e761a53254"}},{"native":{"bytes":16773120,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-cold-v5/native/heptatorch","sha256":"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef"},"report":{"bytes":109082,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-cold-v5/native/build.json","sha256":"40842f42517ef407a5d14a594917d1c35d9e189bf4ecdcd58db885da400fc3ca"}}],"source_success":{"handoff":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-actual-v5/HANDOFF.json","bytes":7638,"sha256":"43f70f6baeaf25f3a2530a0fb829acb84106da6a6fa8fec4016c1828e0e5aa5f"},"final_report":{"bytes":9731,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-actual-v5/FINAL_REPORT.json","sha256":"74b63ec9f111ec318ccd281032e03b62904c7e0bfc4e1bf70d3b0e4a18a91a48"},"parent_report":{"bytes":27336,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-proposal-v5/REPORT.json","sha256":"12890bf2c4f3ff3b505fca90a121541efce4e0f399348dcca27de1fad74b69ef"},"qualification":"PASS_ORIGINAL64_14_CURRENT4470_CLIENT_OWNER_ADJOINT_ALL_QUERY","status":"PASS_ACTUAL_CURRENT_C8FD_COMPLETE_SOURCE_AND_ORIGINAL_POPULATIONS","outer_job":"1a2c41a6756-49c7-1b083","actual_cold":null,"actual_native":null}},"resource":{"qualifier_seconds":900,"group_seconds":600,"native_session_seconds":120,"child_cleanup_seconds":10,"new_cpu_limit":null,"new_memory_limit":null,"new_outer_timeout":null},"required_controls":{"bytes":6702,"sha256":"9a00629268f98b08f1ffc062d2b2e527b6cf8d6b982ba22b6c3a726ec66e710a"},"current_rows":{"bytes":1991,"sha256":"10ca5bf68c2753e25722187ba175d32f50df510380303664cee94d2fc126e835"},"migration_controls":{"bytes":1587,"sha256":"91adeab94558096af6301341c45811ed86b279d549a7b6431e87377d5bfaf668"},"migration_rows":{"bytes":260999,"sha256":"35493c574048ee7fb70cac43b11e76d7971f7ea5f47d239064ee171b5adc5362"},"migration_output":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-sgd276-b7c2-migration-v1","static_report":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-sgd276-static-v1/static-control-v1/REPORT.json","bytes":18274,"sha256":"a82f1ffb5e8df9121cf40593185dea6b86d6d99e10dcfe88fe26cef34e2b95c8"},"original_ci":{"bytes":4729,"sha256":"1642e5215dbfab6ce6547497e6c5d1feed1643acafde729aeff71bc86284898e"},"qualifier":{"bytes":9669,"sha256":"88e70ff46067aa064a7a18ed347d79a15df5bcc6f17dfc8a0a379f67891850fe"}}''')
REPO=Path(FIXED["repository"])
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def unique(pairs):
 result={}
 for key,value in pairs:
  need(key not in result,"duplicate JSON key")
  result[key]=value
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode("ascii")
def snapshot(s):
 return {k:getattr(s,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns","st_mode","st_nlink","st_uid","st_gid")}
def ordinary_absolute(path):
 p=Path(path)
 need(p.is_absolute()and str(p)==str(path)and ".."not in p.parts,"absolute ordinary path")
 need(not any(x.is_symlink()for x in(p,*p.parents)),"no symbolic path components")
 return p
def read_exact(row,expected_snapshot=None):
 need(set(row)=={"path","bytes","sha256"}and type(row["bytes"])is int and row["bytes"]>=0,"exact complete input row")
 p=ordinary_absolute(row["path"])
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link file")
  raw=f.read(row["bytes"]+1);b=os.fstat(f.fileno())
 c=p.lstat();need(snapshot(a)==snapshot(b)==snapshot(c),"stable entire input")
 need(pin(raw)==ident(row),"complete file identity "+str(p))
 if expected_snapshot is not None:need(snapshot(c)==expected_snapshot,"original file identity unchanged")
 return raw,snapshot(c)
def relative(name):
 p=PurePosixPath(name)
 need(type(name)is str and name and str(p)==name and not p.is_absolute()and ".."not in p.parts,"safe complete relative member")
 return Path(*p.parts)
def fsync_dir(path):
 fd=os.open(str(ordinary_absolute(path)),os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
def put(root,name,raw,mode=0o400):
 p=ordinary_absolute(root/relative(name));p.parent.mkdir(parents=True,exist_ok=True)
 ordinary_absolute(p)
 with p.open("xb")as f:
  f.write(raw);f.flush();os.fchmod(f.fileno(),mode);os.fsync(f.fileno())
 fsync_dir(p.parent)
 row=dict(path=str(p),**pin(raw));again,_=read_exact(row)
 need(again==raw,"whole newly written file equality")
 return row
def put_json(root,name,value):return put(root,name,enc(value))

def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unoptimized Python -I -S -B")
    request_raw=sys.stdin.buffer.read(1048577);need(len(request_raw)<=1048576,"bounded complete original276 request")
    q=parse(request_raw)
    need(set(q)=={"schema","controller","repository","output","resource","required_controls","current_rows","migration_controls","migration_actual"},"closed complete original276 request")
    for name in("schema","repository","output","resource"):
        need(q[name]==FIXED[name],"fixed original276 "+name)
    need(q["controller"]["path"]==FIXED["controller_path"],"exact original276 controller path")
    controller,_=read_exact(q["controller"]);need(controller==Path(__file__).read_bytes(),"whole actual original276 controller")
    for name in("required_controls","current_rows","migration_controls"):
        need(pin(enc(q[name]))==FIXED[name],"whole complete frozen "+name)
    need(len(q["required_controls"])==23,"all23 original and already-reviewed controls")
    initial={}
    all_rows=[q["controller"],*q["required_controls"],*q["current_rows"],*q["migration_controls"],FIXED["static_report"]]
    for row in all_rows:
        raw,snap=read_exact(row);initial[row["path"]]=(row,snap)
        if row["path"].endswith(".py"):ast.parse(raw,filename=row["path"])
    need(parse(read_exact(FIXED["static_report"])[0])["status"]=="PASS_COMPLETE_DUAL_CUSTODY_ADAPTATION_ONLY","actual complete 14-inverse/12-negative control")
    actual=q["migration_actual"]
    need(set(actual)=={"report","handoff","durable_job_id"}and type(actual["durable_job_id"])is str and actual["durable_job_id"],"bind the actual completed migration job")
    for name in("report","handoff"):
        need(type(actual[name])is dict and actual[name]["path"]==FIXED["migration_output"]+"/"+name.upper()+".json","bind complete actual migration "+name)
        raw,snap=read_exact(actual[name]);initial[actual[name]["path"]]=(actual[name],snap)
    migration=parse(read_exact(actual["report"])[0]);handoff=parse(read_exact(actual["handoff"])[0])
    need(handoff["report"]==actual["report"]and migration["status"]==handoff["status"]=="PASS_ALL245_EXACT_BASELINE_MIGRATION_AND_ORIGINAL_V_BUILD_ONLY","actual complete migrated baseline")
    need(migration["ready_for_original276"]is True and handoff["ready_for_original276"]is True and migration["atomic_target_published"]is True,"atomic complete target and ready handoff")
    parent=ordinary_absolute(FIXED["base_root"]);output=ordinary_absolute(FIXED["output"])
    need(handoff["target"]==str(parent)and migration["target"]==str(parent),"exact migrated baseline target")
    need(migration["restored_archive_members"]==245 and migration["added_byte_identical_aliases"]==1 and migration["source110"]==110 and migration["original_inputs70"]==70 and migration["original_objects64"]==64 and migration["original_recorded_processes65"]==65 and migration["original_limits14"]==14,"full migrated original populations")
    need(handoff["native"]==migration["native"]==dict(path=str(parent/"native/heptatorch"),**FIXED["baseline"]["native"]),"exact original b7c2 executable")
    need(handoff["composition"]==migration["composition"]==dict(path=str(parent/"SOURCE_INDEX.json"),**FIXED["baseline"]["index"]),"original composition alias")
    need(handoff["original_build"]==migration["original_build"]==dict(path=str(parent/"native/build.json"),**FIXED["baseline"]["build"]),"whole unchanged original b7c2 build")
    migrated_custody=None;inverse=None
    for name in("custody","complete_inverse"):
        need(handoff[name]==migration[name],"exact complete migration "+name)
        raw,snap=read_exact(handoff[name]);initial[handoff[name]["path"]]=(handoff[name],snap)
        if name=="custody":migrated_custody=parse(raw)
        else:inverse=parse(raw)
    need(pin(enc(inverse["rows"]))==FIXED["migration_rows"],"whole245 migration forward and reverse mapping")
    for row in inverse["rows"]:
        member=dict(path=row["target_path"],**ident(row["original"]))
        _,snap=read_exact(member);initial[member["path"]]=(member,snap)
    source_handoff=parse(read_exact(FIXED["current"]["source_success"]["handoff"])[0])
    source_report=parse(read_exact(FIXED["current"]["source_success"]["final_report"])[0])
    for item in(source_handoff,source_report):
        need(item["status"]==FIXED["current"]["source_success"]["status"]and item["actual_source"]==item["full_SOURCE_admission"]==FIXED["current"]["source_success"]["qualification"],"actual current original64/14/4470 full SOURCE")
        need(item["source_index"]==FIXED["current"]["canonical_source_index"]and item["original_index"]==FIXED["current"]["origin_source_index"],"exact current SOURCE index pair")
        need(item["pending_historical_semantic_groups"]==[]and item["full_original_semantic_core_reexecuted"]is True and item["actual_model"]["all_original_populations_reexecuted"]is True,"all original SOURCE populations")
    need(source_report["counts"]==FIXED["current"]["counts"]and source_report["prior_qualification_transferred"]is False,"current4470 exact counts without transferred qualification")
    need(source_handoff["actual_cold"]is None and source_handoff["actual_native"]is None,"SOURCE receipt does not grant cold or native acceptance")
    need(not os.path.lexists(output)and not output.is_relative_to(parent),"fresh separate original276 output")
    sys.path.insert(0,str(REPO/"tests/integrated_compat_r53_v1"))
    import common as C
    import verify as V
    frozen,_=C.frozen_inputs()
    base_custody=V.build(parent/"candidate",parent/"SOURCE_INDEX.json",FIXED["baseline"]["index"]["sha256"],parent/"native/heptatorch",FIXED["baseline"]["native"]["sha256"],parent/"native/build.json",frozen)
    need(base_custody==migrated_custody,"complete baseline V.build freshly equals migrated custody")
    current=FIXED["current"];current_root=Path(current["composition"]["path"]).parent
    current_native=Path(current["native"]["path"]);current_build=Path(current["cold_builds"][0]["report"]["path"])
    custody=V.build(current_root/"candidate",current_root/"SOURCE_INDEX.json",current["composition"]["sha256"],current_native,current["native"]["sha256"],current_build,frozen)
    need(custody["native"]==ident(current["native"])and custody["build_report"]==ident(current["cold_builds"][0]["report"]),"exact a49 current first cold record")
    bound={path:ident(row)for path,(row,snap)in initial.items()}
    for selected in(base_custody,custody):
        need(len(selected["files"])==110 and len(selected["build_artifacts"])==128 and len(selected["build_source_inputs"])==68 and len(selected["toolchain_input_pins"])==2 and len(selected["compiler_and_linker_processes"])==65 and len(selected["limits"])==14,"each original110/70/64/65/14 build custody")
        for collection in(selected["bound_inputs"],selected["build_artifacts"]):
            for path,identity in collection.items():
                need(path not in bound or bound[path]==identity,"no conflicting exact baseline/current bound input")
                bound[path]=identity
    qualifier=REPO/"tests/integrated_sgd_names_r54_v1/qualify_current_c8fd.py"
    need(C.file_pin(qualifier)==FIXED["qualifier"],"unchanged already-reviewed dual qualifier")
    output.mkdir(mode=0o700,parents=False)
    put(output,"REQUEST.original.json",request_raw);put(output,"CONTROLLER-ci-current.py",controller)
    C.write(output/"CUSTODY-baseline-supervisor.json",base_custody)
    C.write(output/"CUSTODY-current-supervisor.json",custody)
    report={"schema":FIXED["schema"],"status":"RUNNING","native":custody["native"],
        "native_images":{"baseline":base_custody["native"],"candidate":custody["native"]},
        "new_cold_build_performed":False,"complete_original_cold_build_verified":True,
        "current_SOURCE_receipts":FIXED["current"]["source_success"],"current_full_SOURCE_recorded_pass":True,
        "migration_actual":actual,"baseline_failures_retained":True,"original_qualifier_supervisor_seconds":900,
        "per_group_seconds":600,"per_native_session_seconds":120,"original_timeout_cleanup_seconds":10,
        "fresh_machine_graph_reaudit_performed":False,"full3043_qualified":False,"full_optimizer_contract_qualified":False,
        "full_pytorch_rewrite_complete":False}
    C.write(output/"REPORT.json",report)
    try:
        qualify=[sys.executable,"-I","-S","-B",str(qualifier),
            "--base",str(parent),"--candidate",str(current_root),
            "--base-native-build",str(parent/"native"),"--native-build",str(current_native.parent),
            "--output",str(output/"qualification")]
        report['qualification_process'] = C.child(qualify, output, 'qualify', 900)
        checked = C.read(output / 'qualification/REPORT.json')
        C.need(report['qualification_process']['status'] == 'PASS'
               and checked['status'] == 'PASS_FINITE_COMPARISON'
               and checked['candidate_passed'] == 112 and checked['regression_passed'] == 52
               and checked['native_processes'] == 276 and checked['all_inputs_unchanged']
               and checked['native'] == custody['native']
               and checked['native_images'] == report['native_images']
               and checked['named_cases_per_client'] == 56 and checked['original_sgd_cases_per_client'] == 26
               and checked['planned_native_processes'] == 276 and len(checked['groups']) == 6,
               'entire strict native comparison')
        need([(g['label'],g['role'],g['total'])for g in checked['groups']]==
             [(label,role,total)for label,total in(('baseline',56),('candidate',56),('regression',26))
              for role in frozen['roles']],"all original groups in original order")
        for label,expected in(('baseline',base_custody),('candidate',custody)):
            path=output/'qualification'/('CUSTODY-'+label+'.json')
            need(C.read(path)==expected and C.file_pin(path)==checked['complete_custody_files'][label],
                 "whole postqualification original build custody")
        need(all(g.get('complete_capture')for g in checked['groups']),"all276 complete original captures")
        need(all(g['status']=='PASS'for g in checked['groups']if g['label']!='baseline'),
             "all original current56 and lifecycle26 pass; preserve baseline failures")
        report.update(status='PASS_FINITE_SGD_COMPARISON', baseline_passed=checked['baseline_passed'],
                      candidate_passed=112, regression_passed=52, native_processes=276,
                      native_frame_pairs=checked['native_frame_pairs'],
                      qualification_report=C.file_pin(output / 'qualification/REPORT.json'))
    except BaseException:
        report.update(status='FAIL', error=traceback.format_exc())
    changed = C.unchanged(bound)
    for path,(row,snap)in initial.items():
        try:read_exact(row,snap)
        except BaseException as error:changed.append(dict(path=path,reason="original input identity changed",error=repr(error)))
    report.update(all_original_inputs_unchanged=not changed, changed_inputs=changed)
    if changed:
        report['status'] = 'FAIL'
    C.write(output / 'REPORT.json', report)
    for p in sorted(output.rglob("*")):
        if p.is_file()and not p.is_symlink():
            with p.open("rb")as stream:os.fsync(stream.fileno())
    for p in sorted((p for p in output.rglob("*")if p.is_dir()),key=lambda p:len(p.parts),reverse=True):fsync_dir(p)
    fsync_dir(output)
    put_json(output,"HANDOFF.json",dict(schema=FIXED["schema"],status=report["status"],
        report=dict(path=str(output/"REPORT.json"),**C.file_pin(output/"REPORT.json")),
        original276_pass=report["status"]=="PASS_FINITE_SGD_COMPARISON",
        native_images=report["native_images"],current_SOURCE_receipts=report["current_SOURCE_receipts"],
        full3043_qualified=False,full_optimizer_contract_qualified=False,whole_pytorch_rewrite_complete=False))
    print(C.json_bytes({k: report.get(k) for k in ('status', 'candidate_passed', 'regression_passed',
                      'native_processes', 'native_frame_pairs')}).decode(), flush=True)
    return 0 if report['status'] == 'PASS_FINITE_SGD_COMPARISON' else 1


if __name__ == '__main__':
    raise SystemExit(main())
