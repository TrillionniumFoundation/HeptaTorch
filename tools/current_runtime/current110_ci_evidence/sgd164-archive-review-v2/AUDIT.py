#!/usr/bin/env python3
"""Independent complete archived SGD164 readback and transcript replay.

No native executable, Torch, subprocess, network or historical filesystem is used.
Historical absolute addresses are provenance fields. A closed explicit archive
locator maps them to recovered bytes; historical inode/timestamps remain recorded
claims and are never asserted to describe the current container.
"""
import argparse
import ast
import collections
import copy
import gzip
import hashlib
import io
import json
import os
import pathlib
import stat
import struct
import sys
import time
import types
import zipfile
import zlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import REPLAY_CLIENT as Replay
from ARCHIVE import EXPECTED as ZIP_PIN

Path = pathlib.Path
HEAD = 'aa3b79af657194ee4c6b9ab3a0a08a9a3b673dd9'
HIST_ROOT = '/home/runner/work/_temp/heptatorch-current110-52870759385-1/'
HIST_REPO = '/home/runner/work/HeptaTorch/HeptaTorch/'
HIST_RESULT = HIST_ROOT + 'sgd-lifecycle/result/'
INVENTORY_PIN = dict(bytes=2885868, sha256='a7e9443753750c88a2e3b46a5e144ddb9df42ba30b4515a55b2c6db601f8dc53')
CONTROLLER_PIN = dict(bytes=24328, sha256='e4118c421f13cf06f4bc980d8bdc812b137c33b5d10656dfee9b64501a728ea2')
NATIVE_PIN = dict(bytes=16756736, sha256='8f898d43946becbf2f8b0627621cc6d36c3e29645ff16cca84411cf52e0f263d')

def need(v, m):
    if not v:
        raise AssertionError(m)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def row_pin(row):
    return {k: row[k] for k in ('bytes', 'sha256')}

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def pairs(rows):
    result = {}
    for key, value in rows:
        need(key not in result, 'no duplicate JSON keys')
        result[key] = value
    return result

def parse(raw):
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=lambda x: (_ for _ in ()).throw(AssertionError('finite JSON only')))

def ver(st):
    return [st.st_dev, st.st_ino, st.st_mode, st.st_nlink, st.st_size, st.st_mtime_ns, st.st_ctime_ns]

def whole(path):
    need(not path.is_symlink() and path.is_file(), 'ordinary local archived file: ' + str(path))
    a = path.stat(); need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1, 'single ordinary archived file')
    raw = path.read_bytes()
    need(ver(a) == ver(path.stat()) and len(raw) == a.st_size, 'unchanged actual local read version')
    return raw

def literal(raw, name):
    for node in ast.parse(raw).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            return ast.literal_eval(node.value)
    raise AssertionError('missing exact original literal: ' + name)

