#!/usr/bin/env python3
"""Enter the complete original public192 source reader and verify its exit."""
import argparse
import ast
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import types

ORIGINAL_READER = 'cc2c2c98aed713a14fd3c0a1b907d94a996475a2ccec49a5bba849f6262e88d6'
READER = 'tests/current_runtime_public_f64_logical192.py'
FILES = {
    'cases.py': 'e689699b519e57eec44edac5d4c319d3ea718a3777056d1514d1f0e43a08bef3',
    'common.py': '29d25567c08e309c25d96d56f4476e3842ceda164c9647eb5c9397a04fad181a',
    'native.py': 'cc48760e9dad13dfdd834dca5086bc5fb96803dc29914d43b20f29cfb239320e',
    'qualify.py': '98b150d9295451c3be9ff4209d9f42350430e46ec0c3cd42ab3e84eab91b84f2',
    'reference.py': '2531920b4b13c991b33a3608ea2c168b184e4e7d6891b870ae874e95b1c9e296',
    'run.py': 'a155cea27556e7c8647835f11641b4732557dd882d3ec024820a06cd96aeab5f',
    'derive736.py': '62051d7c5778bd7cbbb2b1d45e194e72fd5c3faf47acb984e76da7ebf5bf71b3',
    'run736.py': 'b3af0484128e6b33e295c414e972236405fc9038c15e6705d377c0f37685fb54',
    'qualify736.py': '347550d93205e72ee6e33435b6ec8b2b5b83172ca82febf4c6b1520b51846ed9',
}
NAMES = ('cases', 'common', 'native', 'derive736', 'run736', '_current_public_f64_qualification')
MODULE_FILES = ('cases.py','common.py','native.py','derive736.py','run736.py','qualify736.py')

def need(value, message):
    if not value: raise ValueError('public192 context: '+message)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def pin(raw): return dict(bytes=len(raw),sha256=sha(raw))
def definition(raw,name):
    nodes = [n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name == name]
    need(len(nodes) == 1,'one whole original definition: '+name)
    n = nodes[0]; start = min([n.lineno]+[x.lineno for x in n.decorator_list])
    return b''.join(raw.splitlines(keepends=True)[start-1:n.end_lineno])

def entered_body(original):
    """The two explicit existing dependency recipe edits; no new predicates."""
    replacements = [
        ("    wrapper_source = {name: inputs.bind(here / name, expected)\n                      for name, expected in WRAPPER_FILES.items()}\n",
         "    wrapper_source = {}\n"
         "    for name, expected in WRAPPER_FILES.items():\n"
         "        actual = inputs.bind(here / name)\n"
         "        historical, inverse = current_admission.restore_observer('tests/public_f64_logical/' + name, actual, inputs.bind)\n"
         "        require(sha(historical) == expected, 'every original wrapper byte is retained: ' + name)\n"
         "        wrapper_source[name] = actual\n"),
        ("        generated, _ = modules['derive736'].derive(original_source, wrapper_source['derive736.py'])\n",
         "        generated, derivation = modules['derive736'].derive(original_source, wrapper_source['derive736.py'])\n"
         "        for path, identity in derivation['source_admission_inputs'].items():\n"
         "            data = inputs.bind(Path(path), identity['sha256'])\n"
         "            require(identity == dict(bytes=len(data), sha256=sha(data), mode=stat.S_IMODE(Path(path).stat().st_mode)),\n"
         "                    'complete physical current-wrapper derivation input')\n"),
    ]
    current = original
    for before,after in replacements:
        a,b = before.encode(),after.encode()
        need(current.count(a) == 1 and b not in current,'one explicit original dependency recipe site')
        current = current.replace(a,b,1)
    reverse = current
    for before,after in reversed(replacements):
        a,b = before.encode(),after.encode()
        need(reverse.count(b) == 1,'one whole inverse dependency recipe site')
        reverse = reverse.replace(b,a,1)
    need(reverse == original,'whole original frozen_reader inverse')
    return current,replacements

