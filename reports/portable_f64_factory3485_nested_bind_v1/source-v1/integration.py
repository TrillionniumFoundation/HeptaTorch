"""Compose explicit optimized readers without changing any original module file."""
import importlib.util,sys
from pathlib import Path

def prepare(sources,here,args,A,P,G,read,parse,load,need,pin):
    D=load(sources['nested_derivation.py'],here/'nested_derivation.py','declared_nested_whole_source_deriver')
    N=load(sources['nested_context.py'],here/'nested_context.py','declared_nested_source_context')
    PP=load(sources['parent-pin/derive.py'],here/'parent-pin/derive.py','declared_parent6107_pin_reuse')
    J=load(sources['parser/derive.py'],here/'parser/derive.py','declared_line_preserving_join_parser')
    M=load(sources['parser/cache.py'],here/'parser/cache.py','declared_bounded_match_records')
    rules=parse(sources['nested-loader-rules.json'])
    raw,top_record=read(args.build/'build.json');top=parse(raw)
    need(top['consumer_package']==str(args.original_package) and top['source_package']==str(args.source_package),
         'actual original top reader roles')
    paths=N.role_paths(top)
    records={};bases={}
    for role,path in paths.items():
        name='parser/basis/join3470.py' if role=='join3470' else 'basis-nested/'+rules[role]['filename']
        basis=sources[name];actual,row=read(path,pin(basis))
        need(actual==basis,'every declared original loader whole byte stream')
        records[role]=row;bases[role]=basis
    context=N.Context(paths,rules,bases,D,G,PP,J,M.MatchCache())
    adapter=make_adapter(A,P,G,context)
    inputs=dict(original_top=top_record,original_source_roles=records)
    return adapter,context,inputs

def recheck(inputs,read,canonical,need):
    _,top=read(Path(inputs['original_top']['path']),inputs['original_top'])
    rows={}
    for role,row in inputs['original_source_roles'].items():
        _,rows[role]=read(Path(row['path']),row)
    after=dict(original_top=top,original_source_roles=rows)
    need(canonical(after)==canonical(inputs),'all original nested source identities and bytes unchanged')
    return after

def make_adapter(A,P,G,context):
    class NestedAdapter(A.Adapter):
        def source_reader(self,K,path,name):
            path=Path(path);raw,before=K.read(path)
            K.need(context.role(path)=='final-source','original complete E48 source reader role')
            spec=importlib.util.spec_from_file_location(name,path)
            module=importlib.util.module_from_spec(spec);sys.modules[name]=module
            context.execute(raw,path,module.__dict__,'final-source')
            K.need(K.same(K.read(path)[1],before),'whole loaded source unchanged')
            self.source_proofs.append(dict(original_input=before,derivation=context.proofs['final-source'],
                executed_source=A.pin(context.candidates['final-source']),
                logical_module_path_preserved_for_original_input_resolution=str(path),compile_filename=str(path)))
            return module
    return NestedAdapter(P,G)