class Audit:
    def __init__(self, archive, extracted):
        self.archive = archive; self.root = extracted
        self.result = extracted / 'sgd-lifecycle/result'
        self.original = self.result / 'original-repository'
        self.reads = {}; self.locators = {}; self.archive_aliases = []; self.supplemental_used = {}
        self.supplemental_root = Path(__file__).resolve().parent
        self.supplemental = {r['input']['path']: r for r in parse(whole(self.supplemental_root/'SUPPLEMENTAL_CODE_INPUTS.json'))}
        need(len(self.supplemental)==4 and all(r['commit']==HEAD for r in self.supplemental.values()), 'exact four fixed-head checkout controls')
        raw = whole(extracted.parent / 'COMPLETE_ZIP_INVENTORY.jsonl')
        need(pin(raw) == INVENTORY_PIN, 'fixed complete freshly verified ZIP inventory')
        rows = [parse(x) for x in raw.splitlines()]
        self.inventory = {r['path']: r for r in rows}
        need(len(rows) == len(self.inventory) == 11787 and sum(r['bytes'] for r in rows) == 415101391, 'entire original artifact membership')
        self.z = zipfile.ZipFile(archive)
        need(set(self.z.namelist()) == set(self.inventory), 'closed exact full archive names')
        for name in self.inventory:
            for ancestor in pathlib.PurePosixPath(name).parents:
                if str(ancestor) != '.': need(str(ancestor) not in self.inventory, 'complete ancestor collision rejection')
        self.by_pin = collections.defaultdict(list)
        for name, row in self.inventory.items(): self.by_pin[(row['bytes'], row['sha256'])].append(name)
    def raw(self, name):
        need(name in self.inventory, 'exact archived member: ' + name)
        local = self.root.joinpath(*pathlib.PurePosixPath(name).parts)
        raw = whole(local) if local.exists() else self.z.read(name)
        need(pin(raw) == row_pin(self.inventory[name]), 'entire local/ZIP member bytes: ' + name)
        self.reads[name] = pin(raw)
        return raw
    def data(self, name): return parse(self.raw(name))
    def input_row(self, row):
        path = row['path']; expected = row_pin(row)
        choices = []
        if path.startswith(HIST_ROOT): choices.append(path[len(HIST_ROOT):])
        if path.startswith(HIST_REPO + 'runtime/current110/'):
            relative = path[len(HIST_REPO + 'runtime/current110/'):]
            choices += ['restored/' + relative, 'sgd-lifecycle/result/candidate110/' + relative]
        prefix = HIST_REPO + 'tools/current_runtime/current110_sgd_lifecycle/original/'
        if path.startswith(prefix):
            relative = path[len(prefix):]
            choices.append('sgd-lifecycle/result/ORIGINAL_SGD_RUN.py' if relative == 'tests/integrated_sgd_names_r54_v1/run.py' else 'sgd-lifecycle/result/original-repository/' + relative)
        exact = {
          HIST_REPO + 'tools/current_runtime/current110_sgd_lifecycle.py': 'sgd-lifecycle/result/CONTROLLER.py',
          HIST_REPO + 'tools/current_runtime/current110_sgd_lifecycle/SGD_RUN.py': 'sgd-lifecycle/result/original-repository/tests/integrated_sgd_names_r54_v1/run.py',
          HIST_REPO + 'tools/current_runtime/current110_sgd_lifecycle/SGD_RUN_WHOLE_INVERSE.json': 'sgd-lifecycle/result/SGD_RUN_WHOLE_INVERSE.json',
          HIST_REPO + 'tools/current_runtime/current110_supervised65.py': 'native/result/CONTROLLER.py',
          HIST_REPO + 'tools/current_runtime/current110_machine64.py': 'machine/result/CONTROLLER.py',
        }
        if path in exact: choices.append(exact[path])
        available = [n for n in choices if n in self.inventory and row_pin(self.inventory[n]) == expected]
        kind = 'explicit historical-to-archive locator'
        if not available:
            available = self.by_pin[(expected['bytes'], expected['sha256'])]
            kind = 'archive byte-identity witness only; historical path not reenacted'
        if not available and path in self.supplemental:
            record = self.supplemental[path]
            need(record['input']==dict(path=path,**expected) and record['local_relative']=='FIXED_CHECKOUT_CONTROLS/'+Path(path).name, 'exact supplemental input and fixed relative locator')
            raw=whole(self.supplemental_root/record['local_relative'])
            need(pin(raw)==expected and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==record['git_blob_sha1'], 'complete independently recovered fixed Git control')
            self.supplemental_used[path]=record
            self.locators[path]=dict(archive_member=None, fixed_git_blob=record['git_blob_sha1'], relation='exact fixed-head Git byte witness; not embedded in original ZIP', identity=expected)
            return raw
        if not available:
            self.archive_aliases.append(dict(input=row, archive_member=None, status='DECLARED_INPUT_NOT_EMBEDDED'))
            return None
        selected = available[0]; raw = self.raw(selected)
        self.locators[path] = dict(archive_member=selected, relation=kind, identity=expected)
        return raw
    def final_readback(self):
        for name, p in list(self.reads.items()): need(pin(self.raw(name)) == p, 'complete final archive readback')
        for record in list(self.supplemental_used.values()): self.input_row(record['input'])

class VirtualPath:
    """In-memory negative control, never substitutes a real archived input."""
    def __init__(self, values, name=''):
        self.values, self.name = values, name
    def __truediv__(self, name): return VirtualPath(self.values, name)
    def read_bytes(self): return self.values[self.name]

