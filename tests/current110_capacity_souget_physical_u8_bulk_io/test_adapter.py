"""Bounded local checks of the original3043 bridge; no native or Torch execution."""
import ast,base64,copy,hashlib,json,lzma,os,stat,sys,tempfile,time,types,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ENTRY=ROOT/'tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io_original3043.py'
M=types.ModuleType("current110_original3043_under_test");M.__file__=str(ENTRY)
exec(compile(ENTRY.read_bytes(),str(ENTRY),"exec"),M.__dict__)
CHECKS=[]
PROCESS_RESULTS=[]
def note(name):CHECKS.append(name)
def rejected(call,name):
    try:call()
    except (AssertionError,ValueError,KeyError,TypeError,lzma.LZMAError):note(name);return
    raise AssertionError("accepted forbidden case: "+name)
def mutable(raw):return M.parse(raw)
class Original3043(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.F,cls.manifest=M.load_frozen(ROOT,M.read)
        cls.rows,cls.raw=M.fixed_files(ROOT,cls.F,M.read)
        cls.plan_raw,cls.expected_raw=M.decoded_reference(cls.F,cls.raw)
        cls.plan=M.parse(cls.plan_raw);cls.expected=M.parse(cls.expected_raw)
        cls.diff=staticmethod(M.strict_diff(cls.raw["comparer"]))
        cls.worker,cls.relation=M.make_worker(cls.raw["worker"],cls.raw["published_worker"],cls.raw["original_rankn_worker"])
        cls.authority=staticmethod(M.original_authority(cls.raw["worker"],M.read))
    def test_full_original_source(self):
        self.assertEqual(len(M.definitions(self.worker)),13)
        self.assertEqual(M.definitions(self.worker),M.definitions(self.raw["worker"]))
        e=self.relation["edits"][0];at=e["offset"]
        self.assertEqual(self.worker[:at]+e["before_utf8"].encode()+self.worker[at+len(e["after_utf8"].encode()):],self.raw["worker"])
        self.assertEqual(M.pin(self.worker[self.worker.index(M.TAIL_ANCHOR)+1:]),M.TAIL_PIN)
        compile(self.worker,"<derived original3043>","exec")
        note("whole29175 controller reverse/all13 definitions/whole9567 numerical Owner tail")
        for old,new,label in [
            (b"batch_size=128",b"batch_size=64","batch size shrink"),
            (b'len(children)<2*expected_native_sessions',b'len(children)<3*expected_native_sessions',"child bound expansion"),
            (b'assert r["status"]=="PASS"',b'assert True',"Owner replay bypass"),
            (b'counts["cases"]==3043',b'counts["cases"]==3042',"case population shrink"),
            (b'if ds:differences.append',b'if False:differences.append',"comparison suppression"),
            (b'and t["clean_eof"]',b'and True ',"EOF suppression")]:
            source=self.raw["worker"];self.assertEqual(source.count(old),1)
            rejected(lambda s=source.replace(old,new,1):M.make_worker(s,self.raw["published_worker"],self.raw["original_rankn_worker"]),label)
    def test_all_original_reference_records(self):
        ref,authority,relation=M.historical_reference(self.F,self.rows,self.raw,M.read,self.authority)
        self.assertEqual(ref["calls"],3043)
        self.assertEqual(len(authority["six"]),6)
        self.assertFalse(relation["reference_rerun"])
        self.assertEqual(relation["historical_reference_job"],"1a2b4b1d27c-d253-3622a")
        self.assertEqual(self.plan["counts"]["cases"],len(self.expected))
        self.assertEqual(self.plan["counts"]["groups"],self.F["counts"]["groups"])
        self.assertTrue(all(self.diff(v,v)==[]for v in self.expected))
        note("all3043 original reference records, all11 provenance checks, all6 real process records")
        for field,value,label in [
            ("calls",3042,"reference reduced count"),
            ("native_executed",True,"reference native qualification transfer"),
            ("torch",{"version":"2.15.1","git":"wrong"},"reference build changed"),
            ("cpu",{"capability":"AVX512","num_threads":1,"interop_threads":1},"reference CPU changed"),
            ("upstream_original_pass_count",3043,"reference upstream result invented")]:
            r=mutable(self.raw["reference_report"]);r[field]=value
            bad=dict(self.raw,reference_report=M.enc(r))
            rejected(lambda v=bad:M.historical_reference(self.F,self.rows,v,M.read,self.authority),label)
        r=mutable(self.raw["reference_report"]);r["eleven_checks"][next(iter(r["eleven_checks"]))]=False
        rejected(lambda:M.historical_reference(self.F,self.rows,dict(self.raw,reference_report=M.enc(r)),M.read,self.authority),"one original provenance predicate false")
        for name,row in authority["six"].items():
            def changed(r,row=row):
                return M.read(r)+b"x"if r==row else M.read(r)
            rejected(lambda take=changed:M.historical_reference(self.F,self.rows,self.raw,take,M.original_authority(self.raw["worker"],take)),"changed original process "+name)
    def test_single_stream_decode(self):
        payload=b'{"whole_original":123456789012345678901234567890}\n'
        packed=lzma.compress(payload,format=lzma.FORMAT_XZ)
        self.assertEqual(M.decode_xz(packed,M.pin(packed),M.pin(payload)),payload)
        note("strict single XZ stream")
        for packed_bad,pin_bad,decoded_bad,label in [
            (packed+b"x",M.pin(packed+b"x"),M.pin(payload),"trailing byte"),
            (packed+packed,M.pin(packed+packed),M.pin(payload),"concatenated XZ"),
            (packed[:-1],M.pin(packed[:-1]),M.pin(payload),"truncated XZ"),
            (packed,M.pin(packed),dict(M.pin(payload),bytes=len(payload)-1),"decoded upper bound"),
            (packed,M.pin(packed),dict(M.pin(payload),sha256="0"*64),"decoded SHA mismatch"),
            (packed,dict(M.pin(packed),sha256="0"*64),M.pin(payload),"compressed SHA mismatch")]:
            rejected(lambda a=packed_bad,b=pin_bad,c=decoded_bad:M.decode_xz(a,b,c),label)
        self.assertEqual(M.parse(payload)["whole_original"],123456789012345678901234567890)
        for raw,label in[(b'{"x":1,"x":2}',"duplicate JSON key"),(b'{"x":NaN}',"nonfinite JSON"),(b'{"x":Infinity}',"infinite JSON")]:
            rejected(lambda b=raw:M.parse(b),label)
    def test_population_and_comparator(self):
        for mode in("drop","reorder","duplicate","scope","group"):
            p=copy.deepcopy(self.plan);e=self.expected
            if mode=="drop":p["cases"].pop()
            elif mode=="reorder":p["cases"][0],p["cases"][1]=p["cases"][1],p["cases"][0]
            elif mode=="duplicate":p["cases"][-1]["id"]=0
            elif mode=="scope":p["scope"]["higher_order"]=True
            elif mode=="group":p["cases"][0]["group"]="not-original"
            rejected(lambda p=p:M.validate_population(p,e,self.F),"population "+mode)
        original=self.expected[0]
        bad=copy.deepcopy(original);bad["after"]["root_grad"]["value"]["raw_hex"]="00"
        self.assertTrue(self.diff(original,bad));note("raw gradient mismatch detected by original comparer")
        error=next(x for x in self.expected if x["kind"]=="error")
        bad=copy.deepcopy(error);bad["error"]["message"]+=" changed"
        self.assertTrue(self.diff(error,bad));note("original error type/message preserved")
        for want,got,label in [
            ({"value":True},{"value":1},"bool versus integer"),
            ({"value":0},{"value":0.0},"integer versus float"),
            ({"raw_hex":"00000000"},{"raw_hex":"00000080"},"signed-zero raw bits"),
            ({"raw_hex":"0100c07f"},{"raw_hex":"0200c07f"},"NaN payload bits"),
            ({"warnings":[{"message":"a"},{"message":"b"}]},{"warnings":[{"message":"b"},{"message":"a"}]},"warning order"),
            ({"before":{"version":1}},{"before":{"version":2}},"version before backward"),
            ({"graph":{"saved":[1]}},{"graph":{"saved":[]}},"saved tensor graph"),
            ({"value":[1,2]},{"value":[1]},"shape/length")]:
            self.assertTrue(self.diff(want,got),label);note("strict original diff: "+label)
    def test_exact_client_role(self):
        with tempfile.TemporaryDirectory()as tmp:
            base=Path(tmp);index={}
            for group,prefix in(("client14","client14"),("canonical_client14","canonical-client14")):
                index[group]={}
                for i in range(14):
                    name="heptatorch/f%02d.py"%i;data=(prefix+"-"+str(i)).encode()
                    p=base/prefix/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
                    index[group][name]={"path":str(p),**M.pin(data)}
            for kind,prefix in(("matching","client14"),("canonical","canonical-client14")):
                selected,rows=M.selected_client(kind,base,index,M.read)
                self.assertEqual(selected,base/prefix);self.assertEqual(len(rows),14)
                note("all14 exact "+kind+" files selected")
            rejected(lambda:M.selected_client("legacy",base,index,M.read),"implicit client role")
            bad=copy.deepcopy(index);bad["canonical_client14"].pop(next(iter(bad["canonical_client14"])))
            rejected(lambda:M.selected_client("canonical",base,bad,M.read),"incomplete canonical14")
            bad=copy.deepcopy(index);name=next(iter(bad["canonical_client14"]))
            bad["canonical_client14"][name]=bad["client14"][name]
            rejected(lambda:M.selected_client("canonical",base,bad,M.read),"canonical redirected to matching")
            bad=copy.deepcopy(index);bad["client14"]["../escape"]=bad["client14"].pop(next(iter(bad["client14"])))
            rejected(lambda:M.selected_client("matching",base,bad,M.read),"noncanonical relative client path")
    def test_original_process_audit(self):
        raw=M.definitions(self.raw["worker"])["audit"]
        children=[];q={"native":{"path":"/finite-fixture/native"}}
        ns={"children":children,"q":q,"expected_native_sessions":24}
        exec(compile(raw,"<original audit>","exec"),ns)
        audit=ns["audit"]
        for i in range(48):audit("subprocess.Popen",(q["native"]["path"],[q["native"]["path"]],None,{"PATH":""}))
        self.assertEqual(len(children),48);note("exact48 original native/replay launch records")
        rejected(lambda:audit("subprocess.Popen",(q["native"]["path"],[q["native"]["path"]],None,{"PATH":""})),"49th child")
        for args,label in [
            (("/other",["/other"],None,{"PATH":""}),"other executable"),
            ((q["native"]["path"],[q["native"]["path"],"arg"],None,{"PATH":""}),"extra native arg"),
            ((q["native"]["path"],[q["native"]["path"]],"/tmp",{"PATH":""}),"native cwd changed"),
            ((q["native"]["path"],[q["native"]["path"]],None,{"PATH":"/usr/bin"}),"native env changed")]:
            children.clear();rejected(lambda a=args:audit("subprocess.Popen",a),label)
        for event,args in[("import",("torch",)),("import",("torch.nn",)),("import",("numpy",)),("os.fork",()),("os.system",()),("socket.connect",()),("os.exec",())]:
            try:audit(event,args)
            except RuntimeError:note("original audit refused "+event+" "+str(args));continue
            self.fail(event)
    def partial_fixture(self):
        take_data={}
        def add(name,raw):
            row={"path":"/finite-output/"+name,**M.pin(raw)};take_data[row["path"]]=raw;return row
        ix={"client14":{"heptatorch/%d.py"%i:{"path":"/finite-client/%d.py"%i,"bytes":0,"sha256":"0"*64}for i in range(14)}}
        q={"client_kind":"matching","source_index":add("INDEX.json",M.enc(ix)),
           "cold_report":{"path":"/finite/cold","bytes":1,"sha256":"0"*64},
           "native":{"path":"/finite/native","bytes":1,"sha256":"0"*64},
           "plan":{"path":"/finite/plan",**self.F["plan_decoded"]},
           "common":self.rows["common"],"strict_comparer":self.rows["comparer"],
           "reference":self.rows["reference_report"],"reference_authority":{"fixture":"only"}}
        terminal={"exit_code":0,"clean_eof":True,"process_stopped":True,"error":None,
                  "cleanup_errors":[],"stderr":{"bytes":0},"stdout_after_responses":{"bytes":0}}
        value=self.expected[0]
        report={"schema":"heptatorch.cast-autograd-native.r46.v1","status":"FAIL_NATIVE_CAST_AUTOGRAD_EXECUTION",
            "client_kind":"matching","client14":ix["client14"],"scope":self.plan["scope"],
            "Python_numerical_fallback":False,"Torch_executed":False,"SOURCE_admission":False,
            "full_PyTorch_qualification":False,"upstream_original_pass_count":None,
            "counts":{"cases":3043,"observed":1,"matched":1,"mismatched":0,"fields":0,
                      "values":int(value["kind"]=="value"),"errors":int(value["kind"]!="value")},
            "batch_size":128,"expected_native_sessions":24,
            "observations":add("OBSERVATIONS.json",M.enc([value])),
            "differences":add("DIFFERENCES.json",M.enc([])),
            "evidence":add("EVIDENCE.json",M.enc([{"case_id":0,"matched":True}])),
            "autograd_owner_checkpoints":add("CHECKPOINTS.json",M.enc([])),
            "actual_children":[],"batches":[],"watched_inputs":{}}
        for name in("source_index","cold_report","native","plan","common","strict_comparer","reference","reference_authority"):report[name]=q[name]
        def take(row):
            raw=take_data[row["path"]];self.assertEqual(M.pin(raw),M.ident(row));return raw
        return report,q,take,add,terminal
    def test_partial_failure_is_not_complete_pass(self):
        report,q,take,add,terminal=self.partial_fixture()
        got=M.validate_actual(report,self.plan,self.expected,self.diff,q,take)
        self.assertFalse(got["pass"]);self.assertEqual(got["observed"],1)
        note("complete partial failure is preserved without PASS conversion")
        for key,value,label in [
            ("status","PASS_NATIVE_CAST_AUTOGRAD_3043","one observation claimed3043PASS"),
            ("status","PASS_OBSERVATION","observation status used as complete pass"),
            ("client_kind","canonical","wrong real role"),
            ("Torch_executed",True,"oracle fallback"),
            ("SOURCE_admission",True,"invented fullSOURCE"),
            ("batch_size",64,"altered batch bound"),
            ("expected_native_sessions",3,"old384 partial population"),
            ("upstream_original_pass_count",3043,"invented upstream total")]:
            bad=copy.deepcopy(report);bad[key]=value
            rejected(lambda v=bad:M.validate_actual(v,self.plan,self.expected,self.diff,q,take),label)
        bad=copy.deepcopy(report);bad["counts"]["matched"]=0
        rejected(lambda:M.validate_actual(bad,self.plan,self.expected,self.diff,q,take),"forged matched count")
        for key,value in[("clean_eof",False),("exit_code",1),("cleanup_errors",["leak"]),("process_stopped",False)]:
            bad=dict(terminal);bad[key]=value
            rejected(lambda v=bad:M.check_terminal(v),"terminal "+key)
    def test_full_population_readback_fixture(self):
        report,q,take,add,terminal=self.partial_fixture()
        report["status"]="PASS_NATIVE_CAST_AUTOGRAD_3043"
        report["observations"]=add("FULL_OBSERVATIONS.json",self.expected_raw)
        report["evidence"]=add("FULL_EVIDENCE.json",M.enc([{"case_id":i,"matched":True}for i in range(3043)]))
        values=sum(v["kind"]=="value"for v in self.expected)
        report["counts"]={"cases":3043,"observed":3043,"matched":3043,"mismatched":0,"fields":0,"values":values,"errors":3043-values}
        report["actual_children"]=[{"executable":q["native"]["path"],"argv":[q["native"]["path"]],"cwd":None,"env":{"PATH":""}}for _ in range(48)]
        report["batches"]=[{"index":i,"label":"case-"+str(i*128),"first_child":i*2,
            "status":"PASS_NATIVE_OWNER_AND_WHOLE_REPLAY","audit_after_release":True,
            "native_terminal":terminal,"replay":{"terminal":terminal,"all_wire_bytes_equal":True,"owner":{"status":"PASS"}}}for i in range(24)]
        result=M.validate_actual(report,self.plan,self.expected,self.diff,q,take)
        self.assertTrue(result["pass"]);self.assertEqual(result["matched"],3043)
        note("all3043 original comparator fixture/all24 complete batch/all48 child conditions")
    def test_exact_files_and_real_process_cleanup(self):
        with tempfile.TemporaryDirectory()as tmp:
            root=Path(tmp);p=root/"fixed";p.write_bytes(b"fixed")
            row={"path":str(p),**M.pin(b"fixed")}
            self.assertEqual(M.read(row),b"fixed")
            p.write_bytes(b"wrong")
            rejected(lambda:M.read(row),"mutated pinned input")
            p=root/"hard";p.write_bytes(b"hard");os.link(p,root/"hard2")
            rejected(lambda:M.read({"path":str(p),**M.pin(b"hard")}),"hard-linked input")
            s=root/"symbol";s.symlink_to(p)
            rejected(lambda:M.read({"path":str(s),**M.pin(b"hard")}),"symlinked input")
            for name,body,timeout in [("ok","print('full EOF')",5),("timeout","import time; time.sleep(5)",0.05)]:
                out=root/name;out.mkdir()
                result,rr=M.run_child([sys.executable,"-I","-S","-B","-c",body],{"PYTHONHASHSEED":"0"},b"",timeout,out,root)
                self.assertTrue(result["child_reaped"]and result["stdout_EOF"]and result["stderr_EOF"])
                self.assertEqual(result["timed_out"],name=="timeout")
                if name=="ok":self.assertEqual(result["exit_code"],0)
                else:self.assertLess(result["exit_code"],0)
                PROCESS_RESULTS.append({"kind":name,"process":result,"custody":M.parse(M.read(result["descendant_custody"]))})
                note("real bounded Python process "+name+" cleanup (not native)")
    def test_separate_session_descendants_are_reaped(self):
        with tempfile.TemporaryDirectory()as tmp:
            root=Path(tmp);marker=root/"descendant-pids.json"
            grandchild="import time;time.sleep(30)"
            child=("import os,sys,subprocess,time,json;from pathlib import Path;"
                "p=subprocess.Popen([sys.executable,'-I','-S','-B','-c',"+repr(grandchild)+"],start_new_session=True);"
                "Path(sys.argv[1]).write_text(json.dumps({'child':os.getpid(),'grandchild':p.pid}));time.sleep(30)")
            worker=("import subprocess,sys,time;subprocess.Popen([sys.executable,'-I','-S','-B','-c',"
                +repr(child)+","+repr(str(marker))+"],start_new_session=True);time.sleep(30)")
            out=root/"separate-timeout";out.mkdir();previous=M.child_subreaper()
            result,_=M.run_child([sys.executable,"-I","-S","-B","-c",worker],
                {"PYTHONHASHSEED":"0"},b"",1.0,out,root)
            self.assertTrue(result["timed_out"]and result["all_descendants_reaped"])
            pids=M.parse(marker.read_bytes());self.assertEqual(set(pids),{"child","grandchild"})
            custody=M.parse(M.read(result["descendant_custody"]))
            self.assertEqual({r["pid"]for r in custody["adopted_children"]},set(pids.values()))
            self.assertTrue(all(r["reaped"]and r["exit_code"]==-9 for r in custody["adopted_children"]))
            self.assertEqual(custody["remaining_children"],[])
            PROCESS_RESULTS.append({"kind":"two_separate_session_timeout","process":result,"custody":custody})
            for pid in [result["pid"],*pids.values()]:self.assertFalse(Path('/proc',str(pid)).exists())
            self.assertEqual(M.child_subreaper(),previous)
            note("actual timeout reaps worker plus two independent-session descendant levels")
            worker=("import subprocess,sys; p=subprocess.Popen([sys.executable,'-I','-S','-B','-c',"
                +repr(grandchild)+"],start_new_session=True);print(p.pid,flush=True)")
            out=root/"unexpected-orphan";out.mkdir()
            result,_=M.run_child([sys.executable,"-I","-S","-B","-c",worker],
                {"PYTHONHASHSEED":"0"},b"",5,out,root)
            pid=int((out/"worker.stdout").read_text())
            self.assertEqual(result["exit_code"],0)
            self.assertTrue(result["unexpected_descendants"]and result["all_descendants_reaped"])
            self.assertFalse(result["timed_out"]or Path('/proc',str(pid)).exists())
            self.assertEqual(M.child_subreaper(),previous)
            PROCESS_RESULTS.append({"kind":"exit0_with_orphan","process":result,"custody":M.parse(M.read(result["descendant_custody"]))})
            note("nominal exit0 with live isolated descendant is cleaned and explicitly not eligible for PASS")
            rejected(lambda:M.kill_exact_child(os.getpid()),"supervisor PID cannot be treated as its child")

    def test_real_worker_prefix_interfaces_with_explicit_gate_fixture(self):
        # Only the already separately tested machine gate is stubbed; all original
        # source/reference bytes and both fourteen-file mappings are read normally.
        with tempfile.TemporaryDirectory()as tmp:
            base=Path(tmp);index={};expected_fact={"fixture_only":True,"qualification":None}
            for group,prefix in(("client14","client14"),("canonical_client14","canonical-client14")):
                index[group]={}
                for i in range(14):
                    name="heptatorch/f%02d.py"%i;path=base/prefix/name
                    path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes((prefix+str(i)).encode())
                    index[group][name]={"path":str(path),**M.pin(path.read_bytes())}
            def write(name,raw):
                path=base/name;path.write_bytes(raw);return {"path":str(path),**M.pin(raw)}
            source=write("INDEX.json",M.enc(index));cold=write("COLD.json",b'{"fixture_only":true}\n')
            plan=write("PLAN.json",self.plan_raw);observations=write("OBSERVATIONS.json",self.expected_raw)
            relation=write("RELATION.json",M.enc(self.relation));admission=write("ADMISSION.json",M.enc(expected_fact))
            bridge={"path":str(ENTRY),**M.pin(ENTRY.read_bytes())}
            _,mapped,_=M.historical_reference(self.F,self.rows,self.raw,M.read,self.authority)
            source_lock={"package":str(base),"source_index":source}
            actual_lock={"source_index":source,"cold_report":cold,"native":{"path":str(base/"unused-native"),"bytes":0,"sha256":hashlib.sha256(b"").hexdigest()}}
            gate_row=M.repo_row(ROOT,self.F["shared_ci_admission"])
            def load(row,take):
                self.assertEqual(row,gate_row);self.assertEqual(M.pin(take(row)),M.ident(gate_row))
                def verify(take,lock,actual):
                    self.assertEqual(lock,source_lock);self.assertEqual(actual,actual_lock)
                    return expected_fact
                return types.SimpleNamespace(api_verify_ci_endpoint=verify)
            original_loader=M.load_admission;M.load_admission=load
            try:
                for kind,prefix in(("matching","client14"),("canonical","canonical-client14")):
                    q={"schema":"heptatorch.current110.original3043.worker-request.v1","execution_origin":M.ORIGIN,
                       "repo":str(ROOT),"bridge":bridge,"worker_relation":relation,"frozen_inputs":self.manifest,
                       "resources":M.RESOURCES,"client_kind":kind,"client_root":str(base/prefix),
                       "reference_authority":mapped,"reference":self.rows["reference_report"],
                       "fixed_reference_controller":self.rows["fixed_reference"],"common":self.rows["common"],
                       "strict_comparer":self.rows["comparer"],"original_worker":self.rows["original_rankn_worker"],
                       "owner_dependencies":{"observer":self.rows["owner_observer"],"client":self.rows["owner_client"]},
                       "plan":plan,"observations":observations,"shared_ci_admission":gate_row,"admission":admission,
                       "source_lock":source_lock,"actual_lock":actual_lock,"source_index":source,"cold_report":cold,
                       "native":actual_lock["native"]}
                    context=M.prepare_worker(q,M.read,self.authority,self.worker)
                    self.assertEqual(len(context["plan"]["cases"]),3043);self.assertEqual(len(context["expected"]),3043)
                    self.assertEqual(context["client14"],index["canonical_client14"if kind=="canonical"else"client14"])
                    binding=context["ci_execution_binding"]
                    self.assertIsNone(binding["full_SOURCE_admission"]);self.assertIsNone(binding["original32_qualification"])
                    self.assertFalse(binding["historical_H_job_completion_claimed"])
                    del context
                    note("real worker prefix "+kind+" all3043/14 mappings with explicit gate fixture only")
                q["client_root"]=str(base/"client14")
                rejected(lambda:M.prepare_worker(q,M.read,self.authority,self.worker),"worker canonical role redirected to matching")
            finally:M.load_admission=original_loader

    def test_resources_and_no_history_transfer(self):
        declaration=M.parse(self.raw["execution_declaration"])
        old=declaration["original_native_resources"]
        self.assertEqual(old["timeout_seconds"],1200)
        self.assertEqual(old["memory_max_bytes"],4294967296)
        self.assertEqual(old["nice"],0);self.assertIsNone(old["cpu_quota_percent"])
        self.assertEqual(M.RESOURCES["worker_timeout_seconds"],1200)
        self.assertEqual(M.RESOURCES["outer_timeout_seconds"],1300)
        self.assertEqual(M.RESOURCES["native_session_timeout_seconds"],30)
        self.assertEqual(M.RESOURCES["replay_session_timeout_seconds"],10)
        self.assertFalse(self.relation["historical_SOURCE_and_original32_qualification_inherited"])
        note("original1200s/4GiB/Nice0/no quota/30s native/10s replay retained; distinct1300s outer")
if __name__=="__main__":
    begin=time.monotonic()
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Original3043))
    print(json.dumps({"schema":"heptatorch.current110.original3043.local-controls.v1",
        "status":"PASS"if result.wasSuccessful()else"FAIL","tests":result.testsRun,
        "checks":CHECKS,"checks_count":len(CHECKS),"elapsed_seconds":time.monotonic()-begin,
        "actual_helper_process_records":PROCESS_RESULTS,
        "native_executed":False,"Torch_executed":False,"real_helper_worker_processes":4,"real_helper_descendant_processes":3,
        "complete3043_reference_cases":3043,"actual_CI_or_H_execution":False},sort_keys=True))
    raise SystemExit(0 if result.wasSuccessful()else 1)

