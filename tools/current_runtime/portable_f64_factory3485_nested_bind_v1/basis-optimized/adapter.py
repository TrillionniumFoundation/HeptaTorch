"""Declared complete-source adaptations for a separate isolated full-bind process."""
import hashlib
import importlib.util
import sys
import types
from pathlib import Path

def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

class Adapter:
    def __init__(self,pin_deriver,graphs):
        self.pin_deriver=pin_deriver;self.graphs=graphs
        self.custody_proofs=[];self.source_proofs=[]

    def custody(self,raw):
        result,proof=self.pin_deriver.derive(raw)
        self.custody_proofs.append(proof)
        return result,proof

    def source_reader(self,K,path,name):
        path=Path(path)
        raw,before=K.read(path)
        executed,proof=self.graphs.source(raw)
        spec=importlib.util.spec_from_file_location(name,path)
        module=importlib.util.module_from_spec(spec)
        sys.modules[name]=module
        filename=str(path)+':explicit-local-reference-releases-v1'
        exec(compile(executed,filename,'exec',dont_inherit=True,optimize=0),module.__dict__)
        K.need(K.same(K.read(path)[1],before),'whole loaded source unchanged')
        self.source_proofs.append(dict(original_input=before,derivation=proof,executed_source=pin(executed),
                                      logical_module_path_preserved_for_original_input_resolution=str(path),compile_filename=filename))
        return module

    def derive_binding(self,raw):
        candidate,graphs_proof=self.graphs.binding(raw)
        edits=[
            ('    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), K.__dict__)\n',
             '    executed_custody, custody_proof = _explicit_fixed_read_derivations.custody(raw)\n'
             '    exec(compile(executed_custody, str(path) + ":explicit-immutable-pin-reuse-v1", "exec", dont_inherit=True, optimize=0), K.__dict__)\n'),
            ('    S = K.load(p["successor_consumer"] / "source.py", "e891_complete_source_current_reader")\n',
             '    S = _explicit_fixed_read_derivations.source_reader(K, p["successor_consumer"] / "source.py", "e891_complete_source_current_reader")\n'),
        ]
        intermediate=candidate;rows=[]
        for before,after in edits:
            before,after=before.encode(),after.encode()
            need(candidate.count(before)==1,'unique explicit loader adaptation')
            n=candidate.index(before);rows.append(dict(offset_in_previous=n,before=before.decode(),after=after.decode()))
            candidate=candidate[:n]+after+candidate[n+len(before):]
        inverse=candidate
        for row in reversed(rows):
            n=row['offset_in_previous'];before=row['before'].encode();after=row['after'].encode()
            need(inverse[n:n+len(after)]==after,'whole current loader inverse span')
            inverse=inverse[:n]+before+inverse[n+len(after):]
        need(inverse==intermediate,'whole intermediate reader inverse')
        original,_=self.graphs.inverse(intermediate,raw,'binding')
        need(original==raw,'complete original reader inverse through both declared layers')
        old,new=self.graphs.source_functions(raw),self.graphs.source_functions(candidate)
        need(old.keys()==new.keys() and sorted(n for n in old if old[n]!=new[n])==['bind','custody'],
             'only declared full-bind and custody loader bodies differ')
        proof=dict(schema='heptatorch.noalias3485.explicit-optimized-bind-source.v1',
            status='PASS_DECLARED_FULL_READER_SOURCE_INVERSES_ONLY',basis=pin(raw),candidate=pin(candidate),
            whole_local_graph_derivation=graphs_proof,loader_edits=rows,
            whole_intermediate_source=pin(intermediate),complete_original_source_inverse=pin(original),
            changed_functions=['bind','custody'],
            unchanged_functions={n:pin(old[n]) for n in old if n not in ('bind','custody')},
            all_original_reader_predicates_retained=True,all_original_result_fields_retained=True,
            original_files_modified=False,audit_hooks_removed=False,physical_reads_skipped=False,
            complete_original_bind_body_executed=False,explicit_derived_bind_body_executed=False,
            compiler_executed=False,native_executed=False,Torch_executed=False)
        return candidate,proof

    def binding_module(self,raw,original_path):
        executed,proof=self.derive_binding(raw)
        module=types.ModuleType('explicit_noalias3485_optimized_full_binding')
        module.__file__=str(original_path)
        module.__dict__['_explicit_fixed_read_derivations']=self
        filename=str(original_path)+':explicit-complete-source-optimized-bind-v1'
        exec(compile(executed,filename,'exec',dont_inherit=True,optimize=0),module.__dict__)
        return module,executed,proof