def original_readbacks(a, controller, fixed, custody, result):
    O = a.original
    common_path = O / 'tests/integrated_compat_r53_v1/common.py'
    C = Replay.functions(common_path, ['need', 'pin', 'file_pin', 'json_bytes', 'read', 'trace_record', 'frozen_inputs'],
        {'HERE': common_path.parent, 'REPOSITORY': O, 'sys': sys, 'FROZEN_SHA256': literal(whole(common_path), 'FROZEN_SHA256')})
    page = Replay.functions(O / 'tests/page_cursor_native_r53_v1/run.py', ['need', 'pin', 'frames'])
    locators = []
    def archived_trace(page_arg, directory, native):
        record = C.trace_record(page_arg, directory, native)
        relative = Path(directory).relative_to(a.root).as_posix()
        historical = HIST_ROOT + relative
        need(relative in {p.rsplit('/', 1)[0] for p in a.inventory if p.endswith('/transport.json')}, 'exact captured transcript directory')
        translated = dict(record, directory=historical)
        need({k:v for k,v in translated.items() if k != 'directory'} == {k:v for k,v in record.items() if k != 'directory'}, 'only explicit archive location translation')
        locators.append(dict(local_directory=str(directory), historical_directory=historical,
                             transport=record['transport'], no_historical_inode_claim=True))
        return translated
    adapter = types.SimpleNamespace(**C.__dict__); adapter.trace_record = archived_trace
    V = Replay.functions(O / 'tests/integrated_compat_r53_v1/verify.py', ['suite'], {'C':adapter})
    Controller = Replay.functions(a.result / 'CONTROLLER.py',
        ['need','pin','enc','unique','parse','whole_inverse','validate_named_case','named_readback','lifecycle_readback'], {'FIXED':fixed})
    frozen, plans = C.frozen_inputs()
    expected = a.data('sgd-lifecycle/result/original-repository/tests/integrated_sgd_names_r54_v1/EXPECTED.json')
    plan = expected['plan']
    need(expected['status'] == 'PASS' and expected['total'] == len(plan) == len(expected['cases']) == 56, 'frozen complete 56 reference cases')
    summaries = []; sessions = []
    for group in result['groups']:
        kind, role = group['kind'], group['role']; name = kind + '-' + role
        directory = a.result / name
        stdout = a.raw('sgd-lifecycle/result/' + name + '.stdout')
        stderr = a.raw('sgd-lifecycle/result/' + name + '.stderr')
        if kind == 'named':
            derived = Controller.named_readback(directory,role,custody,plan,expected,page,adapter,stdout,stderr)
            transports = derived['transports']
        else:
            derived = Controller.lifecycle_readback(directory,role,custody,frozen,plans,page,adapter,V,stdout,stderr)
            transports = derived['native_processes']
        need(derived['status'] == 'PASS' and not derived['failures'], 'original complete pure readback predicates: ' + name)
        need(transports == group['whole_original_transports'], 'all original archived transport fields independently reconstructed')
        if kind == 'named': need(transports == group['transports'], 'both named transcript inventories identical')
        for key in ('status','passed','total','native_frame_pairs','report'):
            need(derived[key] == group[key], 'exact original derived group field: ' + key)
        process = a.data('sgd-lifecycle/result/' + name + '.process.json')
        need(process == group['process'] and pin(enc(process)) == row_pin(group['process_original']), 'entire recorded original group process')
        need(process['timeout_seconds'] == 600 and process['status'] == 'PASS' and process['exit_code'] == 0
             and process['started'] is True and process['stdout_EOF'] is process['stderr_EOF'] is True
             and process['timed_out'] is False, 'original group timeout/exit/full EOF')
        need(process['stdout'] == pin(stdout) and process['stderr'] == pin(stderr) and not stderr, 'both complete original group streams')
        actual = a.data('sgd-lifecycle/result/ENDPOINT_REQUEST.json')['actual_lock']
        command = ['/usr/bin/python3','-I','-S','-B',HIST_RESULT+'original-repository/tests/'+('integrated_sgd_names_r54_v1/run.py' if kind=='named' else 'python_sgd_lifecycle_r52_v1/run.py')]
        if kind == 'named':
            command += ['--mode','native','--candidate',HIST_RESULT+'candidate110','--source-index',actual['source_index']['path'],
                '--source-index-sha256',actual['source_index']['sha256'],'--binary',actual['native']['path'],'--expected-sha256',actual['native']['sha256'],
                '--build-report',actual['build']['path'],'--role',role,'--output',HIST_RESULT+name,
                '--ci-bridge',HIST_REPO+'tools/current_runtime/current110_sgd_lifecycle/CI_BRIDGE.py',
                '--ci-request',HIST_RESULT+'ENDPOINT_REQUEST.json','--ci-request-sha256',pin(a.raw('sgd-lifecycle/result/ENDPOINT_REQUEST.json'))['sha256']]
        else:
            command += ['--client',HIST_RESULT+'candidate110/'+role,'--binary',actual['native']['path'],
                '--expected-sha256',actual['native']['sha256'],'--output',HIST_RESULT+name,'--label','current110-same-ci-sgd-lifecycle']
        need(process['command'] == command, 'entire original exact invocation and same-run bindings')
        for trace in transports:
            need(trace['directory'].startswith(HIST_RESULT+name+'/'), 'same group original provenance')
            local = a.root / trace['directory'][len(HIST_ROOT):]
            streams = page.frames(local,custody['native'])
            events = [parse(x) for x in whole(local/'frames.jsonl').splitlines()]
            status_counts = collections.Counter(str(e['status']) for e in events)
            commands = collections.Counter()
            for request,response,event in zip(streams['request']['bodies'],streams['response']['bodies'],events):
                magic,count,size,flags = struct.unpack_from('<8s3Q',request)
                need(magic in (b'HTORCH03',b'HTOPT066',b'HTINSP01',b'HTSTOR01') and size == len(request) and count >= 1
                     and 32+64*count <= size and flags == (0 if magic==b'HTORCH03' else 1), 'complete original request protocol header')
                need(magic==b'HTORCH03' or count==1, 'versioned original request is single-command')
                ops=[struct.unpack_from('<Q',request,32+64*i)[0] for i in range(count)]
                commands.update(str(o) for o in ops)
                rmagic,rversion,rcount,status = struct.unpack_from('<8s3Q',response)
                need(rmagic==b'HTORSP03' and rversion==3 and status==event['status'], 'full actual application response header/status')
                if status:
                    need(rcount==0 and len(response)==32, 'atomic refusal has no trial outputs')
                else:
                    need(rcount==count, 'all command response records present')
                    at=32
                    for op in ops:
                        need(at+32<=len(response),'whole response record')
                        opcode,error,value,length=struct.unpack_from('<4Q',response,at);at+=32
                        need(opcode==op and error==0 and at+length<=len(response),'response opcode/error/payload extent')
                        at+=length
                    need(at==len(response),'no unconsumed application response bytes')
            sessions.append(dict(kind=kind,role=role,case=local.name,frames=streams['frame_count'],
                 requests=streams['request']['pin'],responses=streams['response']['pin'],
                 status_counts=dict(status_counts),opcodes=dict(sorted(commands.items(),key=lambda x:int(x[0])))))
        summaries.append(dict(kind=kind,role=role,cases=derived['total'],frames=derived['native_frame_pairs'],
            original_pure_readback_pass=True,entire_process_argv_equal=True,process=pin(a.raw('sgd-lifecycle/result/'+name+'.process.json')),
            report=derived['report'],stdout=pin(stdout),stderr=pin(stderr)))
    need(len(sessions)==164 and sum(x['frames'] for x in sessions)==9596,'all164 complete transcripts/all9596 frame pairs')
    return Controller,page,dict(groups=summaries,sessions=sessions,archive_locators=locators)


