"""Compose explicit optimized readers without changing any original module file."""
import importlib.util,sys
from pathlib import Path

def prepare(sources,here,args,A,P,G,read,parse,load,need,pin):
    D=load(sources['nested_derivation.py'],here/'nested_derivation.py','declared_nested_whole_source_deriver')
    N=load(sources['nested_context.py'],here/'nested_context.py','declared_nested_source_context')
    PP=load(sources['parent-pin/derive.py'],here/'parent-pin/derive.py','declared_parent6107_pin_reuse')
    J=load(sources['parser/derive.py'],here/'parser/derive.py','declared_line_preserving_join_parser')
    M=load(sources['parser/cache.py'],here/'parser/cache.py','declared_bounded_match_records')
    C=load(sources['complete_context.py'],here/'complete_context.py','explicit_complete_loader_composition')
    DC=load(sources['dense/capability.py'],here/'dense/capability.py','fixed_dense_loader_capability')
    DD=load(sources['dense/derive.py'],here/'dense/derive.py','fixed_dense_loader_deriver')
    DP=load(sources['dense/dense-cache/derive.py'],here/'dense/dense-cache/derive.py','fixed_dense_parser_deriver')
    DM=load(sources['dense/dense-cache/cache.py'],here/'dense/dense-cache/cache.py','fixed_dense_regex_records')
    dense_lock=parse(sources['dense/inputs.json'])
    need(pin(sources['dense/inputs.json'])['sha256']=='32ab61af3101dfcd67c97b9c0efa98d7cb092c067d46b7003e86861d2f023801',
         'whole independently fixed dense source package')
    need(set(dense_lock['files'])=={name[len('dense/'):] for name in sources if name.startswith('dense/') and name!='dense/inputs.json'},
         'entire fixed dense source closure')
    for name,row in dense_lock['files'].items():
        need(pin(sources['dense/'+name])=={key:row[key] for key in ('bytes','sha256')}
             and type(row['mode']) is int and row['mode']==0o644,'every complete dense source member')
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
    dense_paths=DC.role_paths(top);dense_bases={};dense_records={}
    for role,path in dense_paths.items():
        name='dense/basis/dense-parser.py' if role=='dense-parser' else 'dense/'+DD.RULES[role]['basis_file']
        basis=sources[name];actual,row=read(path,pin(basis))
        need(actual==basis,'every dense loader complete original disk source')
        dense_bases[role]=basis;dense_records[role]=row
    context=C.make_context(N.Context,(paths,rules,bases,D,G,PP,J,M.MatchCache()),
        DC,dense_paths,dense_bases,DD,DP,DM.FindallCache())
    previous_adapter=make_adapter(A,P,G,context)
    adapter=C.make_adapter(type(previous_adapter),context,A,P,G)
    inputs=dict(original_top=top_record,original_source_roles=records,dense_source_roles=dense_records)
    return adapter,context,inputs

def recheck(inputs,read,canonical,need):
    _,top=read(Path(inputs['original_top']['path']),inputs['original_top'])
    rows={}
    for role,row in inputs['original_source_roles'].items():
        _,rows[role]=read(Path(row['path']),row)
    dense_rows={}
    for role,row in inputs['dense_source_roles'].items():
        _,dense_rows[role]=read(Path(row['path']),row)
    after=dict(original_top=top,original_source_roles=rows,dense_source_roles=dense_rows)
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
