#!/usr/bin/env python3
"""Run original normal4 numerical/Owner predicates and full raw replay on exact2743."""
import argparse,hashlib,importlib.util,json,os,platform,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
OLD_ROOT="/home/agent/heptatorch-native-r3-recovery-v27"
SOURCE="f1f3d01ae9885cd89d89bcf522117760e3a85c2935045fcc382927489145e2f6"
NATIVE="55765e6f65aea7623bdff022ef848e4a3283d74a64011cba8fad3b04b26a8706"
BASIS_PINS={
 "basis-prepare-normal4-v2.py":dict(bytes=3038,sha256="d367581bb03da0695642586adcf02767e5ca71559115411b896148ceeec0aa1f"),
 "basis-bootstrap-normal4-v2.py":dict(bytes=5846,sha256="25d64f7bb87eb3f4102af413eda2bc4f131ae685616cd056fd73308897c3c30a"),
 "basis-bootstrap-normal4-v3.py":dict(bytes=6777,sha256="a967dcf1b65ceeb4228c54f90c7b12a9865c33777b744abedfc82222733c977a"),
 "basis-bootstrap-normal4-v4-data.py":dict(bytes=7440,sha256="adc5474695dcaf4c0c6d50a60fd31fee1139ef05070894dbfd120424bf6f37f9"),
}
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(path,value):
 with path.open("xb") as f:f.write(encoded(value))
def derive(original,edits):
 value=original.decode();log=[]
 for old,new in edits:
  count=value.count(old)
  need(count>0 and old!=new and new not in value,("whole counted reversible edit",old))
  value=value.replace(old,new);log.append(dict(before=old,after=new,count=count))
 inverse=value
 for row in reversed(log):
  need(inverse.count(row["after"])==row["count"],"whole source inverse cardinality")
  inverse=inverse.replace(row["after"],row["before"])
 need(inverse.encode()==original,"complete original producer recovered")
 return value.encode(),dict(original=pin(original),derived=pin(value.encode()),edits=log,complete_original_source_inverse=True)