def negative_controls(a, page, controller, fixed, custody):
    path=a.result/'lifecycle-client14/float32_step_hidden'
    names=('transport.json','frames.jsonl','requests.frames.bin','responses.frames.bin','stderr.bin','stdout-after-responses.bin')
    original={n:whole(path/n) for n in names}
    tests=[]
    def check(name, values, native=None):
        try:page.frames(VirtualPath(values),native or custody['native'])
        except (AssertionError,ValueError,struct.error) as e:tests.append(dict(name=name,rejected=True,type=type(e).__name__,message=str(e)))
        else:raise AssertionError('negative control accepted: '+name)
    def pack(values, terminal=None, events=None):
        terminal=copy.deepcopy(terminal if terminal is not None else parse(original['transport.json']))
        if events is not None:values['frames.jsonl']=b''.join(json.dumps(x,sort_keys=True).encode()+b'\n'for x in events)
        for n in ('requests.frames.bin','responses.frames.bin','frames.jsonl'):terminal[n]=pin(values[n])
        values['transport.json']=enc(terminal);return values
    for key,value in [('clean_eof',False),('process_stopped',False),('exit_code',4),('automatic_request_retry',True),('completed_frames',0)]:
        t=parse(original['transport.json']);t[key]=value;v=dict(original);v['transport.json']=enc(t);check('terminal_'+key,v)
    check('wrong_exact_native',dict(original),dict(custody['native'],sha256='0'*64))
    for stream in ('requests.frames.bin','responses.frames.bin'):
        v=dict(original);v[stream]=v[stream]+b'X';check('unindexed_trailing_'+stream,pack(v))
        v=dict(original);b=bytearray(v[stream]);b[0]^=1;v[stream]=bytes(b);check('wrong_envelope_'+stream,pack(v))
        v=dict(original);v[stream]=v[stream][:-1];check('truncated_'+stream,pack(v))
    events=[parse(x)for x in original['frames.jsonl'].splitlines()]
    e=copy.deepcopy(events);e[0]['frame']=2;check('event_ordinal',pack(dict(original),events=e))
    e=copy.deepcopy(events);e[0]['status']=99;check('event_vs_response_status',pack(dict(original),events=e))
    e=copy.deepcopy(events);e[0]['request']['sha256']='0'*64;check('individual_request_custody',pack(dict(original),events=e))
    v=dict(original);v['stderr.bin']=b'failure';t=parse(v['transport.json']);t['stderr']=pin(v['stderr.bin']);v['transport.json']=enc(t);check('nonempty_native_stderr',v)
    expected=a.data('sgd-lifecycle/result/original-repository/tests/integrated_sgd_names_r54_v1/EXPECTED.json')
    named=a.data('sgd-lifecycle/result/named-client14/REPORT.json')['cases'][0]
    for name,change in [('wrong_case',lambda r:r['case'].update(dtype='float64')),('wrong_numeric',lambda r:r['observation']['parameters'][0].__setitem__(0,99.0)),('false_owner_obligation',lambda r:r.update(native_obligations_valid=False))]:
        row=copy.deepcopy(named);change(row)
        try:controller.validate_named_case(named['case'],row,expected['cases'][0]['observation'])
        except (AssertionError,ValueError) as e:tests.append(dict(name=name,rejected=True,type=type(e).__name__,message=str(e)))
        else:raise AssertionError('negative named observation accepted')
    # Full unchanged client/case execution must also reject a changed archived
    # application command even if its surrounding container is regenerated.
    class ChangedPage:
        @staticmethod
        def frames(directory,native):
            x=page.frames(directory,native)
            y=copy.deepcopy(x);b=bytearray(y['request']['bodies'][0]);b[32]^=1;y['request']['bodies'][0]=bytes(b);return y
    changed=Replay.replay_all(a.result,ChangedPage,roles=('client14',),kinds=('named',),limit=1)
    need(changed['status']=='FAIL_TRANSCRIPT_REPLAY' and changed['rows'][-1]['completed']==0 and 'AssertionError: exact generated request byte equality at frame 1:' in changed['rows'][-1]['traceback'],'original client rejects altered generated request at the exact first-byte comparison')
    tests.append(dict(name='unchanged_client_full_request_replay',rejected=True,detail=changed['rows'][-1]))
    need(len(tests)==20 and all(t['rejected']for t in tests),'all20 precise negative controls')
    return tests


