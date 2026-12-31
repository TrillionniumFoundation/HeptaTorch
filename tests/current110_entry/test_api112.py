#!/usr/bin/env python3
"""Portable API112 binding regressions; no native or Torch execution."""
import ast,copy,hashlib,importlib.util,json,sys,types,unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
CONTROLS=ROOT/'tools/current_runtime/current110_api112'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


ORIGINAL_WORKER_PIN={"bytes":3638,"sha256":"97cc2a28413f2ebc4156d1d4053dfa4fcbb627c8cab3c40da0ec961032299384"}
ORIGINAL_WORKER_TEXT="started=time.monotonic(); results=[]; fatal=None\ntry:\n    for case in Q['cases']:\n        observed=dict(case=case,outputs=[]); owned=[]; release_errors=[]\n        trace=ROOT/'traces'/case['id']\n        try:\n            SESSION_SETUP = True\n            try:\n                session = H.TensorSession(Q['native']['path'],expected_sha256=Q['native']['sha256'],timeout=5,trace_directory=str(trace))\n            finally:\n                SESSION_SETUP = False\n            with session:\n                try:\n                    dtype=getattr(H,case['dtype']); raw=bytes.fromhex(case['input_hex'])\n                    base=session.from_bytes(raw,case['shape'],dtype=dtype,requires_grad=case['requires_grad']); owned.append(base); source=base\n                    if case['transpose']:\n                        source=base.transpose(0,1); owned.append(source)\n                    expected=bytes.fromhex(case['expected_hex'])\n                    for entry in ('method','function'):\n                        output=source.logical_not() if entry=='method' else H.logical_not(source,out=None)\n                        owned.append(output); meta=output.metadata(); values=output.to_bytes()\n                        fact=dict(entry=entry,values_hex=values.hex(),shape=list(meta.shape),dtype=meta.dtype.name,requires_grad=meta.requires_grad,is_leaf=meta.is_leaf)\n                        observed['outputs'].append(fact)\n                        need(output is not source and values==expected and list(meta.shape)==case['expected_shape'] and meta.dtype is H.bool and not meta.requires_grad and meta.is_leaf,'default logical_not values, shape, bool dtype and gradient metadata')\n                        inverse=output.logical_not(); owned.append(inverse)\n                        need(inverse.to_bytes()==bytes(1-x for x in expected),'native bool result can be consumed again')\n                        need(base.to_bytes()==raw,'input storage remains unchanged')\n                    observed['status']='PASS_DEFAULT_OUTPUT_CASE'\n                except BaseException as error:\n                    observed.update(status='FAIL_DEFAULT_OUTPUT_CASE',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))\n                finally:\n                    for tensor in reversed(owned):\n                        if not tensor._released and not session.closed:\n                            try: tensor.release()\n                            except BaseException as error: release_errors.append(dict(type=type(error).__name__,message=str(error)))\n                    if release_errors: observed.update(status='FAIL_RELEASE',release_errors=release_errors)\n            transport=parse((trace/'transport.json').read_bytes()); observed['transport']=transport\n            need(transport['clean_eof'] and transport['exit_code']==0 and transport['process_stopped'] and not transport['cleanup_errors'] and transport['error'] is None,'actual clean native process and EOF')\n        except BaseException as error:\n            observed.update(status='FAIL_NATIVE_SESSION',session_error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))\n        results.append(observed)\n        put('cases/'+case['id']+'.json',enc(observed))\n        if BUDGET_EXPIRED: raise TimeoutError('public API probe deadline expired')\n    for name,raw in clients.items(): need((ROOT/'client14'/name).read_bytes()==raw,'all14 client outputs unchanged')\n    for fact in list(WATCH.values()): read(fact['input'])\nexcept BaseException as error: fatal=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())\nsignal.alarm(0)\n"
ORIGINAL_COMMON_COMPUTATION_PIN={"bytes":2938,"sha256":"82a85ece7587ee00acad29bd867d25f0d569910c11b6029cf8333e3091e7bb76"}
ORIGINAL_MACHINE_FUNCTION_PIN={"bytes":5417,"sha256":"9810250dd8cb8ad1393c00ff37227c9419e07055f2557fcfcd444137903231e3"}

CI65_FIXTURE_PINS={"REPORT.json":{"bytes":111827,"sha256":"1a23132461e0146e88660d5c611142c7aecc35b3cae97a5ba369f91cba10b82e"},"HANDOFF.json":{"bytes":1211,"sha256":"7f10e91894f313a68aa6ea9d89bd3e4e5e6f3025bf69da2e21e22f483c4d0102"},"stdout.log":{"bytes":992,"sha256":"d2075c30485caf1c0e1bf7ed6cd165bf156089b136757ac98f798cc0cb187559"}}