class Inputs:
    def __init__(self): self.records = {}; self.physical = {}
    def bind(self,path,expected=None):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path,'canonical nonsymlink physical source')
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,'one ordinary source')
        raw = path.read_bytes(); after = path.lstat()
        fields = ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')
        actual = {k:getattr(after,k) for k in fields}
        need(all(getattr(before,k) == actual[k] for k in fields),'whole input unchanged through EOF')
        row = dict(**pin(raw),mode=stat.S_IMODE(after.st_mode))
        need(expected is None or row['sha256'] == expected,'whole pinned source: '+str(path))
        need(self.records.setdefault(str(path),row) == row and self.physical.setdefault(str(path),actual) == actual,
             'every previously bound source unchanged')
        return raw
    def recheck(self):
        for name,row in list(self.records.items()): self.bind(name,row['sha256'])

class TrackingInputs:
    def __init__(self,original): self.original = original; self.calls = []
    def bind(self,path,expected=None):
        path = Path(path).absolute(); raw = self.original.bind(path,expected)
        self.calls.append(dict(path=str(path),expected_sha256=expected,**pin(raw)))
        return raw
    def __getattr__(self,name): return getattr(self.original,name)


class HistoricalReaderInputs:
    """A historical byte view for the original six-source derivation only.

    Every call first binds the complete actual physical file with its actual
    SHA. A fixed original-source expectation then consumes the complete source
    inverse and returns its historical bytes. Module loading and the audit
    hook continue to read and compile actual physical bytes through TrackingInputs.
    """
    def __init__(self, track, repository, actual_sources, original_sources, restore):
        self.track = track
        self.repository = repository
        self.actual_sources = actual_sources
        self.original_sources = original_sources
        self.restore = restore
        self.calls = []
        names = ('cases.py', 'common.py', 'native.py', 'qualify.py', 'reference.py', 'run.py')
        self.paths = {str(repository / 'tests/public_f64_logical' / name): name for name in names}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        name = self.paths.get(str(path))
        if name is None or expected is None or expected != FILES[name]:
            return self.track.bind(path, expected)
        actual = self.track.bind(path, sha(self.actual_sources[name]))
        need(actual == self.actual_sources[name], 'the entire actual reader remains physically unchanged')
        relative = 'tests/public_f64_logical/' + name
        historical = self.restore(relative, actual, expected)
        need(historical == self.original_sources[name] and sha(historical) == expected,
             'every byte of the fixed historical reader is recovered')
        self.calls.append(dict(path=str(path), relative=relative,
            actual_physical_input=pin(actual), requested_original_sha256=expected,
            returned_historical_source=pin(historical),
            whole_source_inverse_required=actual != historical,
            only_original_source_derivation_uses_this_view=True))
        return historical

    def __getattr__(self, name):
        return getattr(self.track, name)

@contextmanager
def source_only(repository,inputs):
    """Observe real repository module execution; refuse native and Torch work."""
    state = dict(active=True,executed={},refused=[])
    def audit(event,args):
        if not state['active']: return
        forbidden = event in {'subprocess.Popen','os.system','os.exec','os.fork','os.forkpty',
            'os.posix_spawn','os.posix_spawnp','pty.spawn','ctypes.dlopen'}
        forbidden = forbidden or (event == 'import' and args and isinstance(args[0],str)
            and (args[0] == 'torch' or args[0].startswith('torch.')))
        if forbidden:
            state['refused'].append(event)
            raise RuntimeError('source-only public192 reader refuses '+event)
        if event == 'exec' and args and isinstance(args[0],types.CodeType):
            code = args[0]; path = Path(code.co_filename)
            if path.is_absolute() and path.is_relative_to(repository):
                raw = inputs.bind(path)
                need(compile(raw,str(path),'exec',dont_inherit=True,optimize=0) == code,
                     'the actual executed module code equals its entire physical source')
                state['executed'][str(path)] = pin(raw)
    sys.addaudithook(audit)
    try:
        need(not any(n == 'torch' or n.startswith('torch.') for n in sys.modules),'no preloaded Torch')
        yield state
        need(not state['refused'],'no native or Torch execution was attempted')
    finally:
        state['active'] = False