def inspect_outputs(a, result, custody, endpoint, outer):
    inventory=a.data('sgd-lifecycle/result/COMPLETE_OUTPUT_INVENTORY.json')
    prefix='sgd-lifecycle/result/'
    actual={n[len(prefix):]for n in a.inventory if n.startswith(prefix)}
    need(actual==set(inventory)|{'REPORT.json','COMPLETE_OUTPUT_INVENTORY.json'},'complete closed original result output set')
    for n,row in inventory.items():
        need(row['path']==HIST_RESULT+n and pin(a.raw(prefix+n))==row_pin(row),'every original result output full bytes/path')
    need(len(inventory)==1317 and len(actual)==1319,'complete fixed result files')
    need(outer['sgd_lifecycle_result']==result,'entire original inner report embedded in original outer')
    profile=a.data('restored/PROFILE.json')
    need(profile['files']==custody['files'] and len(custody['files'])==110,'all110 complete original source/client identities')
    for n,p in custody['files'].items():
        need(pin(a.raw(prefix+'candidate110/'+n))==p and a.raw(prefix+'candidate110/'+n)==a.raw('restored/'+n),'copied candidate all110 equals complete source bytes')
    build=a.data('native/result/cold/build.json')
    need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['all_inputs_unchanged'] is True and build['objects_reused'] is False
         and len(build['units'])==build['units_planned']==64 and len(build['processes'])==65 and build['link_exit']==0,'actual fresh all65 build record')
    need(build['limits']==custody['limits']==endpoint['source_lock']['limits'] and len(build['limits'])==14,'all original fourteen resource limits exact')
    need(dict(bytes=build['native_bytes'],sha256=build['native_sha256'])==custody['native']==NATIVE_PIN,'native complete fixed identity')
    need(pin(a.raw('native/result/cold/heptatorch'))==NATIVE_PIN,'entire native file bytes')
    for unit,process in zip(build['units'],build['processes'][:-1]):
        obj=a.raw('native/result/cold/'+unit['name']+'.o');source=a.raw('native/result/cold/'+unit['name']+'.hepta')
        stderr=a.raw('native/result/cold/'+unit['name']+'.stderr')
        need(pin(obj)==dict(bytes=unit['object_bytes'],sha256=unit['object_sha256']) and pin(source)['sha256']==unit['source_sha256'],'all64 complete object and compile-source bytes')
        need(process['name']==unit['name'] and process['exit_code']==unit['compiler_exit']==0 and process['started'] is True
             and process['stdout_EOF'] is process['stderr_EOF'] is True and not stderr and process['stderr_bytes']==unit['compiler_stderr_bytes']==0,'original compiler terminal/EOF')
        need(pin(obj)==dict(bytes=process['stdout_bytes'],sha256=process['stdout_sha256']) and pin(source)==dict(bytes=process['input_bytes'],sha256=process['input_sha256']),'original compiler full input/output declaration')
    link=build['processes'][-1]
    need(link['exit_code']==0 and link['started'] is True and link['stdout_EOF'] is link['stderr_EOF'] is True and link['stderr_bytes']==0
         and dict(bytes=link['stdout_bytes'],sha256=link['stdout_sha256'])==NATIVE_PIN,'complete actual linker termination and native relation')
    machine=a.data('machine/result/REPORT.json')
    proofrow=machine['complete_machine_proof'];packed=a.input_row(proofrow['compressed'])
    need(packed is not None and proofrow==endpoint['actual_lock']['machine_proof'],'exact whole machine proof envelope')
    d=zlib.decompressobj();raw=d.decompress(packed,proofrow['decoded']['bytes']+1)
    need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==proofrow['decoded'],'entire machine proof single stream/Adler32/EOF/decoded bytes')
    proof=parse(raw)
    need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY' and machine['units_decoded']==64
         and machine['native']==result['native'] and machine['source_index']==result['source_index'] and machine['original_limits']==custody['limits'],'actual current machine identity/readback')
    need(machine['stack']==build['stack'] and machine['stack']['required_stack_bytes']==machine['stack']['maximum_path_bytes']+4096,'original whole stack relation')
    for branch in ('source_lock','actual_lock'):
        def walk(x):
            if isinstance(x,dict):
                if {'path','bytes','sha256'}<=x.keys(): a.input_row(x)
                for v in x.values():walk(v)
            elif isinstance(x,list):
                for v in x:walk(v)
        walk(endpoint[branch])
    for path,item in result['watched_inputs'].items():
        need(path==item['input']['path'] and len(item['version'])==7 and item['version'][4]==item['input']['bytes'],'complete recorded original input row and integral original physical metadata')
        a.input_row(item['input'])
    for path,p in custody['bound_inputs'].items():a.input_row(dict(path=path,**p))
    for path,p in custody['build_artifacts'].items():a.input_row(dict(path=path,**p))
    return dict(original_result_files=len(actual),declared_output_inventory=len(inventory),all_output_bytes_verified=True,
      candidate_source_members=110,all_source_bytes_equal=True,original_compiler_objects=64,original_build_processes=65,
      full_native_bytes=NATIVE_PIN,machine_proof=proofrow,decoded_machine_json_top_keys=sorted(proof),
      stack=machine['stack'],all14_limits=custody['limits'],original_machine_decoder_reexecuted=False,
      note='Machine proof bytes and recorded object/input relationships verified; this audit does not rerun compiler/linker/native or grant a new machine qualification.')


