"""Regenerate frozen Linear observations from all recorded wire frames; no process runs."""
import argparse,ast,hashlib,importlib.util,json,os,struct,sys
from pathlib import Path
PRIMITIVES={'bytes':2576,'sha256':'7a6dff3b0ebc281764eee0d8431e2cf64a7030462e2e2100887ef4a2f8662bea'}
PROBE={'bytes':12570,'sha256':'73b7f67a2acb8aa386cb3f425448e0d1dddc9f51029ba6113b34e0e4fe8011bb'}
PLAN={'bytes':11247,'sha256':'2939bff0a7d8358d2c1e14e1e5c4a0739fc2394759b63a2a0391adbad475d0ca'}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def physical(p):
 s=p.stat();return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--root',type=Path,required=True);ap.add_argument('--groups',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--current-bindings',type=Path,required=True)
    args=ap.parse_args();root=args.root.resolve();args.output.mkdir(parents=True,exist_ok=False)
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    assert pin((root/'source/record_primitives.py').read_bytes())==PRIMITIVES
    primitive=load('linear_record_primitives',root/'source/record_primitives.py');sys.addaudithook(primitive.deny_execution)
    assert pin((root/'source/probe_v1.py').read_bytes())==PROBE
    assert pin((root/'plans/frozen-plan-v1.json').read_bytes())==PLAN
    plan=json.loads((root/'plans/frozen-plan-v1.json').read_bytes());groups=json.loads(args.groups.read_bytes())
    assert groups['schema']=='heptatorch.linear.recorded-populations.v1'
    all_results=[];ledger={}
    def read(p):
        p=p.resolve();phys=physical(p);b=p.read_bytes();assert physical(p)==phys
        row={**pin(b),'physical':phys};assert str(p) not in ledger or ledger[str(p)]==row;ledger[str(p)]=row
        return b
    read(args.groups);read(Path(__file__));read(root/'source/record_primitives.py');read(root/'source/probe_v1.py');read(root/'plans/frozen-plan-v1.json')
    assert len(groups['populations'])==6
    for group in groups['populations'][-1:]:
        assert group['name']=='native-fused-v4'
        profile_path=root/group['profile'];profile_raw=read(profile_path);assert pin(profile_raw)==group['profile_pin']
        profile=json.loads(profile_raw);IMAGE=profile['image'];bindings=root/group['bindings'];actual=root/group['actual']
        assert {p.name:pin(read(p)) for p in sorted(bindings.glob('*.py'))}==profile['bindings'] and len(profile['bindings'])==11
        old_tensor=read(bindings/'_tensor.py')
        current=args.current_bindings.resolve()
        actual_pins={p.name:pin(read(p)) for p in sorted(current.glob('*.py'))}
        assert set(actual_pins)==set(profile['bindings']) and len(actual_pins)==11
        for name,value in actual_pins.items():
            if name!='_tensor.py':assert value==profile['bindings'][name],name
        new_tensor=read(current/'_tensor.py')
        assert pin(new_tensor)=={'bytes':45395,'sha256':'de5ef9b5bba409c6d33a74303ec0c292055a9cb1263481791b8f5bb2fee65765'}
        def unchanged_tensor_ast(raw):
            tree=ast.parse(raw)
            owner=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='Tensor')
            owner.body=[n for n in owner.body if not isinstance(n,ast.FunctionDef) or n.name not in {'real','imag','fill_'}]
            return ast.dump(tree,include_attributes=False)
        assert unchanged_tensor_ast(old_tensor)==unchanged_tensor_ast(new_tensor)
        bindings=current
        raw=read(actual/'report.json');assert pin(raw)==group['report_pin'];original=json.loads(raw)
        assert original['inputs_before']==original['inputs_after'] and original['profile']==profile
        assert original['cases']==42 and original['scope_diagnostics']==2 and original['sessions']==44
        ht=primitive.package(bindings);native=sys.modules['heptatorch._native'];tensor=sys.modules['heptatorch._tensor'];sessions=[]
        class Replay(native.NativeSession):
            def __init__(self, binary, *, expected_sha256, trace_directory, **kwargs):
                assert expected_sha256 == IMAGE['sha256'] and not kwargs
                self.directory = Path(trace_directory); self.directory.relative_to(actual)
                self.original = primitive.complete_trace(self.directory, native, IMAGE)
                self.events = (self.directory / 'frames.jsonl').open()
                self.requests = (self.directory / 'requests.frames.bin').open('rb')
                self.responses = (self.directory / 'responses.frames.bin').open('rb')
                self._closed, self.count = False, 0; sessions.append(self)
            def exchange(self, body, *, expected_opcodes=None):
                assert not self._closed and isinstance(body, (bytes, bytearray, memoryview))
                assert len(body) <= native.MAX_BODY_BYTES
                event = json.loads(next(self.events)); self.count += 1; assert event['frame'] == self.count
                request = self.requests.read(event['request']['bytes']); response = self.responses.read(event['response']['bytes'])
                assert pin(request) == event['request'] and pin(response) == event['response']
                assert request == b'HTOWNR01' + struct.pack('<Q', len(body)) + bytes(body)
                try: rows = native._parse_response(response[16:])
                except native.NativeError as error:
                    assert error.status == event['status']; raise
                assert event['status'] == 0
                if expected_opcodes is not None:
                    assert tuple(row.opcode for row in rows) == tuple(map(native._word, expected_opcodes))
                return rows
            def close(self):
                assert not self._closed and self.count == self.original['completed_frames']
                assert not self.events.read(1) and not self.requests.read(1) and not self.responses.read(1)
                self.events.close(); self.requests.close(); self.responses.close(); self._closed = True
            def __exit__(self, kind, error, tb):
                self.close(); return False
        tensor.NativeSession=Replay
        probe=load('linear_record_probe',root/'source/probe_v1.py')
        assert probe.cases()==plan['cases'] and probe.scope_cases()==plan['separate_scope_diagnostics']
        rows=[]
        for case in plan['cases']+plan['separate_scope_diagnostics']:
            folder=actual/case['id'];row={'id':case['id'],'case':case}
            expected=json.loads(read(folder/'observation.json'))
            with ht.TensorSession(Path('/recorded-linear-not-executed'),expected_sha256=IMAGE['sha256'],trace_directory=folder/'trace') as session:
                try:row.update(status='RETURNED',observation=probe.observe(ht,session,case))
                except Exception as error:
                    row.update(status='RAISED',exception_type=type(error).__name__,message=str(error),native_status=getattr(error,'status',None))
                try:row['audit_before_close']=session.audit()
                except Exception as error:row['audit_before_close']={'exception_type':type(error).__name__,'message':str(error)}
            original_traceback=expected.pop('traceback',None)
            if original_traceback is not None:
                assert row['status']=='RAISED' and isinstance(original_traceback,str) and original_traceback.startswith('Traceback (most recent call last):')
                assert row['exception_type'] in original_traceback
            assert row==expected,(group['name'],case['id'],row,expected)
            original_row=original['rows'][len(rows)];assert {k:v for k,v in original_row.items() if k!='traceback'}==row
            for p in sorted((folder/'trace').iterdir()):
                if p.is_file():read(p)
            rows.append(row)
        assert len(sessions)==44 and sum(s.count for s in sessions)==original['frames']==group['frames']
        assert all(s.closed for s in sessions)
        all_results.append({'name':group['name'],'sessions':44,'frames':original['frames'],
          'ordinary_cases':42,'separate_scope_diagnostics':2,'returned':sum(r['status']=='RETURNED' for r in rows[:42]),
          'all_original_requests_and_responses_consumed':True,'all_observations_recomputed':True,
          'original_tracebacks_preserved_not_recreated':True})
    for path,row in ledger.items():
        p=Path(path);assert physical(p)==row['physical'] and pin(p.read_bytes())=={k:row[k] for k in ('bytes','sha256')}
    report={'status':'PASS_COMPLETE_LINEAR_RECORD_REPLAY','groups':all_results,
       'sessions':sum(x['sessions'] for x in all_results),'frames':sum(x['frames'] for x in all_results),
       'inputs':ledger,'all_inputs_physically_unchanged':True,'native_executed':False,'Torch_executed':False,
       'default_promoted':False,'source33_qualified':False}
    with (args.output/'report.json').open('xb') as f:
        f.write((json.dumps(report,sort_keys=True,indent=2)+'\n').encode());f.flush();os.fsync(f.fileno())
    print(json.dumps({k:report[k] for k in ('status','groups','sessions','frames')}))
if __name__=='__main__':main()