def main():
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for name in ("repository","paired","parent-capsule","basis-restored","output"):
  parser.add_argument("--"+name,type=Path,required=True)
 a=parser.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"python3 -I -S -B required")
 need(sys.version_info[:2]==(3,12) and platform.system()=="Linux" and platform.machine()=="x86_64","actual Linux x86_64 Python3.12 CI")
 repo=a.repository.resolve(strict=True);paired=a.paired.resolve(strict=True)
 capsule=a.parent_capsule.resolve(strict=True);restored=a.basis_restored.resolve(strict=True)
 output=a.output.absolute()
 need(not output.exists(),"fresh functional producer output")
 output.mkdir(parents=True,exist_ok=False);(output/"source").mkdir();(output/"processes").mkdir()
 report=dict(schema="heptatorch.typed-clone-view2743.normal4-independent-CI.v1",status="FAIL_INCOMPLETE",
  commit=os.environ.get("GITHUB_SHA"),run_id=os.environ.get("GITHUB_RUN_ID"),
  source=SOURCE,native=NATIVE,processes=[],new_memory_tampering_tests=False,
  full_typed_clone_view_qualification=False,full_pytorch_rewrite_complete=False,
  prior_numerical_PASS_transferred=False,old_local_failures_removed=False)
 try:
  need(paired.name=="paired","original paired output component")
  native=paired/"native-first/heptatorch"
  need(pin(native.read_bytes())==dict(bytes=10473472,sha256=NATIVE),"whole exact new2743 ELF")
  need(pin((paired/"composed/aggregate.hepta").read_bytes())==dict(bytes=9070666,sha256=SOURCE),"whole exact new2743 HIA")
  cold=json.loads((paired/"report.json").read_bytes())
  need(cold["status"]=="PASS_TYPED_CLONE_OF_VIEW2743_PAIRED_COLD_BUILD_ONLY" and cold["functions"]==2743
       and cold["source"]["sha256"]==SOURCE and cold["native_sha256"]==NATIVE
       and cold["complete_products_identical"] and cold["all_inputs_unchanged"] and cold["complete_parent_inverse"],
       "actual new2743 two-cold admission")
  restoration=json.loads((restored/"report.json").read_bytes())
  need(restoration["status"]=="PASS_COMPLETE_ARCHIVE_AND_INDEPENDENT_RESTORED_NORMAL4_PURE"
       and restoration["complete_original_files"]==2293 and restoration["complete_original_bytes"]==505889723,
       "complete whole original normal4 corpus freshly restored")
  index_path=repo/"reports/native_typed_clone2732_normal4_cloud_complete_v1/archive-index.json"
  index_raw=index_path.read_bytes()
  need(pin(index_raw)==dict(bytes=1575659,sha256="54fbc1266dd95c7655c8023640c6e8505ac1420805717b64f51c47ca0322d416"),"whole original fixed normal4 archive index")
  index=json.loads(index_raw);tree=restored/"tree"
  bases={}
  for name,expected in BASIS_PINS.items():
   raw=(HERE/name).read_bytes();need(pin(raw)==expected,"whole bootstrap source "+name);bases[name]=raw
   (output/"source"/name).write_bytes(raw)
  old_bootstrap=bases["basis-bootstrap-normal4-v2.py"].decode()
  next_bootstrap=bases["basis-bootstrap-normal4-v3.py"].decode()
  old_guard_start=old_bootstrap.index(" if event in ('os.system','os.exec')")
  old_guard_end=old_bootstrap.index(" if event=='import'",old_guard_start)
  next_guard_start=next_bootstrap.index(" if event=='os.fork':")
  next_guard_end=next_bootstrap.index(" if event=='import'",next_guard_start)
  observed,guard_proof=derive(bases["basis-bootstrap-normal4-v2.py"],[
   ("NEW=R/'normal4-current2743-v2'","NEW=R/'normal4-current2743-v3'"),
   (old_bootstrap[old_guard_start:old_guard_end],next_bootstrap[next_guard_start:next_guard_end]),
  ])
  need(observed==bases["basis-bootstrap-normal4-v3.py"],"whole failed bootstrap2 to successor3 inverse")
  save(output/"source/original-OwnerSession-bootstrap-inverse.json",guard_proof)
  data_inverse_raw=(HERE/"bootstrap-data-inverse.json").read_bytes()
  need(pin(data_inverse_raw)==dict(bytes=2053,sha256="89d298a22aff2f2eebb686eec4f35e1f94f734be7aa1ad08a3c3a7557462f9d9"),"whole immutable desktop path derivation")
  data_inverse=json.loads(data_inverse_raw)
  observed,data_path_proof=derive(bases["basis-bootstrap-normal4-v3.py"],[
   (row["before"],row["after"]) for row in data_inverse["edits"]
  ])
  need(data_path_proof["edits"]==data_inverse["edits"] and observed==bases["basis-bootstrap-normal4-v4-data.py"],
       "complete original bootstrap3 to explicit desktop path successor")
  save(output/"source/desktop-path-bootstrap-inverse.json",data_path_proof)
  # Each substitution changes source locations or producer metadata only.
  # All original Tensor, complete Owner, publication, release and replay predicates survive whole inverses.
  for path in (output,tree,paired.parent,restored,index_path,native):
   need("'" not in str(path) and "\\" not in str(path) and "\n" not in str(path),"literal-safe CI source path")
  prep,prep_proof=derive(bases["basis-prepare-normal4-v2.py"],[
   ("R=Path('"+OLD_ROOT+"')","R=Path("+repr(str(output))+")"),
   ("TREE=R/'normal4-basis-restored/tree'","TREE=Path("+repr(str(tree))+")"),
   ("NEW=R/'normal4-current2743-v2/source'","NEW=R/'normal4-current2743-v3/source'"),
   (OLD_ROOT+"/local-cold2743-v3",str(paired.parent)),
  ])
  prep_path=output/"source/prepare.py";prep_path.write_bytes(prep);save(output/"source/prepare-inverse.json",prep_proof)
  bootstrap,bootstrap_proof=derive(bases["basis-bootstrap-normal4-v4-data.py"],[
   ("R=Path('"+OLD_ROOT+"')","R=Path("+repr(str(output))+")"),
   ("RESTORED=R/'normal4-basis-restored'","RESTORED=Path("+repr(str(restored))+")"),
   ("INDEX=R/'repository/reports/native_typed_clone2732_normal4_cloud_complete_v1/archive-index.json'","INDEX=Path("+repr(str(index_path))+")"),
   ("BINARY=R/'local-cold2743-v3/paired/native-first/heptatorch'","BINARY=Path("+repr(str(native))+")"),
  ])
  bootstrap_path=output/"source/bootstrap-native.py";bootstrap_path.write_bytes(bootstrap)
  save(output/"source/native-bootstrap-inverse.json",bootstrap_proof)
  supervisor_path=capsule/"source/tests/current_runtime_process.py"
  supervisor_raw=supervisor_path.read_bytes()
  need(pin(supervisor_raw)==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original process supervisor")
  spec=importlib.util.spec_from_file_location("typed_view2743_normal4_original_supervisor",supervisor_path)
  supervisor=importlib.util.module_from_spec(spec);spec.loader.exec_module(supervisor)
  def execute(label,path):
   directory=output/"processes"/label;directory.mkdir()
   argv=[sys.executable,"-I","-S","-B",str(path)]
   save(directory/"request.json",dict(argv=argv,cwd=str(output),timeout_seconds=900))
   receipt=supervisor.execute(argv,directory,900,cwd=output);report["processes"].append(dict(stage=label,receipt=receipt))
   need(json.loads((directory/"runner.json").read_bytes())==receipt,"complete actual supervisor receipt")
   for channel in ("stdout","stderr"):
    need(pin((directory/("runner."+channel)).read_bytes())==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),"whole actual child stream")
   need(receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
        and receipt["stderr_bytes"]==0 and not receipt["forced_cleanup"] and not receipt.get("timed_out")
        and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"]
        and not receipt["terminated_process_groups"],"actual stage success with both EOF and complete cleanup: "+label)
   return receipt
  execute("prepare",prep_path)
  execute("normal4-native",bootstrap_path)
  native_root=output/"normal4-current2743-v3"
  native_report=json.loads((native_root/"native4-v1/report.json").read_bytes())
  native_bootstrap=json.loads((native_root/"bootstrap-outcome.json").read_bytes())
  need(native_report["status"]=="PASS_TYPED_CLONE2743_NORMAL4_NATIVE" and len(native_report["rows"])==4
       and len(native_report["sessions"])==4 and not native_report["failures"]
       and native_report["source"]==SOURCE and native_report["native"]==NATIVE,
       "all four actual2743 original normal Tensor lifecycles")
  need(native_bootstrap["status"]=="PASS_NEW2743_ORIGINAL_NORMAL4_NATIVE"
       and len(native_bootstrap["permitted_native_processes"])==4
       and native_bootstrap["frozen_input_census_unchanged"] and not native_bootstrap["audit_violations"],
       "all four original OwnerSession fork/exec contracts and unchanged2293 originals")
  for row in native_report["sessions"]:
   need(row["exit_code"]==0 and row["stdout_EOF"] and row["stderr_EOF"],"all actual native session terminals")
  need(sum(row["frames"] for row in native_report["sessions"])==56 and
       sum(row["owner_observations"] for row in native_report["sessions"])==64,"whole unchanged56-frame64-Owner population")

  original_path=index["original_pure_controller"];original_row=index["files"][original_path]
  original_pure=(tree/original_path.lstrip("/")).read_bytes()
  need(pin(original_pure)=={k:original_row[k] for k in ("bytes","sha256")},"whole complete old pure controller")
  pure_root=output/"normal4-current2743-pure-v1";pure_source=pure_root/"source";pure_source.mkdir(parents=True)
  pure,pure_proof=derive(original_pure,[
   ("2732","2743"),
   ("42f5a3e42cab8a614f7d4999bb9ccb9075a7354c76326ee7127014e5803cbfea",SOURCE),
   ("db4350607cae8c26f327fd92186af41de16ede6717f213f7c343e0ff26c743df",NATIVE),
   ("ROOT=Path('/home/agent/heptatorch_native_gap_r3_restored/cloud-normal2743-four-v5')","ROOT=Path("+repr(str(native_root))+")"),
  ])
  (pure_source/"basis-complete-pure-controller.py").write_bytes(original_pure)
  pure_path=pure_source/"replay.py";pure_path.write_bytes(pure)
  save(pure_source/"controller-inverse.json",pure_proof)
  btext=bootstrap.decode()
  audit_start=btext.index(" if event=='subprocess.Popen':")
  audit_end=btext.index(" if event=='import'",audit_start)
  audit_old=btext[audit_start:audit_end]
  audit_new=(" if event=='subprocess.Popen' or event in ('os.system','os.exec') or event.startswith(('os.fork','os.spawn','os.posix_spawn')):\n"
             "  violations.append(event);raise RuntimeError('complete pure replay cannot start any child')\n")
  native_call=(" producer=load(SOURCE/'run.py','current2743_original_normal4_producer')\n"
               " producer.main()\n"
               " need(len(native_calls)==4 and not violations,'exactly four normal new-native child processes')\n"
               " status='PASS_NEW2743_ORIGINAL_NORMAL4_NATIVE'\n")
  pure_call=(" load(Path("+repr(str(pure_path))+"),'current2743_original_complete_pure_controller')\n"
             " need(not native_calls and not violations,'complete actual normal4 pure replay starts zero children')\n"
             " status='PASS_NEW2743_ORIGINAL_NORMAL4_PURE'\n")
  pure_bootstrap,pure_bootstrap_proof=derive(bootstrap,[
   ("SOURCE=NEW/'source'\n","SOURCE=NEW/'source'\nPURE_SOURCE=Path("+repr(str(pure_source))+")\n"),
   ("scopes=(str(TREE)+os.sep,str(SOURCE)+os.sep)","scopes=(str(TREE)+os.sep,str(SOURCE)+os.sep,str(PURE_SOURCE)+os.sep)"),
   (audit_old,audit_new),(native_call,pure_call),
   ("(NEW/'bootstrap-outcome.json')","(PURE_SOURCE.parent/'bootstrap-outcome.json')"),
   ("FAIL_BEFORE_OR_DURING_NEW_NATIVE","FAIL_BEFORE_OR_DURING_COMPLETE_PURE"),
  ])
  pure_bootstrap_path=output/"source/bootstrap-pure.py";pure_bootstrap_path.write_bytes(pure_bootstrap)
  save(output/"source/pure-bootstrap-inverse.json",pure_bootstrap_proof)
  execute("normal4-pure",pure_bootstrap_path)
  pure_report=json.loads((pure_root/"pure4-v1/report.json").read_bytes())
  pure_complete=json.loads((pure_root/"pure4-v1/complete-readback.json").read_bytes())
  pure_terminal=json.loads((pure_root/"bootstrap-outcome.json").read_bytes())
  need(pure_report["status"]=="PASS_TYPED_CLONE2743_NORMAL4_RAW_REPLAY" and
       pure_complete["status"]=="PASS_COMPLETE2743_NEW_CLOUD_NORMAL4_RAW_REPLAY"
       and pure_complete["cases"]==4 and pure_complete["frames"]==56 and pure_complete["owners"]==64
       and pure_complete["children_started"]==0 and pure_terminal["frozen_input_census_unchanged"]
       and pure_terminal["status"]=="PASS_NEW2743_ORIGINAL_NORMAL4_PURE",
       "complete independent new2743 raw replay")
  for key in ("rows","sessions","failures","source","native","sources","actual_reference","original_transport_proof"):
   need(pure_report[key]==native_report[key],"every original actual new-native field reconstructed "+key)
  need(not pure_terminal["permitted_native_processes"] and not pure_terminal["audit_violations"],"no pure child execution")
  for name,raw in bases.items():need((HERE/name).read_bytes()==raw,"whole fixed bootstrap basis unchanged")
  need(index_path.read_bytes()==index_raw and supervisor_path.read_bytes()==supervisor_raw,"whole reference index and supervisor unchanged")
  report.update(status="PASS_EXACT2743_ORIGINAL_NORMAL4_NATIVE_AND_COMPLETE_PURE",
   native_cases=4,native_frames=56,native_owners=64,
   logical_owner_bytes=pure_complete["complete_logical_owner_bytes"],
   whole_original_files_unchanged=2293,actual_native_children=4,pure_children=0,
   actual_torch_executed_in_this_job=False,complete_fixed_actual_reference_reused=True,
   all_original_numerical_Owner_publication_lifetime_predicates_unchanged=True,
   native_report=pin((native_root/"native4-v1/report.json").read_bytes()),
   pure_report=pin((pure_root/"pure4-v1/report.json").read_bytes()),
   complete_readback=pin((pure_root/"pure4-v1/complete-readback.json").read_bytes()),
   source_inverses=dict(prepare=prep_proof,native_bootstrap=bootstrap_proof,pure_controller=pure_proof,pure_bootstrap=pure_bootstrap_proof))
 except BaseException as error:
  report.update(status="FAIL_EXACT2743_ORIGINAL_NORMAL4_NATIVE_OR_PURE",
                error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
 save(output/"report.json",report)
 print(json.dumps({k:report.get(k) for k in ("status","native_cases","native_frames","native_owners",
       "logical_owner_bytes","actual_native_children","pure_children","error")},sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_EXACT2743_ORIGINAL_NORMAL4_NATIVE_AND_COMPLETE_PURE" else 1
if __name__=="__main__":raise SystemExit(main())