def resource_checks(a,outer,result):
    observed=a.data('sgd-lifecycle/OBSERVED_LIMITS.json');child=a.data('sgd-lifecycle/CHILD.json')
    need(outer['head']==result['head']==HEAD and outer['stage']=='sgd-lifecycle'
         and outer['status']=='PASS_INDEPENDENT_ORIGINAL_SGD112_AND_LIFECYCLE52_ONLY','complete original same-run outer identity/status')
    need(outer['limits']==observed and outer['process']==child and outer['all_watched_inputs_unchanged'] is True,'entire observed outer metadata equality')
    need(observed['aggregate_memory_max_bytes']==4294967296 and observed['runtime_max_seconds']==900 and observed['nice']==19
         and observed['service_CPU_quota'] is None and all(r['quota']=='max'for r in observed['ancestor_CPU_limits']),'original observed memory/wall/nice/no service or ancestor CPU quota')
    need(child['exit_code']==0 and child['stdout_EOF'] is child['stderr_EOF'] is True and child['child_reaped'] is True
         and child['all_child_processes_terminated'] is True and child['child_cgroups']==[],'actual full EOF and entire cgroup termination')
    need(child['cgroup_members_after_child_exit']==observed['properties']['ExecMainPID']+'\n','only original supervisor remained')
    for stream in ('stdout','stderr'):
        raw=a.raw('sgd-lifecycle/child.'+stream);need(pin(raw)==row_pin(child[stream]),'whole original stage stream')
        if stream=='stderr':need(not raw,'empty actual stage stderr')
    lines=[parse(x)for x in a.raw('sgd-lifecycle/child.stdout').splitlines()]
    need(len(lines)==5,'four group completion rows plus terminal summary')
    for row,group in zip(lines[:-1],result['groups']):need(row=={k:group.get(k)for k in('kind','role','status','passed','total','native_processes','error')},'whole original outer group stdout')
    terminal=dict(status=result['status'],report=dict(path=HIST_RESULT+'REPORT.json',**pin(a.raw('sgd-lifecycle/result/REPORT.json'))),
                  named_passed=112,lifecycle_passed=52,actual_native_processes=164,error=None)
    need(lines[-1]==terminal,'complete stage final output matches report exact bytes')
    need(result['original_resources']==dict(qualifier_seconds=900,group_seconds=600,native_session_seconds=120,child_cleanup_seconds=10,
         new_cpu_limit=None,new_memory_limit=None,new_outer_timeout=None),'unchanged original algorithm resources')
    need(result['ci_outer_policy']==dict(timeout_seconds=900,memory_max_bytes=4294967296,nice=19,cpu_quota=None),'explicit independent CI policy')
    return dict(observed_limits=pin(a.raw('sgd-lifecycle/OBSERVED_LIMITS.json')),actual_child=pin(a.raw('sgd-lifecycle/CHILD.json')),
       original_900_600_120_10_preserved=True,actual_4GiB_nice19_noquota=True,complete_EOF_and_termination=True,
       historical_observations_not_live_cgroup_measurement=True)


