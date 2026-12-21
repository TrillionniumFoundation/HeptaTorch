"""One public command: restore evidence, then independently verify the final 688 cases."""
import argparse,hashlib,importlib.util,json,os,signal,subprocess,sys,time
from pathlib import Path

def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args();root=Path(__file__).resolve().parent;out=args.output.resolve()
    assert not out.exists() and not out.is_relative_to(root)
    out.mkdir(parents=True,exist_ok=False)
    spec=importlib.util.spec_from_file_location("pair_public_restore",root/"restore.py")
    helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
    before={str(p):helper.identity(p) for p in sorted(root.rglob("*")) if p.is_file()}
    helper.save(out/"request.json",helper.encode(dict(argv=sys.argv,python=sys.executable,cwd=os.getcwd(),
        native_execution_requested=False,torch_execution_requested=False)))
    restored=out/"restored";start=time.monotonic();restoration=helper.restore(root,restored)
    session=restored/"session";frozen=session/"frozen-v1"
    plan="85cf3f11267a19b2a96b3de7a1df4cba60f1098e381485a23a573fbbdaed0121"
    fixture="9269602af5eb7db45dd21d3c14674cc505245bd25307c0c537c310b5528229fc"
    assert helper.identity(frozen/"cases-v1.json")["sha256"]==fixture
    assert helper.identity(frozen/"frozen-plan.json")["sha256"]==plan
    original=helper.read(session/"source/verify.py")[0]
    successor=helper.read(session/"source/verify_conditional_routing_v2.py")[0]
    assert hashlib.sha256(original).hexdigest()=="bdc51fe954bc846e3cd7500235957bd7cd9e13f34d066308cef614eed73748de"
    assert hashlib.sha256(successor).hexdigest()=="ebd0387079dbbb7b65e813259af4679d311fbb2f751dd6168e673f717471ef1a"
    historical=[]
    for folder,positive,negative,failed in (
        ("baseline-comparison-v1",32,40,616),
        ("candidate-comparison-v1",629,40,19),
        ("candidate-comparison-v2",640,40,8),
        ("candidate-comparison-v3",640,48,0)):
        report=json.loads(helper.read(session/folder/"report.json")[0])
        assert (report["positive_passed"],report["negative_passed"],len(report["failed_ids"]))==(positive,negative,failed)
        assert report["status"]==("FAIL_DIFFERENTIAL" if failed else "PASS_DIFFERENTIAL")
        assert not any(report[k] for k in ("source33_qualified","original35_qualified","default_promoted","full_rewrite_complete"))
        historical.append(dict(folder=folder,positive_passed=positive,negative_passed=negative,
                               failed_ids=report["failed_ids"],original_report=helper.identity(session/folder/"report.json")))
    profile=json.loads(helper.read(session/"native-candidate-v3/executed-source/native-profile.json")[0])
    assert profile["image"]["sha256"]=="0468134f6a0866760e8a155e1c727b567e9807fc1d0f89a4c00c3acf53f088a0"
    assert profile["source_sha256"]=="39915600f15a22da53554ac003fcef0dd2200e5fa976172ea0dc0d9f4817beaf"
    assert profile["tensor_kind_bias"]==256 and profile["real_tensor_kind_bias"]==0
    argv=[sys.executable,"-I","-S","-B",str(session/"source/verify_conditional_routing_v2.py"),
          "--frozen",str(frozen),"--plan-sha256",plan,"--torch",str(session/"torch-v1"),
          "--native",str(session/"native-candidate-v3"),"--output",str(out/"comparison")]
    control=out/"reader-control";control.mkdir()
    helper.save(control/"request.json",helper.encode(dict(argv=argv,cwd=str(out),timeout_seconds=300,stdin_bytes=0)))
    started=time.monotonic();timed_out=False
    with (control/"stdout.bin").open("xb") as so,(control/"stderr.bin").open("xb") as se:
        child=subprocess.Popen(argv,cwd=out,stdin=subprocess.DEVNULL,stdout=so,stderr=se,start_new_session=True)
        try:code=child.wait(timeout=300)
        except subprocess.TimeoutExpired:
            timed_out=True;os.killpg(child.pid,signal.SIGKILL);code=child.wait()
        so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
    terminal=dict(exit_code=code,timed_out=timed_out,elapsed_seconds=time.monotonic()-started,
                  stdout=helper.identity(control/"stdout.bin"),stderr=helper.identity(control/"stderr.bin"),
                  stdout_EOF=True,stderr_EOF=True)
    helper.save(control/"terminal.json",helper.encode(terminal))
    assert code==0 and not timed_out and terminal["stderr"]["bytes"]==0
    comparison=json.loads(helper.read(out/"comparison/report.json")[0])
    old=json.loads(helper.read(session/"candidate-comparison-v3/report.json")[0])
    for key in old:
        if key!="elapsed_seconds":assert comparison[key]==old[key],key
    assert (comparison["positive_passed"],comparison["negative_passed"],comparison["complete_native_sessions_verified"],
            comparison["complete_raw_frames_verified"],comparison["components"],comparison["exact_component_words"],
            comparison["metadata_comparisons"])==(640,48,688,33060,14816,14723,30720)
    equal=[]
    for name in ("case-comparisons.json","wire-verification.json","promotion-observations.json"):
        a=helper.read(session/"candidate-comparison-v3"/name)[0];b=helper.read(out/"comparison"/name)[0]
        assert a==b,name
        equal.append(dict(path=name,bytes=len(a),sha256=hashlib.sha256(a).hexdigest()))
    after={path:helper.identity(Path(path)) for path in before};assert before==after
    helper.save(out/"public-inputs-before.json",helper.encode(before))
    helper.save(out/"public-inputs-after.json",helper.encode(after))
    helper.save(out/"historical-results.json",helper.encode(historical))
    report=dict(schema="heptatorch.complex-pair.public-entry.v1",status="PASS_RESTORATION_AND_INDEPENDENT_688_READER",
                elapsed_seconds=time.monotonic()-start,restoration=restoration,reader_terminal=terminal,
                final_comparison=comparison,exact_derived_files=equal,unchanged_public_inputs=len(before),
                all_public_inputs_physically_unchanged=True,old_failed_runs_retained=True,
                fixture_changed=False,numeric_policy_changed=False,native_executed=False,torch_executed=False,
                original_physical_identity_inherited=False,source33_qualified=False,original35_qualified=False,
                strict_pair_qualified=False,default_promoted=False,full_rewrite_complete=False)
    helper.save(out/"report.json",helper.encode(report))
    print(json.dumps(dict(status=report["status"],files=restoration["files"],bytes=restoration["bytes"],
        positive_passed=640,negative_passed=48,complete_sessions=688,complete_frames=33060,
        report=helper.identity(out/"report.json"),native_executed=False,torch_executed=False),sort_keys=True),flush=True)
if __name__=="__main__":main()
