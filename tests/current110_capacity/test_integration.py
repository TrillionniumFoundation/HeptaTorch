#!/usr/bin/env python3
"""Actual pure/FS regressions; no compiler, linker, native image, or systemd launch."""
import argparse
import ast
import base64
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import resource
import shutil
import subprocess
import sys
import tempfile
import time
import types
import unittest
from unittest import mock
import zlib

REPO=None
META=None
D=None
C=None
CHECKS=[]

def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
def record(label,kind="positive"):
    CHECKS.append({"name":label,"kind":kind,"passed":True})
def refuse(test,label,call,text):
    try:call()
    except (ValueError,AssertionError)as e:
        test.assertIn(text,str(e));record(label,"refusal");return
    test.fail("required refusal not raised: "+label)

def fixture():
    raw=(META/"CI4_BASELINE_FIELDS.zlib-base64.json").read_bytes()
    assert pin(raw)=={"bytes":1596343,"sha256":"38d0390fe9215da043d91769f42e55cd208114b3d1efc2b9da15db047b5692e5"}
    e=json.loads(raw);packed=base64.b64decode(e["base64"],validate=True);assert pin(packed)==e["compressed"]
    assert 0<e["decoded"]["bytes"]<8388608
    z=zlib.decompressobj();decoded=z.decompress(packed,e["decoded"]["bytes"]+1)
    assert z.eof and not z.unused_data and not z.unconsumed_tail and pin(decoded)==e["decoded"]
    f=json.loads(decoded);data={}
    for n,r in f["files"].items():
        b=base64.b64decode(r["base64"],validate=True);assert pin(b)=={k:r[k]for k in("bytes","sha256")};data[n]=b
    return f,data

def mapped_read(data,root):
    def read(path,expected=None):
        relative=Path(path).relative_to(root).as_posix();raw=data[relative]
        if expected is not None:D.need((len(raw),hashlib.sha256(raw).hexdigest())==expected,"fixed fixture whole row")
        return raw
    return read