def owner_flow_checks(a, page, custody, result):
    rows=[]; statuses=collections.Counter(); owner_counts=collections.Counter(); pids=[]
    for group in result['groups']:
        name=group['kind']+'-'+group['role'];directory=a.result/name
        original=parse(whole(directory/('REPORT.json' if group['kind']=='named' else 'report.json')))
        for case_row in original['cases']:
            case=case_row['case'];trace=directory/case['name'];streams=page.frames(trace,custody['native'])
            terminal=parse(whole(trace/'transport.json'));pids.append(terminal['pid'])
            records=[];refusals=[]
            for frame,(request,response) in enumerate(zip(streams['request']['bodies'],streams['response']['bodies']),1):
                _,count,_,_=struct.unpack_from('<8s3Q',request)
                commands=[struct.unpack_from('<8Q',request,32+i*64)for i in range(count)]
                _,_,r_count,status=struct.unpack_from('<8s3Q',response);statuses[str(status)]+=1
                if status:
                    refusals.append(dict(frame=frame,status=status,commands=[list(x)for x in commands],response=pin(response)))
                    continue
                at=32
                for command in commands:
                    opcode,error,value,length=struct.unpack_from('<4Q',response,at);at+=32
                    payload=response[at:at+length];at+=length
                    if opcode in (42,43,44,45,51,53,91,96):owner_counts[str(opcode)]+=1
                    records.append(dict(frame=frame,command=list(command),opcode=opcode,value=value,payload=payload))
            audits=[r for r in records if r['opcode']==53]
            need(len(audits)==1 and audits[0]['value']==1 and not audits[0]['payload'],'one original full native obligation audit succeeds in each session')
            row=dict(kind=group['kind'],role=group['role'],case=case,frames=streams['frame_count'],pid=terminal['pid'],
                     native_owner_audit_frame=audits[0]['frame'],recorded_refusals=refusals)
            observation=case_row['observation']
            if group['kind']=='lifecycle' and 'initial_storage' in observation:
                storage=[r for r in records if r['opcode']==51]
                weak=[r for r in records if r['opcode']==42]
                locks=[r for r in records if r['opcode']==43]
                releases=[r for r in records if r['opcode']==44]
                strong=[r for r in records if r['opcode']==45]
                need(len(storage)==2 and len(weak)==len(releases)==1,'complete initial/final eight-word Storage and single WeakHold lifecycle')
                words=[]
                for r in storage:
                    need(r['value']==r['command'][1] and len(r['payload'])==64,'all eight actual native Storage words')
                    words.append(list(struct.unpack('<8Q',r['payload'])))
                need(words==[observation['initial_storage'],observation['final_storage']],'entire recorded Storage observations equal actual response bytes')
                need(words[-1][5]==0 and words[-1][7]==1 and observation['storage_expired'] is True,'zero strong obligations and released native payload')
                handle=weak[0]['value'];need(handle!=0 and not weak[0]['payload'],'actual nonzero native WeakHold')
                need(all(r['command'][1]==handle and r['value']!=0 and not r['payload']for r in locks),'all successful WeakHold locks return actual nonzero StrongHolds')
                need(len(locks)==len(strong)==(2 if case['kind']=='step_retained' else 1),'all temporary StrongHolds have exactly one matching release')
                need(all(r['command'][1]==l['value'] and r['value']==1 and not r['payload']for l,r in zip(locks,strong)),'exact returned StrongHold identities are released')
                need(releases[0]['command'][1]==handle and releases[0]['value']==1 and not releases[0]['payload'],'exact original WeakHold released once')
                expired=[r for r in refusals if r['status']==6]
                need(len(expired)==1 and len(expired[0]['commands'])==1 and expired[0]['commands'][0][:2]==[43,handle], 'exact failed weak lock after payload expiry')
                need(storage[-1]['frame']<expired[0]['frame']<releases[0]['frame'],'native metadata/expired weak lock/final weak release order')
                row.update(initial_storage=words[0],final_storage=words[1],weak_handle=handle,
                           successful_weak_locks=len(locks),full_storage_words_verified=16,
                           expired_weak_lock=expired[0]['frame'],weak_release=releases[0]['frame'])
                if case['kind']=='native_failure':
                    failures=[r for r in refusals if r['status']==1]
                    need(len(failures)==1 and len(failures[0]['commands'])==2,'one complete atomic rejected two-parameter update')
                    first,last=failures[0]['commands'];need(first[0]==last[0] and first[0]in(9,60130,61130),'original update opcode pair')
                    need(last[1 if last[0]==9 else 2]==0 and observation['native_failure_status']==1,'actual second invalid handle and original status one')
                    need(observation['parameter_values']==[[2.0,3.0],[4.0,5.0]],'both parameter values preserved on actual atomic refusal')
                    row['atomic_refusal_preserves_both_parameter_values']=True
                    row['version_rollback_checked_by_unchanged_original_exercise_in_transcript_replay']=True
            expected_statuses={6} if 'initial_storage'in observation else set()
            if case.get('kind')=='native_failure':expected_statuses.add(1)
            need({r['status']for r in refusals}==expected_statuses,'all actual native refusals are exactly the intended original controls')
            rows.append(row)
    need(len(rows)==len(set(pids))==164,'164 distinct actually recorded native processes')
    need(statuses=={'0':9564,'6':28,'1':4},'all9596 actual response statuses independently decoded')
    need(sum('initial_storage'in r for r in rows)==28 and owner_counts['51']==56 and owner_counts['53']==164,'complete original Owner lifecycle and obligation populations')
    return dict(rows=rows,response_statuses=dict(statuses),successful_owner_operations=dict(owner_counts),
                distinct_recorded_native_pids=164,storage_metadata_records=56,storage_words=448,
                expired_weak_refusals=28,atomic_native_failure_controls=4,all164_owner_audits=True)