class Current110API112(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.R=load('_api112_runner_test',ROOT/'tools/current_runtime/current110_api112.py')
        cls.F=load('_api112_factory_test',CONTROLS/'FACTORY.py')
        cls.assets={n:(CONTROLS/n).read_bytes()for n in cls.F.INPUT_PINS}
        cls.A=cls.R.module('_api112_admission_test',cls.assets['CI_ADMISSION.py'],CONTROLS/'CI_ADMISSION.py')
        cls.q=cls.F.parse(cls.assets['ORIGINAL_REQUEST.json'])
        cls.profile=json.loads((ROOT/'runtime/current110/PROFILE.json').read_bytes())
    def test_01_complete_original_inputs(self):
        self.assertEqual(set(self.assets),set(self.R.INPUT_PINS))
        for name,raw in self.assets.items():self.assertEqual(pin(raw),self.F.INPUT_PINS[name])
        self.assertEqual(pin((CONTROLS/'FACTORY.py').read_bytes()),self.R.FACTORY_PIN)
    def test_02_all112_and18_complex(self):
        self.assertEqual(self.F.parse(self.assets['ORIGINAL_PLAN.json']),self.q['cases'])
        self.assertEqual(len(self.q['cases']),112)
        self.assertEqual(len({c['id']for c in self.q['cases']}),112)
        self.assertEqual(sum(c['dtype']in('complex64','complex128')for c in self.q['cases']),18)
        self.assertEqual(self.q['resources'],dict(cpu_seconds=90,alarm_seconds=120,timeout_seconds=130,memory_max_bytes=536870912,nice=19))
    def test_03_all14_current_preimages_and_full_three_inverses(self):
        values={}
        for name,row in self.q['base_clients'].items():
            raw=(ROOT/'runtime/current110/client14'/name).read_bytes()
            self.assertEqual(pin(raw),{k:row[k]for k in ('bytes','sha256')});values[name]=raw
        patches=self.F.parse(self.assets['ORIGINAL_PATCH.json'])['files']
        self.assertEqual(patches,self.q['patches']);self.assertEqual(len(patches),3)
        for change in patches:
            before=change['before']['whole_utf8'].encode();after=change['after']['whole_utf8'].encode()
            self.assertEqual(values[change['path']],before);value=before
            for step in change['steps']:
                a,b=step['before'].encode(),step['after'].encode();at=step['offset']
                self.assertEqual(pin(value),step['input']);self.assertEqual(value[at:at+len(a)],a)
                value=value[:at]+b+value[at+len(a):];self.assertEqual(pin(value),step['output'])
            self.assertEqual(value,after)
            for step in reversed(change['steps']):
                a,b=step['before'].encode(),step['after'].encode();at=step['offset']
                self.assertEqual(value[at:at+len(b)],b);value=value[:at]+a+value[at+len(b):]
            self.assertEqual(value,before);values[change['path']]=after
        self.assertEqual({n:pin(raw)for n,raw in values.items()},self.q['expected_clients'])
        self.assertEqual(len(values),14)
        for n,raw in values.items():compile(raw,n,'exec',dont_inherit=True,optimize=0)
    def test_04_unbound_render_preserves_entire_worker_and_original_helpers(self):
        q=copy.deepcopy(self.q);q.update(output='/tmp/current110-api112-unbound-test',ready=False,admission=None)
        raw,controller,inverse,worker,helpers=self.F.api_render(self.assets,q,{},None)
        before,after=self.F.verify_whole(inverse)
        self.assertEqual(before,self.assets['ORIGINAL_CONTROLLER.py']);self.assertEqual(after,controller)
        self.assertEqual(worker,ORIGINAL_WORKER_TEXT.encode())
        self.assertEqual(pin(worker),ORIGINAL_WORKER_PIN)
        self.assertEqual(controller.count(worker),1)
        self.assertEqual({n:self.F.api_function_bodies(controller)[n]for n in helpers},helpers)
        self.assertLessEqual(len(controller)+1,131072);self.assertLessEqual(len(raw),1048576)
        self.assertIn(b'resource.setrlimit(resource.RLIMIT_CPU,(90,90))',controller)
        self.assertIn(b'signal.alarm(120)',controller)
    def test_05_unbound_rejected_before_io(self):
        def forbidden(row):raise AssertionError('unexpected physical read')
        with self.assertRaises(ValueError):self.A.api_admit(forbidden,dict(ready=False),{},None)
        with self.assertRaises(ValueError):self.A.api_actual_declaration(None)
        with self.assertRaises(ValueError):self.F.derive(self.assets,{},None,forbidden,'/tmp/unbound')
    def test_06_fixed_complete_canonical_source_and_ten_functions(self):
        fixed=self.A.CI_FIXED_COMMON
        self.assertEqual(fixed['limits'],self.profile['original14_limits'])
        self.assertEqual(fixed['counts'],dict(functions=4470,blocks=44441,instructions=210404,external_calls=26562,unit_count=64))
        required=self.F.parse(self.assets['REQUIRED_TEN_FUNCTIONS.json'])
        self.assertEqual({n:r['pin']for n,r in required.items()},fixed['required_functions'])
        self.assertEqual(len(required),10)
        for row in required.values():self.assertEqual(pin(row['whole_utf8'].encode()),row['pin'])
        self.assertIsNone(self.profile['expected_native_sha256'])
    def test_07_preserve_complete_original_shared_recomputations(self):
        before=self.assets['ADMISSION.py'];after=self.assets['CI_ADMISSION.py']
        start=before.index(b"    M=types.ModuleType('_api112_original_source_gate')")
        end=before.index(b'    return dict(schema=',start);body=before[start:end]
        self.assertEqual(pin(body),ORIGINAL_COMMON_COMPUTATION_PIN)
        self.assertEqual(after.count(body),1)
    def test_08_preserve_existing_ci_machine_verifier(self):
        raw=(ROOT/'tools/current_runtime/current110_ci.py').read_bytes()
        tree=ast.parse(raw);node=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='complete_machine_result')
        lines=raw.splitlines(keepends=True);body=b''.join(lines[node.lineno-1:node.end_lineno])
        self.assertEqual(pin(body),ORIGINAL_MACHINE_FUNCTION_PIN)
        controller=load('_api112_outer_test',ROOT/'tools/current_runtime/current110_ci.py')
        self.assertEqual(controller.MEMORY_MAX,4294967296);self.assertEqual(controller.WALL_SECONDS,600)
        self.assertEqual(controller.API112_PIN,(len((ROOT/controller.API112).read_bytes()),pin((ROOT/controller.API112).read_bytes())['sha256']))
        for name,identity in controller.API112_INPUT_PINS.items():self.assertEqual((len((CONTROLS/name).read_bytes()),pin((CONTROLS/name).read_bytes())['sha256']),identity)

    def _ci65_fixture(self):
        base=Path(__file__).parent/'api112_ci65_fixture';raws={}
        for name,identity in CI65_FIXTURE_PINS.items():
            raw=(base/name).read_bytes();self.assertEqual(pin(raw),identity);raws[name]=raw
        records=[self.F.parse(line)for line in raws['stdout.log'].splitlines()]
        cold=self.F.parse(raws['REPORT.json'])
        self.assertEqual(pin(raws['REPORT.json']),{k:records[1]['report'][k]for k in ('bytes','sha256')})
        self.assertEqual(pin(raws['HANDOFF.json']),{k:records[1]['handoff'][k]for k in ('bytes','sha256')})
        evidence=dict(cold_report=records[1]['report'],native=cold['native'],build=cold['build'],products=cold['product_readback'])
        return raws,records,cold,evidence
    def test_09_real_ci65_handoff_positive_and_old_rejection(self):
        raws,records,cold,evidence=self._ci65_fixture();seen=[]
        old=dict(elapsed_seconds=cold['elapsed_seconds'],error=None,native=evidence['native'],report=evidence['cold_report'],status=cold['status'])
        self.assertNotEqual(records[1],old)
        def take(row):
            self.assertEqual(row,records[1]['handoff']);seen.append(row)
            return raws['HANDOFF.json']
        self.assertEqual(self.A.api_ci65_handoff(take,cold,evidence,records),records[1]['handoff'])
        self.assertEqual(seen,[records[1]['handoff']])
    def test_10_real_ci65_handoff_tampering_rejected(self):
        raws,records,cold,evidence=self._ci65_fixture();original=self.F.parse(raws['HANDOFF.json'])
        edits=[('status','FAIL'),('execution_origin','historical-H'),('historical_H_job_completion_claimed',True),('native_execution',True),('qualification','PASS')]
        variants=[]
        for key,value in edits:
            bad=copy.deepcopy(original);bad[key]=value;variants.append((key,bad))
        for key in ('native','report','build','product_readback'):
            bad=copy.deepcopy(original);bad[key]['sha256']='0'*64;variants.append((key,bad))
        bad=copy.deepcopy(original);bad.pop('schema');variants.append(('missing_schema',bad))
        bad=copy.deepcopy(original);bad['unknown']=True;variants.append(('extra_field',bad))
        for name,value in variants:
            raw=self.F.enc(value);messages=copy.deepcopy(records);messages[1]['handoff'].update(pin(raw))
            with self.subTest(name=name),self.assertRaises(ValueError):
                self.A.api_ci65_handoff(lambda row,raw=raw:raw,cold,evidence,messages)
        mutations=[]
        bad=copy.deepcopy(records);bad[1].pop('handoff');mutations.append(('missing_handoff',bad))
        bad=copy.deepcopy(records);bad[1]['handoff']['path']+='.wrong';mutations.append(('wrong_path',bad))
        bad=copy.deepcopy(records);bad[1]['handoff']['sha256']='0'*64;mutations.append(('wrong_digest',bad))
        bad=copy.deepcopy(records);bad[1]['elapsed_seconds']+=1;mutations.append(('wrong_elapsed',bad))
        bad=copy.deepcopy(records);bad[1]['unknown']=True;mutations.append(('extra_stdout_field',bad))
        for name,messages in mutations:
            with self.subTest(name=name),self.assertRaises(ValueError):
                self.A.api_ci65_handoff(lambda row:raws['HANDOFF.json'],cold,evidence,messages)
        self.assertEqual(len(variants)+len(mutations),16)

if __name__=='__main__':unittest.main()