class WholeSources(unittest.TestCase):
    def test_original_ten_stages_and_full_inverses(self):
        relation=json.loads((META/"WHOLE_DRIVER_INVERSE.json").read_bytes())
        before=relation["before"]["whole_utf8"].encode();after=relation["after"]["whole_utf8"].encode()
        self.assertEqual(pin(before),{"bytes":66111,"sha256":"cbfc04d73c0c611b51283d0667b6819f3de5a8813cff4cd00dceed35a727b29f"})
        self.assertEqual(after,(REPO/"tools/current_runtime/current110_capacity_ci.py").read_bytes())
        value=before
        for step in relation["steps"]:
            a=step["before"].encode();b=step["after"].encode();offset=step["offset"]
            self.assertEqual(pin(value),step["input"]);self.assertEqual(value[offset:offset+len(a)],a)
            value=value[:offset]+b+value[offset+len(a):];self.assertEqual(pin(value),step["output"])
        self.assertEqual(value,after)
        for step in reversed(relation["steps"]):
            a=step["before"].encode();b=step["after"].encode();offset=step["offset"]
            self.assertEqual(value[offset:offset+len(b)],b);value=value[:offset]+a+value[offset+len(b):]
        self.assertEqual(value,before)
        old=before.decode();new=after.decode()
        defs={n.name:ast.get_source_segment(new,n)for n in ast.parse(new).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
        olddefs={n.name:ast.get_source_segment(old,n)for n in ast.parse(old).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
        self.assertEqual(len(olddefs),12)
        for name,text in olddefs.items():self.assertEqual(text,defs[name])
        self.assertEqual(new[:old.index('if __name__ == "__main__":')],old[:old.index('if __name__ == "__main__":')])
        self.assertEqual(defs["observe_capacity_limits"].replace("def observe_capacity_limits(","def observe_limits(",1).replace("capacity-semantics|capacity-prepare|capacity-native|capacity-machine|capacity-readback","toolchain|native|source|machine|api112|copy112|fixed208|sgd-lifecycle|original3043-matching|original3043-canonical",1),olddefs["observe_limits"])
        self.assertIn('pids == {os.getpid()} and not child_cgroups',defs["child"])
        record("complete2sourceinverses_and_all12_original_functions_including_ten_stage_main")

    def test_all57_and_exact_commands(self):
        def read(p,expected=None):
            b=p.read_bytes()
            if expected is not None:self.assertEqual((len(b),hashlib.sha256(b).hexdigest()),expected)
            return b
        manifest,contract=D.cap_fixed_assets(REPO,read)
        self.assertEqual(manifest["file_count"],57)
        root=Path("/runner/heptatorch-current110-capacity-123-1")
        for stage in D.CAP_STAGES:
            command,spec=D.cap_command(stage,REPO,root,contract)
            self.assertEqual(command[:4],[sys.executable,"-I","-S","-B"])
            self.assertEqual(command[-2:],["--output",str(root/stage/"result")])
            self.assertEqual(spec["resource_policy"]["memory_max_bytes"],4294967296)
            self.assertEqual(spec["resource_policy"]["timeout_seconds"],600)
        self.assertIn(str(REPO/"runtime/current110"),D.cap_command("capacity-semantics",REPO,root,contract)[0])
        self.assertIn(str(REPO/"runtime/current110"),D.cap_command("capacity-prepare",REPO,root,contract)[0])
        record("all57_whole_assets_and_exact5_argv_original_resources")
        for key,value in [("memory_max_bytes",8589934592),("timeout_seconds",601),("nice",0),("cpu_quota",100)]:
            changed=copy.deepcopy(contract);changed["stages"][0]["resource_policy"][key]=value
            refuse(self,"resource_"+key,lambda:D.cap_command("capacity-semantics",REPO,root,changed),"unchanged capacity stage resources")
        changed=copy.deepcopy(contract);changed["stages"][0]["argv_template"][-1]="${CURRENT110_CI_ROOT}/other/result"
        refuse(self,"cross_stage_output",lambda:D.cap_command("capacity-semantics",REPO,root,changed),"fresh stage-specific result")
        changed=copy.deepcopy(contract);changed["stages"][0]["argv_template"][4]="${UNDECLARED}/script.py"
        refuse(self,"unbound_argv",lambda:D.cap_command("capacity-semantics",REPO,root,changed),"fully bound argv")

    def test_workflow_actual_resources_and_always_custody(self):
        w=json.loads((REPO/".github/workflows/current110-capacity.yml").read_bytes())
        relation=json.loads((META/"WHOLE_WORKFLOW_RELATION.json").read_bytes())
        self.assertEqual(enc(w),relation["independent"]["whole_utf8"].encode())
        self.assertEqual(w["permissions"],{"contents":"read"});job=w["jobs"]["capacity"]
        self.assertEqual(job["permissions"],{"contents":"read"});steps=job["steps"]
        ids=[s.get("id")for s in steps]
        self.assertEqual([i for i in ids if i in("source","toolchain","native","machine",*D.CAP_STAGES)],
                         ["source","toolchain","native","machine",*D.CAP_STAGES])
        for row in relation["baseline_four_exact_run_relations"]:
            actual=next(s["run"]for s in steps if s.get("id")==row["stage"])
            self.assertEqual(actual,row["isolated_run"])
            self.assertEqual(row["isolated_command"],row["original_command"].replace("/current110_ci.py","/current110_capacity_ci.py"))
            self.assertIn(row["isolated_command"],actual)
            self.assertIn('exit "$code"',actual)
        for s in steps:
            if "run"in s:subprocess.run(["/usr/bin/bash","-n"],input=s["run"].encode(),check=True)
            if s.get("id")in D.CAP_STAGES:
                self.assertIn("--property=MemoryMax=4294967296",s["run"])
                self.assertIn("--property=RuntimeMaxSec=600s",s["run"])
                self.assertIn("--property=LimitCPU=infinity",s["run"])
                self.assertIn("--property=KillMode=control-group",s["run"])
                self.assertIn("--property=Nice="+("0"if s["id"]=="capacity-native"else"19"),s["run"])
        collector=next(s for s in steps if s.get("id")=="capacity-collection")
        self.assertEqual(collector["if"],"${{ always() }}")
        self.assertEqual(steps[-1]["if"],"${{ always() }}");self.assertEqual(steps[-1]["with"]["path"],"${{ env.CURRENT110_CI_ROOT }}")
        self.assertIs(steps[-1]["with"]["include-hidden-files"],True)
        record("20step_workflow_all9_exact_services_4same_baseline_and_always_complete_artifact")

    def test_actual_launch_failure_streams_and_exit_propagation(self):
        workflow=json.loads((REPO/".github/workflows/current110-capacity.yml").read_bytes())
        step=next(s for s in workflow["jobs"]["capacity"]["steps"]if s.get("id")=="capacity-native")
        script=step["run"];start=script.index("sudo systemd-run");end=script.index(' > "$record_root/',start)
        replacement="/usr/bin/python3 -I -S -B -c 'import sys;print(\"partial stdout\");print(\"original failure\",file=sys.stderr);sys.exit(7)'"
        local=script[:start]+replacement+script[end:]
        with tempfile.TemporaryDirectory(prefix="capacity-launch-capture-")as td:
            env={"PATH":"/usr/bin:/bin","CURRENT110_CI_ROOT":td,"GITHUB_RUN_ID":"123","GITHUB_RUN_ATTEMPT":"1","GITHUB_WORKSPACE":str(REPO),"GITHUB_SHA":"a"*40,"GITHUB_JOB":"capacity"}
            result=subprocess.run(["/usr/bin/bash"],input=local.encode(),env=env,capture_output=True)
            self.assertEqual(result.returncode,7);self.assertEqual(result.stdout,b"partial stdout\n");self.assertEqual(result.stderr,b"original failure\n")
            root=Path(td)/"service-launch-records"
            self.assertEqual((root/"capacity-native.exit_code").read_bytes(),b"7\n")
            self.assertEqual((root/"capacity-native.stdout").read_bytes(),result.stdout)
            self.assertEqual((root/"capacity-native.stderr").read_bytes(),result.stderr)
        record("actual_shell_failure_preserves_both_full_streams_and_exit7_no_native_or_systemd")

    def test_complete_four_metadata_edits(self):
        relation=json.loads((META/"WHOLE_BASELINE_PATH_INVERSE.json").read_bytes())
        current=json.loads(relation["before"]["whole_utf8"])
        self.assertEqual(len(relation["steps"]),4)
        for step in relation["steps"]:
            self.assertEqual(pin(enc(current)),step["input"]);parent=current
            for key in step["json_path"][:-1]:parent=parent[key]
            leaf=step["json_path"][-1];self.assertEqual(parent[leaf],step["before"]);parent[leaf]=copy.deepcopy(step["after"])
            self.assertEqual(pin(enc(current)),step["output"])
        self.assertEqual(enc(current),(META/"CI_INTEGRATION_CONTRACT.json").read_bytes())
        for step in reversed(relation["steps"]):
            parent=current
            for key in step["json_path"][:-1]:parent=parent[key]
            leaf=step["json_path"][-1];self.assertEqual(parent[leaf],step["after"]);parent[leaf]=copy.deepcopy(step["before"])
        self.assertEqual(enc(current),relation["before"]["whole_utf8"].encode())
        record("exact4_metadata_forward_reverse_same_run_canonical_package_and_complete_baseline_order")

    def test_closed57_real_tree_refusals(self):
        with tempfile.TemporaryDirectory(prefix="capacity-assets-")as td:
            root=Path(td);assets=root/D.CAP_PREFIX;assets.parent.mkdir(parents=True)
            shutil.copytree(REPO/D.CAP_PREFIX,assets)
            meta=root/D.CAP_META;meta.mkdir(parents=True)
            for name in("ASSETS.json","CI_INTEGRATION_CONTRACT.json"):(meta/name).write_bytes((META/name).read_bytes())
            def read(path,expected=None):
                raw=path.read_bytes()
                D.need(expected is None or(len(raw),hashlib.sha256(raw).hexdigest())==expected,"complete fixed fixture asset bytes")
                return raw
            D.cap_fixed_assets(root,read);record("real_copied57_closed_input_tree")
            (assets/"extra-empty-directory").mkdir()
            refuse(self,"extra_empty_asset_directory",lambda:D.cap_fixed_assets(root,read),"exact complete57 directory membership")
            (assets/"extra-empty-directory").rmdir();(assets/"extra-file").write_bytes(b"")
            refuse(self,"extra_asset_file",lambda:D.cap_fixed_assets(root,read),"closed complete57 asset tree")
            (assets/"extra-file").unlink();(assets/"extra-link").symlink_to(assets/"RUN_SEMANTICS.py")
            refuse(self,"symlink_asset_member",lambda:D.cap_fixed_assets(root,read),"no symlink in frozen candidate assets")
            (assets/"extra-link").unlink();path=assets/"RUN_SEMANTICS.py";path.write_bytes(path.read_bytes()+b"\n")
            refuse(self,"altered_complete_asset",lambda:D.cap_fixed_assets(root,read),"complete fixed fixture asset bytes")

class GenuineBaseline(unittest.TestCase):
    def test_actual_ci4_complete_fields_and_refusals(self):
        f,data=fixture();root=Path(f["original_root"])
        result=D.cap_baseline(root,f["head"],f["run_id"],f["run_attempt"],mapped_read(data,root))
        self.assertEqual(result["proof"]["all_units"],64);self.assertEqual(result["proof"]["all_original_processes"],65)
        self.assertEqual(result["proof"]["all_function_paths"],8371)
        record("genuine_CI4_complete32files_64units_65records_8371paths_fields_replay_no_candidate_qualification")
        mutations=[("head","f"*40,"genuine same-head"),("status","PASS_OTHER","genuine same-head"),
                   ("all_watched_inputs_unchanged",False,"genuine same-head"),("H_original_job_completed",True,"genuine same-head"),
                   ("runtime_qualified",True,"genuine same-head")]
        for key,value,message in mutations:
            altered=dict(data);r=json.loads(data["native/REPORT.json"]);r[key]=value;altered["native/REPORT.json"]=enc(r)
            refuse(self,"prior_"+key,lambda:D.cap_previous(root,"native",f["head"],f["run_id"],f["run_attempt"],mapped_read(altered,root)),message)
        for key,value in [("exit_code",1),("stdout_EOF",False),("stderr_EOF",False),("child_reaped",False),("all_child_processes_terminated",False),("child_cgroups",["remaining"])]:
            altered=dict(data);r=json.loads(data["native/REPORT.json"]);p=json.loads(data["native/CHILD.json"]);p[key]=value;r["process"]=p
            altered["native/REPORT.json"]=enc(r);altered["native/CHILD.json"]=enc(p)
            refuse(self,"actual_child_"+key,lambda:D.cap_previous(root,"native",f["head"],f["run_id"],f["run_attempt"],mapped_read(altered,root)),"entire prior child exit and EOF")
        for key,value in [("aggregate_memory_max_bytes",8589934592),("runtime_max_seconds",601),("service_CPU_quota",100)]:
            altered=dict(data);r=json.loads(data["native/REPORT.json"]);limits=json.loads(data["native/OBSERVED_LIMITS.json"]);limits[key]=value;r["limits"]=limits
            altered["native/REPORT.json"]=enc(r);altered["native/OBSERVED_LIMITS.json"]=enc(limits)
            refuse(self,"prior_limits_"+key,lambda:D.cap_previous(root,"native",f["head"],f["run_id"],f["run_attempt"],mapped_read(altered,root)),"original aggregate memory/wall/no-quota")
        refuse(self,"cross_run_service",lambda:D.cap_previous(root,"native",f["head"],"52867414312",f["run_attempt"],mapped_read(data,root)),"exact prior same-run service")
        changed=dict(data);r=json.loads(data["machine/result/REPORT.json"]);r["units_decoded"]=63
        refuse(self,"missing_machine_unit",lambda:D.complete_machine_result(r,result["native"],root/"machine",mapped_read(changed,root)),"complete new CI all64")
        changed=dict(data);name="machine/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib";changed[name]=data[name]+b"extra"
        refuse(self,"whole_machine_proof_corruption",lambda:D.complete_machine_result(result["machine"],result["native"],root/"machine",mapped_read(changed,root)),"fixed fixture whole row")

class ResourceBoundary(unittest.TestCase):
    def test_original_observer_real_files_and_exact_negative_variants(self):
        with tempfile.TemporaryDirectory(prefix="capacity-observer-")as td:
            base=Path(td);sysroot=base/"sys/fs/cgroup";unit="heptatorch-current110-capacity-native-123-1"
            group=sysroot/"system.slice"/(unit+".service");group.mkdir(parents=True)
            (base/"proc/self").mkdir(parents=True)
            (base/"proc/self/cgroup").write_text("0::/system.slice/"+unit+".service\n")
            (group/"memory.max").write_text("4294967296\n");(group/"memory.events").write_text("oom 0\noom_kill 0\n")
            for p in(group,group.parent,sysroot):(p/"cpu.max").write_text("max 100000\n")
            props={"MemoryMax":"4294967296","RuntimeMaxUSec":"10min","Nice":"0","KillMode":"control-group",
                   "User":str(os.geteuid()),"ControlGroup":"/system.slice/"+unit+".service",
                   "ExecMainPID":str(os.getpid()),"CPUQuotaPerSecUSec":"infinity"}
            real_path=Path
            def paths(value):
                value=str(value)
                if value.startswith("/sys/")or value.startswith("/proc/"):return base/value.lstrip("/")
                return real_path(value)
            def invoke(values=None,*,nice=0,limit=None,extra=""):
                p=props if values is None else values
                response=types.SimpleNamespace(returncode=0,stdout=("".join(k+"="+v+"\n"for k,v in p.items())+extra).encode(),stderr=b"")
                with mock.patch.object(D,"Path",paths),mock.patch.object(D.os,"getpriority",return_value=nice),\
                     mock.patch.object(D.subprocess,"run",return_value=response),\
                     mock.patch.object(D.resource,"getrlimit",return_value=(resource.RLIM_INFINITY,resource.RLIM_INFINITY)if limit is None else limit):
                    return D.observe_capacity_limits(unit,0)
            r=invoke();self.assertEqual(r["aggregate_memory_max_bytes"],4294967296)
            self.assertEqual(r["runtime_max_seconds"],600);self.assertEqual(len(r["ancestor_CPU_limits"]),3)
            record("original_resource_observer_with_real_private_sysfs_fixture")
            for key,value in [("MemoryMax","8589934592"),("RuntimeMaxUSec","601s"),("Nice","19"),
                              ("KillMode","process"),("User","unrelated"),("ControlGroup","/wrong"),
                              ("ExecMainPID","99999999"),("CPUQuotaPerSecUSec","100000")]:
                p=dict(props);p[key]=value
                refuse(self,"observed_"+key,lambda:invoke(p),"actual service limits, owner, or process identity differ")
            refuse(self,"process_nice",lambda:invoke(nice=19),"observed process nice differs")
            refuse(self,"new_CPU_rlimit",lambda:invoke(limit=(600,600)),"no additional per-process CPU quota")
            refuse(self,"duplicated_service_property",lambda:invoke(extra="Nice=0\n"),"unique requested service properties")
            (group/"memory.max").write_text("max\n")
            refuse(self,"unbounded_actual_memory",invoke,"observed aggregate memory.max")
            (group/"memory.max").write_text("4294967296\n");(group/"cpu.max").write_text("10000 100000\n")
            refuse(self,"actual_stage_CPU_quota",invoke,"stage must not impose a CPU quota")
            (group/"cpu.max").write_text("max 100000\n");(group.parent/"cpu.max").write_text("bad\n")
            try:invoke()
            except ValueError:record("malformed_ancestor_CPU_controller","refusal")
            else:self.fail("malformed ancestor record accepted")

    def test_original_exit0_child_still_rejects_remaining_cgroup(self):
        with tempfile.TemporaryDirectory(prefix="capacity-child-")as td:
            root=Path(td);sysroot=root/"cgroup";group=sysroot/"test";group.mkdir(parents=True)
            (group/"cgroup.procs").write_text(str(os.getpid())+"\n")
            real_path=Path
            def paths(value):return sysroot if str(value)=="/sys/fs/cgroup"else real_path(value)
            first=root/"success";first.mkdir()
            with mock.patch.object(D,"Path",paths):
                code,out,err,recorded=D.child([sys.executable,"-I","-S","-B","-c","print('complete')"],root,first,"/test")
            self.assertEqual((code,out,err),(0,b"complete\n",b""));self.assertTrue(recorded["all_child_processes_terminated"])
            record("actual_Python_child_exit0_original_EOF_gate_with_explicit_cgroup_fixture")
            (group/"cgroup.procs").write_text(str(os.getpid())+"\n99999999\n")
            second=root/"refused";second.mkdir()
            def call():
                with mock.patch.object(D,"Path",paths):D.child([sys.executable,"-I","-S","-B","-c","pass"],root,second,"/test")
            refuse(self,"exit0_with_remaining_cgroup_member",call,"cgroup descendants remain")
            observed=json.loads((second/"CHILD.json").read_bytes());self.assertEqual(observed["exit_code"],0)
            self.assertFalse(observed["stdout_EOF"]);self.assertFalse(observed["stderr_EOF"])

    def test_new_context_refuses_before_any_output(self):
        with tempfile.TemporaryDirectory(prefix="capacity-context-")as td:
            output=Path(td)/"heptatorch-current110-capacity-123-1/capacity-semantics"
            args=["capacity-semantics","--unit","heptatorch-current110-capacity-semantics-123-1","--repo",str(REPO),
                  "--head","a"*40,"--run-id","123","--run-attempt","1","--job","capacity","--output",str(output)]
            for option,value,text in[("--head","not-a-hash","complete actual workflow context"),("--run-id","0","complete actual workflow context"),
                ("--run-attempt","01","complete actual workflow context"),("--job","cold-build","complete actual workflow context"),
                ("--unit","heptatorch-current110-capacity-native-123-1","one exact fresh capacity run namespace"),
                ("--output",str(output.parent/"other"),"one exact fresh capacity run namespace")]:
                bad=args[:];bad[bad.index(option)+1]=value
                refuse(self,"new_context_"+option,lambda:D.capacity_main(bad),text)
                self.assertFalse(output.exists())

class CollectionBoundary(unittest.TestCase):
    def test_complete_tree_versions_EOF_and_failure_bytes(self):
        with tempfile.TemporaryDirectory(prefix="capacity-collect-")as td:
            root=Path(td);(root/C.AUDIT).mkdir();(root/"native").mkdir()
            raw=b'{"status":"FAIL","n":18446744073709551615}\n'
            (root/"native/REPORT.json").write_bytes(raw);(root/"native/child.stderr").write_bytes(b"original failure\x00\xff\n")
            (root/".hidden-original").write_bytes(b"all hidden original bytes\n")
            data=C.inventory(root);self.assertEqual(data["file_count"],3)
            self.assertEqual(data["files"]["native/REPORT.json"]["sha256"],hashlib.sha256(raw).hexdigest())
            self.assertEqual(C.stage_records(root,data)[2]["recorded_status"],"FAIL")
            record("complete_real_tree_preserves_failed_report_unsafe_integer_raw_hidden_and_binary_stderr")
            (root/"link").symlink_to(root/"native/REPORT.json")
            refuse(self,"symlink_artifact",lambda:C.inventory(root),"symlink is not a complete artifact member")
            (root/"link").unlink();os.mkfifo(root/"fifo")
            refuse(self,"nonregular_artifact",lambda:C.inventory(root),"only complete ordinary artifact files")
            (root/"fifo").unlink();original=C.stream_file;created=False
            def mutating(path,expected):
                nonlocal created
                result=original(path,expected)
                if not created:(root/"late-member").write_bytes(b"new");created=True
                return result
            with mock.patch.object(C,"stream_file",mutating):
                refuse(self,"new_member_during_archive",lambda:C.inventory(root),"entire artifact membership and every version")
            (root/"late-member").unlink();expected=C.version((root/"native/REPORT.json").stat())
            (root/"native/REPORT.json").write_bytes(raw+b" ")
            refuse(self,"changed_descriptor_version",lambda:C.stream_file(root/"native/REPORT.json",expected),"artifact descriptor initial version")

    def test_service_quiescence_not_confused_with_success(self):
        unit="heptatorch-current110-capacity-native-123-1"
        properties={"LoadState":"not-found","ActiveState":"inactive","SubState":"dead","MainPID":"0","ControlGroup":"", "Result":"success","ExecMainCode":"0","ExecMainStatus":"0"}
        def value(p,code=0):return types.SimpleNamespace(returncode=code,stdout="".join(k+"="+v+"\n"for k,v in p.items()).encode(),stderr=b"")
        with mock.patch.object(C,"group_empty",side_effect=lambda p:{"path":str(p),"exists":False,"quiescent":True}):
            self.assertTrue(C.service_state(unit,value(properties,4))["quiescent"])
            failed=dict(properties,LoadState="loaded",ActiveState="failed",SubState="failed",Result="timeout",ExecMainStatus="15")
            self.assertTrue(C.service_state(unit,value(failed))["quiescent"])
            record("service_timeout_and_unloaded_unit_are_archived_without_success_promotion")
            for key,val in[("MainPID","999"),("ActiveState","active"),("SubState","running"),("LoadState","error")]:
                bad=dict(properties);bad[key]=val
                refuse(self,"collector_"+key,lambda:C.service_state(unit,value(bad)),"service still active or unknown")
            refuse(self,"unavailable_systemctl",lambda:C.service_state(unit,value(properties,255)),"systemctl observation failed")
            bad=dict(properties,LoadState="loaded",ControlGroup="/system.slice/other.service")
            refuse(self,"other_service_cgroup",lambda:C.service_state(unit,value(bad)),"observed cgroup belongs to this exact run")
        with tempfile.TemporaryDirectory(prefix="capacity-cgroup-")as td:
            p=Path(td);(p/"cgroup.procs").write_text("")
            self.assertTrue(C.group_empty(p)["quiescent"])
            (p/"cgroup.procs").write_text("123\n")
            refuse(self,"actual_group_file_live_member",lambda:C.group_empty(p),"live or nested service cgroup")
            (p/"cgroup.procs").write_text("");(p/"nested").mkdir()
            refuse(self,"actual_group_file_nested_group",lambda:C.group_empty(p),"live or nested service cgroup")

    def test_collector_real_create_only_main_and_all_failure_artifacts(self):
        with tempfile.TemporaryDirectory(prefix="capacity-collector-main-")as td:
            base=Path(td);repo=base/"repo";repo.mkdir();controller=repo/"current110_capacity_collect.py"
            controller.write_bytes((REPO/"tools/current_runtime/current110_capacity_collect.py").read_bytes())
            env={"PATH":"/usr/bin:/bin","LC_ALL":"C"}
            subprocess.run(["/usr/bin/git","init","-q",str(repo)],check=True,env=env)
            subprocess.run(["/usr/bin/git","-C",str(repo),"add","current110_capacity_collect.py"],check=True,env=env)
            subprocess.run(["/usr/bin/git","-C",str(repo),"-c","user.name=Capacity Local Fixture","-c","user.email=capacity-fixture@example.invalid","commit","-qm","exact collector fixture"],check=True,env=env)
            head=subprocess.check_output(["/usr/bin/git","-C",str(repo),"rev-parse","HEAD"],env=env).decode().strip()
            root=base/"heptatorch-current110-capacity-987654321-1";(root/"native").mkdir(parents=True)
            failure=b'{"status":"FAIL","error":"preserved original link failure"}\n'
            (root/"native/REPORT.json").write_bytes(failure);(root/"native/child.stderr").write_bytes(b"native tool refused: link\n")
            def systemctl(argv,**kwargs):
                self.assertEqual(argv[:2],["/usr/bin/systemctl","show"])
                return types.SimpleNamespace(returncode=4,stdout=b"LoadState=not-found\nActiveState=inactive\nSubState=dead\nMainPID=0\nControlGroup=\nResult=success\nExecMainCode=0\nExecMainStatus=0\n",stderr=b"")
            api=types.SimpleNamespace(run=systemctl,check_output=subprocess.check_output)
            args=["--root",str(root),"--repo",str(repo),"--head",head,"--run-id","987654321","--run-attempt","1","--job","capacity"]
            with mock.patch.object(C,"__file__",str(controller)),mock.patch.object(C,"subprocess",api):
                self.assertEqual(C.main(args),0)
            report=json.loads((root/C.AUDIT/"REPORT.json").read_bytes())
            self.assertEqual(report["status"],"PASS_COMPLETE_QUIESCENT_ARTIFACT_CUSTODY_ONLY")
            self.assertEqual(report["stages"][2]["recorded_status"],"FAIL");self.assertFalse(report["runtime_qualified"])
            self.assertEqual(report["file_count"],2);self.assertEqual((root/"native/REPORT.json").read_bytes(),failure)
            self.assertEqual(len(list((root/C.AUDIT).glob('*.systemctl.stdout'))),18)
            refuse(self,"collector_existing_audit_root",lambda:C.main(args),"create-only collector audit directory")
            record("actual_local_collector_main_two_full_observations_complete_failed_tree_and_create_only")

def main():
    global REPO,META,D,C
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--repo",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();REPO=a.repo.absolute();META=REPO/"tests/current110_capacity"
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
    D=load("_capacity_driver_actual_test",REPO/"tools/current_runtime/current110_capacity_ci.py")
    C=load("_capacity_collector_actual_test",REPO/"tools/current_runtime/current110_capacity_collect.py")
    inputs={}
    paths=[p for p in META.rglob("*")if p.is_file()]
    paths += [p for p in(REPO/D.CAP_PREFIX).rglob("*")if p.is_file()]
    paths += [REPO/"tools/current_runtime/current110_capacity_ci.py",REPO/"tools/current_runtime/current110_capacity_collect.py",
              REPO/".github/workflows/current110-capacity.yml"]
    for path in paths:
        raw=path.read_bytes();inputs[path.relative_to(REPO).as_posix()]={**pin(raw),"version":C.version(path.stat())}
    started=time.monotonic();cpu=time.process_time()
    suite=unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    result=unittest.TextTestRunner(stream=sys.stdout,verbosity=2).run(suite)
    unchanged=all(pin((REPO/name).read_bytes())=={k:row[k]for k in("bytes","sha256")}
                  and C.version((REPO/name).stat())==row["version"]for name,row in inputs.items())
    if not unchanged:raise AssertionError("complete test input byte identities or versions changed")
    report={"schema":"heptatorch.capacity-ci.actual-boundary-regressions.v2",
            "status":"PASS_COMPLETE_CAPACITY_INTEGRATION_BOUNDARIES"if result.wasSuccessful()else"FAIL_CAPACITY_INTEGRATION_BOUNDARIES",
            "test_groups":result.testsRun,"errors":[[str(t),v]for t,v in result.errors],"failures":[[str(t),v]for t,v in result.failures],
            "checks":CHECKS,"positive_checks":sum(r["kind"]=="positive"for r in CHECKS),"refusal_checks":sum(r["kind"]=="refusal"for r in CHECKS),
            "elapsed_seconds":time.monotonic()-started,"cpu_seconds":time.process_time()-cpu,
            "maxrss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "complete_input_rows":inputs,"all_input_bytes_and_versions_unchanged":unchanged,
            "genuine_CI4_field_replay_is_not_candidate_native_qualification":True,
            "systemd_and_cgroup_inputs_in_tests":"explicit private fixtures; no systemd invocation or CI resource claim",
            "actual_local_processes":"Python EOF fixture and isolated local Git fixture only",
            "compiler_executed":False,"linker_executed":False,"native_executed":False,"candidate_machine_executed":False,
            "runtime_qualified":False,"qualification":None}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open("xb")as f:f.write(enc(report));f.flush();os.fsync(f.fileno())
    print(json.dumps({"status":report["status"],"report":{"path":str(a.output),**pin(a.output.read_bytes())},"groups":result.testsRun,"positive":report["positive_checks"],"refusals":report["refusal_checks"]},sort_keys=True))
    return 0 if result.wasSuccessful()else 1

if __name__=="__main__":raise SystemExit(main())