def audit(archive, extracted, output, guard_counts=None):
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,'run unoptimized isolated Python -I -S -B')
    need(pin(whole(archive))==ZIP_PIN,'exact authorized full artifact ZIP')
    before=ver(archive.stat());a=Audit(archive,extracted);start=time.monotonic()
    need(not output.exists(),'fresh independent report only')
    controller=a.raw('sgd-lifecycle/result/CONTROLLER.py');need(pin(controller)==CONTROLLER_PIN,'exact actual original controller full bytes')
    fixed=literal(controller,'FIXED')
    originals={}
    for name,expected in fixed['original_files'].items():
        member='sgd-lifecycle/result/ORIGINAL_SGD_RUN.py'if name=='tests/integrated_sgd_names_r54_v1/run.py'else'sgd-lifecycle/result/original-repository/'+name
        originals[name]=a.raw(member);need(pin(originals[name])==expected,'each complete original fixed source: '+name)
    need(len(originals)==21,'all21 original frozen inputs')
    worker=a.raw('sgd-lifecycle/result/original-repository/tests/integrated_sgd_names_r54_v1/run.py')
    need(pin(worker)==fixed['worker'],'complete actual derived worker')
    inv=a.raw('sgd-lifecycle/result/SGD_RUN_WHOLE_INVERSE.json');need(pin(inv)==fixed['inverse'],'complete original worker inverse')
    result=a.data('sgd-lifecycle/result/REPORT.json');outer=a.data('sgd-lifecycle/REPORT.json')
    custody=a.data('sgd-lifecycle/result/CUSTODY.json');endpoint=a.data('sgd-lifecycle/result/ENDPOINT_REQUEST.json')
    need(result['error'] is None and result['all_inputs_unchanged'] is True and result['native_execution'] is True
         and result['named_passed']==112 and result['lifecycle_passed']==52 and result['actual_native_processes']==164
         and result['native_frame_pairs']==9596,'complete original recorded success population')
    need([(g['kind'],g['role'],g['total'])for g in result['groups']]==[('named','client14',56),('named','canonical-client14',56),('lifecycle','client14',26),('lifecycle','canonical-client14',26)],'all four original groups')
    Controller,page,readbacks=original_readbacks(a,controller,fixed,custody,result)
    worker_relation=Controller.whole_inverse(parse(inv),originals['tests/integrated_sgd_names_r54_v1/run.py'],worker)
    need(worker_relation==result['whole_worker_relation'],'all four original source transformations exactly reproduced')
    outputs=inspect_outputs(a,result,custody,endpoint,outer)
    resources=resource_checks(a,outer,result)
    replay=Replay.replay_all(a.result,page)
    need(replay['status']=='PASS_TRANSCRIPT_REPLAY' and replay['sessions']==164 and replay['frames']==9596,'full original case/client/allframe semantic replay')
    owner_flow=owner_flow_checks(a,page,custody,result)
    negatives=negative_controls(a,page,Controller,fixed,custody)
    for value in (result,outer):
        need(value['full_pytorch_rewrite_complete'] is False,'no complete rewrite qualification')
    need(result['full_SOURCE_admission'] is result['original32_qualification'] is None and result['original276_qualification'] is False
         and result['full_optimizer_contract_qualified'] is False,'original limited qualification scope preserved')
    a.final_readback();need(ver(archive.stat())==before and pin(whole(archive))==ZIP_PIN,'full ZIP and all used bytes unchanged after audit')
    unresolved={r['input']['path']:r for r in a.archive_aliases}
    report=dict(schema='heptatorch.sgd164.independent-complete-archive-audit.v2',status='PASS_COMPLETE_SGD164_ARCHIVE_AND_TRANSCRIPT_AUDIT',
       run_id=52870759385,artifact_id=18291037669,head=HEAD,archive=ZIP_PIN,archive_members=11787,archive_all_member_bytes=415101391,
       complete_original_sources={k:pin(v)for k,v in originals.items()},original_controller=CONTROLLER_PIN,
       whole_original_worker_relation=worker_relation,original_readbacks=readbacks,original_outputs=outputs,resources=resources,
       full_client_transcript_replay=replay,complete_owner_flow=owner_flow,negative_controls=negatives,
       read_members=a.reads,explicit_historical_archive_locators=a.locators,declared_inputs_not_embedded=list(unresolved.values()),supplemental_fixed_git_controls=list(a.supplemental_used.values()),
       native_execution=False,new_numerical_qualification=None,new_machine_qualification=None,full_SOURCE_admission=None,original32_qualification=None,
       historical_versions_preserved_without_relabeling=True,audit_guard=dict(guard_counts or {}),elapsed_seconds=time.monotonic()-start)
    need(not unresolved and len(a.locators)==1692, 'all1692 original watched-input byte witnesses resolved without historical path relabeling')
    output.write_bytes(enc(report));return report

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--archive',type=Path,required=True);p.add_argument('--extracted',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    observed={'process_attempts':0,'network_attempts':0,'archived_write_attempts':0}
    root=args.extracted.resolve()
    def guard(event,values):
        if event.startswith(('subprocess.','os.exec','os.spawn','os.fork')):
            observed['process_attempts']+=1;raise AssertionError('audit forbids any native/subprocess execution')
        if event.startswith(('socket.connect','socket.bind','socket.getaddrinfo')):
            observed['network_attempts']+=1;raise AssertionError('audit forbids network')
        if event=='open':
            path,mode,flags=values
            write=(isinstance(flags,int)and flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))or(isinstance(mode,str)and any(c in mode for c in 'wax+'))
            if write and isinstance(path,(str,bytes,os.PathLike)):
                target=Path(path).resolve()
                if target==root or root in target.parents or target==args.archive.resolve():
                    observed['archived_write_attempts']+=1;raise AssertionError('archive inputs are strictly read-only')
    sys.addaudithook(guard)
    try:
        result=audit(args.archive,args.extracted,args.output,observed)
        print(json.dumps(dict(status=result['status'],sessions=result['full_client_transcript_replay']['sessions'],frames=result['full_client_transcript_replay']['frames'],
              negative_controls=len(result['negative_controls']),read_members=len(result['read_members']),unembedded_declared_inputs=len(result['declared_inputs_not_embedded']),audit_guard=observed,report=pin(whole(args.output))),sort_keys=True))
    except BaseException as error:
        import traceback
        failure=dict(status='FAIL_INDEPENDENT_AUDIT',error=dict(type=type(error).__name__,message=str(error)),traceback=traceback.format_exc(),audit_guard=observed,native_execution=False)
        failed=args.output.with_name(args.output.stem+'.failure.json');failed.write_bytes(enc(failure));print(json.dumps(failure,sort_keys=True));raise