def verify(repository,inputs,restore_observer=None):
    """Consume canonical or fully source-inverted successor reader on real files.

    restore_observer uses the existing API (relative, actual_bytes, bind).
    It must return the complete original bytes and its existing inverse proof.
    """
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         'assertion-enabled real Python -I -S -B')
    repository = Path(repository).absolute()
    need(repository.resolve(strict=True) == repository,'canonical actual source checkout')
    inputs.bind(Path(__file__).resolve())
    track = TrackingInputs(inputs); path = repository/READER; current = track.bind(path)
    restoration = {}
    def restore(relative,raw,expected):
        if sha(raw) == expected: return raw
        need(callable(restore_observer),'changed reader requires the complete original source inverse')
        original,proof = restore_observer(relative,raw,track.bind)
        need(type(original) is bytes and sha(original) == expected,'complete restored original SHA')
        need(type(proof) is dict and proof.get('whole_file_inverse_exact') is True
             and proof.get('derived_sha256') == sha(raw) and proof.get('original_sha256') == expected
             and proof.get('native_execution_performed') is False
             and proof.get('historical_PASS_transferred') is False,
             'complete actual-to-historical source inverse and explicit nonqualification')
        restoration[relative] = dict(actual=pin(raw),original=pin(original),proof=proof)
        return original
    original = restore(READER,current,ORIGINAL_READER)
    old_body = definition(original,'frozen_reader'); actual_body = definition(current,'frozen_reader')
    successor,edits = entered_body(old_body)
    need(actual_body in (old_body,successor),'complete original context body or the two existing dependency edits')
    for name in ('require','sha'):
        need(definition(current,name) == definition(original,name),'unchanged whole original '+name)
    here = repository/'tests/public_f64_logical'; original_sources = {}; actual_sources = {}
    for name,expected in FILES.items():
        relative = 'tests/public_f64_logical/'+name; raw = track.bind(repository/relative)
        original_sources[name] = restore(relative,raw,expected); actual_sources[name] = raw
    absent = object(); previous = {n:sys.modules.get(n,absent) for n in NAMES}
    old_path = sys.path[:]; old_bytecode = sys.dont_write_bytecode
    execution = None; context_entered = context_exited = False
    try:
        with source_only(repository,track) as execution:
            observer = types.ModuleType('explicit_public192_context_consumer')
            observer.__file__ = str(path)
            exec(compile(current,str(path),'exec',dont_inherit=True,optimize=0),observer.__dict__)
            need({**observer.READER_FILES,**observer.WRAPPER_FILES} == FILES
                 and set(observer.READER_FILES).isdisjoint(observer.WRAPPER_FILES)
                 and len(observer.READER_FILES) == 6 and len(observer.WRAPPER_FILES) == 3,
                 'all original six readers and three wrappers remain explicit')
            before_enter = len(track.calls)
            reader_inputs = HistoricalReaderInputs(track,repository,actual_sources,original_sources,restore)
            with observer.frozen_reader(repository,reader_inputs) as qualifier:
                context_entered = True
                entered_calls = track.calls[before_enter:]
                need({str(here/n) for n in FILES} <= {r['path'] for r in entered_calls},
                     'the entered context actually bound all nine whole source files')
                need(qualifier is sys.modules[NAMES[-1]]
                     and qualifier.run is sys.modules['run736'],'actual yielded qualifier and exact loaded runner')
                for name,file in zip(NAMES,MODULE_FILES):
                    mod = sys.modules[name]
                    need(Path(mod.__file__).resolve(strict=True) == here/file
                         and str(here/file) in execution['executed'],
                         'each actual original module executed from its fully read source')
                need(qualifier.ROOT == repository and qualifier.run.ROOT == repository,'actual physical source roots')
                generated,derivation = sys.modules['derive736'].derive(
                    {n:original_sources[n] for n in observer.READER_FILES},actual_sources['derive736.py'])
                need(set(generated) == {'run736.py','qualify736.py'}
                     and all(generated[n] == actual_sources[n] for n in generated),
                     'independent complete derive736 outputs equal both actual wrappers')
                # Successor derivations bind every original and current dependency.
                dependency_rows = derivation.get('source_admission_inputs',{})
                for name,row in dependency_rows.items():
                    raw = track.bind(Path(name),row['sha256'])
                    need(dict(**pin(raw),mode=stat.S_IMODE(Path(name).stat().st_mode)) == row,
                         'whole original source-derivation dependency identity')
                derived_proof = derivation
            context_exited = True
            need(sys.path == old_path and sys.dont_write_bytecode == old_bytecode,
                 'original context restored complete search path and bytecode setting')
            need(all(sys.modules.get(n,absent) is previous[n] for n in NAMES),
                 'original context restored all six previous module objects')
            for name,raw in actual_sources.items():
                need(track.bind(here/name) == raw,'all nine complete sources unchanged after context exit')
            need(track.bind(path) == current,'whole context producer unchanged after exit')
        result = dict(schema='heptatorch.public192.complete-entered-source-context.v1',
            status='PASS_ENTERED_COMPLETE_ORIGINAL_PUBLIC192_SOURCE_CONTEXT_ONLY',
            original_reader_sha256=ORIGINAL_READER,actual_reader=pin(current),
            original_context_entered=context_entered,original_context_exited=context_exited,
            nine_complete_sources={n:dict(actual=pin(actual_sources[n]),original=pin(original_sources[n])) for n in FILES},
            source_inverse_proofs=restoration,
            entered_historical_reader_input_calls=reader_inputs.calls,
            actual_modules_still_loaded_from_complete_physical_sources=True,
            historical_views_used_only_for_original_six_source_derivations=True,
            context_body_relation='whole_original' if actual_body == old_body else 'two_existing_dependency_recipe_edits',
            context_body_original_sha256=sha(old_body),context_body_actual_sha256=sha(actual_body),
            original_context_assertions_executed=True,derivation=derived_proof,
            generated_complete_wrappers={n:pin(v) for n,v in generated.items()},
            actual_repo_module_executions=execution['executed'],complete_input_reads=track.calls,
            all_six_original_module_bindings_restored=True,complete_sys_path_restored=True,
            bytecode_setting_restored=True,all_nine_sources_unchanged=True,
            original_source_gate_count=33,original_source_gate_replaced=False,
            numerical_cases_qualified=0,native_executed=False,Torch_executed=False,
            full_original35_qualified=False,full_pytorch_rewrite_complete=False)
        return result
    finally:
        # Preserve caller state even if a corrupted input causes entry to fail.
        sys.path[:] = old_path; sys.dont_write_bytecode = old_bytecode
        for name,value in previous.items():
            if value is absent: sys.modules.pop(name,None)
            else: sys.modules[name] = value

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repository',type=Path,required=True); p.add_argument('--output',type=Path,required=True)
    a = p.parse_args(); need(not a.output.exists(),'new source-only report')
    inputs = Inputs(); result = verify(a.repository,inputs); inputs.recheck()
    result['inputs'] = inputs.records; result['all_inputs_unchanged'] = True
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('x') as stream:
        json.dump(result,stream,sort_keys=True,indent=2,allow_nan=False); stream.write('\n')
    print(json.dumps({k:result[k] for k in ('status','original_context_entered','original_context_exited',
        'numerical_cases_qualified','native_executed','Torch_executed')},sort_keys=True))
if __name__ == '__main__': main()
