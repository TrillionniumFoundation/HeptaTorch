#!/usr/bin/env python3
"""Read-only deterministic transcript replay; this never executes the native image.

Every client module and original case body is loaded unchanged. Only OS transport
methods of NativeSession are replaced: init/write/read/event/close/abort. The
original exchange/request/command/response decoder, graph-owner synchronization,
SGD implementation and semantic case assertions remain their actual bytes.
The replacement must consume every original request and response byte in order.
"""
import ast
import copy
import gc
import hashlib
import importlib
import json
import pathlib
import struct
import sys
import threading
import types

Path = pathlib.Path

def need(v, m):
    if not v:
        raise AssertionError(m)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def functions(path, names, extra=None):
    raw = path.read_bytes()
    tree = ast.parse(raw)
    selected = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name in names]
    need({n.name for n in selected} == set(names), 'complete selected original function set')
    ns = dict(__name__='_original_sgd_replay_functions', __file__=str(path),
              struct=struct, hashlib=hashlib, json=json, Path=Path, copy=copy)
    if extra:
        ns.update(extra)
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), 'exec', dont_inherit=True, optimize=0), ns)
    return types.SimpleNamespace(**ns)

def replay_all(result_root, page, roles=('client14', 'canonical-client14'), kinds=('named', 'lifecycle'), limit=None):
    result_root = Path(result_root)
    original = result_root / 'original-repository'
    custody = json.loads((result_root / 'CUSTODY.json').read_bytes())
    expected = json.loads((original / 'tests/integrated_sgd_names_r54_v1/EXPECTED.json').read_bytes())
    expected_named = {r['case']['name']: r['observation'] for r in expected['cases']}
    cases = functions(original / 'tests/integrated_sgd_names_r54_v1/cases.py', ['exercise'])
    life = functions(original / 'tests/python_sgd_lifecycle_r52_v1/run.py',
                     ['need', 'weak_alive', 'storage_words', 'make_assignment', 'exercise_closure', 'exercise_lifetime'])
    outcomes = []
    client_integrity = []
    runtime_modules_before = {k: v for k, v in sys.modules.items() if k == 'heptatorch' or k.startswith('heptatorch.')}
    need(not runtime_modules_before, 'fresh replay process has no preloaded heptatorch client')
    original_syspath = list(sys.path)
    try:
        for role in roles:
            gc.collect()
            for name in list(sys.modules):
                if name == 'heptatorch' or name.startswith('heptatorch.'):
                    del sys.modules[name]
            client = result_root / 'candidate110' / role
            local_sources = {}
            for name, p in custody['files'].items():
                if name.startswith(role + '/'):
                    local = result_root / 'candidate110' / name
                    raw = local.read_bytes()
                    need(pin(raw) == p, 'all exact original client bytes before replay: ' + name)
                    local_sources[name] = raw
            need(len(local_sources) == 14, 'all fourteen exact selected client modules')
            sys.path[:] = [str(client)] + original_syspath
            importlib.invalidate_caches()
            ht = importlib.import_module('heptatorch')
            nm = importlib.import_module('heptatorch._native')
            tm = importlib.import_module('heptatorch._tensor')
            need(Path(ht.__file__).resolve() == client / 'heptatorch/__init__.py', 'actual imported archived client')
            Native = nm.NativeSession
            preserved = {n: getattr(Native, n) for n in ('exchange', 'request', 'command')}
            preserved_parser = nm._parse_response
            preserved_graph = {n: getattr(tm._OwnedGraphNativeSession, n) for n in ('exchange', 'request', '_observed', '_graph_probe', 'close', '__exit__')}
            active = {}
            def transport_init(self, binary, *, timeout=120, expected_sha256=None, trace_directory=None):
                need(float(timeout) == 120, 'original 120 second per-session declared timeout')
                need(expected_sha256 == custody['native']['sha256'], 'unchanged native identity declared by original caller')
                need(trace_directory == active['trace'], 'explicit selected archive transcript')
                self.binary = Path(binary)
                self.identity = dict(custody['native'])
                self._timeout = float(timeout)
                self._lock = threading.RLock()
                self._closed = False
                self._stderr_open = False
                self._stderr = bytearray()
                self._attempted = self._completed = 0
                self.cleanup_errors = []
                self._trace = None
                self._trace_files = {}
                self._replay_index = 0
                self._replay_cursor = 0
                self._replay_pending = b''
                self._replay_events = active['events']
                self._replay_streams = active['streams']
                self._replay_closed_clean = False
                self._replay_error = None
                active['session'] = self
            def transport_write(self, raw, deadline):
                i = self._replay_index
                need(i < len(self._replay_events), 'no extra generated frame after archived EOF')
                need(self._replay_cursor == len(self._replay_pending), 'previous complete response consumed')
                body = self._replay_streams['request']['bodies'][i]
                expected_raw = b'HTOWNR01' + struct.pack('<Q', len(body)) + body
                need(raw == expected_raw, 'exact generated request byte equality at frame %d: actual=%s expected=%s' % (i + 1, pin(raw), pin(expected_raw)))
                response = self._replay_streams['response']['bodies'][i]
                self._replay_pending = b'HTOWNS01' + struct.pack('<Q', len(response)) + response
                self._replay_cursor = 0
            def transport_read(self, size, deadline):
                at = self._replay_cursor
                value = self._replay_pending[at:at + size]
                need(len(value) == size, 'no invented response bytes or early replay EOF')
                self._replay_cursor += size
                return value
            def transport_event(self, event):
                i = self._replay_index
                need(i < len(self._replay_events) and event == self._replay_events[i], 'entire original frame event and status equality')
                need(self._replay_cursor == len(self._replay_pending), 'complete raw response consumed by original decoder')
                self._replay_index += 1
            def transport_close(self):
                if self._closed:
                    return
                need(self._replay_index == self._attempted == self._completed == len(self._replay_events), 'all original frames consumed without replay retry or omission')
                need(self._replay_cursor == len(self._replay_pending), 'complete response byte extent at replay close')
                self._replay_closed_clean = True
                self._closed = True
            def transport_abort(self):
                self._closed = True
                self._replay_error = 'replay aborted; no subprocess was started'
            patches = dict(__init__=transport_init, _write=transport_write, _read=transport_read,
                           _event=transport_event, close=transport_close, _abort=transport_abort)
            originals = {n: getattr(Native, n) for n in patches}
            for n, f in patches.items():
                setattr(Native, n, f)
            try:
                for kind in kinds:
                    directory = result_root / (kind + '-' + role)
                    report = json.loads((directory / ('REPORT.json' if kind == 'named' else 'report.json')).read_bytes())
                    for original_row in report['cases'][:limit]:
                        case = original_row['case']
                        trace = directory / case['name']
                        streams = page.frames(trace, custody['native'])
                        events = [json.loads(x) for x in (trace / 'frames.jsonl').read_bytes().splitlines()]
                        active.clear()
                        active.update(trace=trace, streams=streams, events=events)
                        actual = {}
                        try:
                            with ht.TensorSession(Path('ARCHIVED_NATIVE_NOT_EXECUTED'), expected_sha256=custody['native']['sha256'],
                                                  trace_directory=trace, timeout=120) as session:
                                if kind == 'named':
                                    actual = cases.exercise(ht, ht.optim.SGD, session.tensor, case)
                                    need(actual == expected_named[case['name']], 'replayed original frozen complete named observation')
                                else:
                                    exercise = life.exercise_closure if case['kind'].startswith('closure_') else life.exercise_lifetime
                                    actual = exercise(ht, session, case, {})
                                need(actual == original_row['observation'], 'entire actual captured observation reproduced from original frame responses')
                                need(session.audit() is True, 'unchanged public native object audit decoded from original transcript')
                            captured = active['session']
                            need(captured._replay_closed_clean and captured._replay_error is None, 'clean complete transcript replay terminal')
                            outcomes.append(dict(kind=kind, role=role, case=case, status='PASS_TRANSCRIPT_REPLAY',
                              frames=captured._replay_index, requests=streams['request']['pin'], responses=streams['response']['pin'],
                              observation=actual, original_case=pin((directory / (case['name'] + '.json')).read_bytes()),
                              original_transport=pin((trace / 'transport.json').read_bytes()),
                              original_semantic_functions_and_client_unchanged=True, native_execution=False))
                        except BaseException as e:
                            import traceback
                            outcomes.append(dict(kind=kind, role=role, case=case, status='FAIL_TRANSCRIPT_REPLAY',
                              error=dict(type=type(e).__name__, message=str(e)), traceback=traceback.format_exc(),
                              observation=actual, completed=active.get('session')._replay_index if 'session' in active else None,
                              native_execution=False))
                            return dict(status='FAIL_TRANSCRIPT_REPLAY', rows=outcomes, clients=client_integrity,
                                        native_execution=False, new_native_qualification=None)
                        finally:
                            ht.set_grad_enabled(True)
                need(all(getattr(Native, n) is v for n, v in preserved.items()) and nm._parse_response is preserved_parser,
                     'complete original exchange/request/command and response parser preserved')
                need(all(getattr(tm._OwnedGraphNativeSession, n) is v for n, v in preserved_graph.items()),
                     'all original graph owner methods preserved')
                for name, before in local_sources.items():
                    need((result_root / 'candidate110' / name).read_bytes() == before, 'all client bytes unchanged after replay')
                client_integrity.append(dict(role=role, modules=14, all_bytes_unchanged=True,
                    original_exchange_request_command_parser=True, original_owner_sync=True,
                    transport_only_replacements=list(patches)))
            finally:
                for n, f in originals.items():
                    setattr(Native, n, f)
            gc.collect()
        return dict(status='PASS_TRANSCRIPT_REPLAY', rows=outcomes, clients=client_integrity,
                    sessions=len(outcomes), frames=sum(r['frames'] for r in outcomes),
                    native_execution=False, new_native_qualification=None)
    finally:
        sys.path[:] = original_syspath
        for name in list(sys.modules):
            if name == 'heptatorch' or name.startswith('heptatorch.'):
                del sys.modules[name]
