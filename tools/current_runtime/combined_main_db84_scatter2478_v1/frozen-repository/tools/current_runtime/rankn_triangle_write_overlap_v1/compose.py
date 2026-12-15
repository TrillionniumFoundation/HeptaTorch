#!/usr/bin/env python3
"""Add the overlap triangular write route while recovering every2330 parent byte."""
import argparse
import hashlib
import importlib.util
import json
import re
from pathlib import Path

HERE=Path(__file__).resolve().parent
HELPER=HERE.parent/'rankn_triangle_indices_v1/compose.py'
HELPER_SHA='9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'
OLD_COMPOSE=HERE.parent/'rankn_triangle_write_v1/compose.py'
OLD_COMPOSE_SHA='6bafb681ed462275426ecaf00e9e703d8bd2106b7dd079c603d2abb01265f3b9'
OLD_KERNEL=HERE.parent/'rankn_triangle_write_v1/kernels.hepta'
OLD_KERNEL_SHA='e50bcec389da244ae480ffdf4228f2d50c835743c9aa2bdf6d32b905cf7b4db0'
EMITTER_SHA='20b1b4e560476c05571b48ee67e2893f6c3a08ccf8645b0e3359ab0eb4b23f20'
PARENT_SHA256='b7115fe28db4ded7c49e9af18fd78dfde6f8aed69c6598d6fa968528bcbe21dc'
PARENT_BYTES=7251515
PARENT_FUNCTIONS=2330
OPCODE=60013
PREFIX='rankn_triwrite60013_overlap_'
NAMES=tuple(PREFIX+part for part in ('layout','geometry','copyback_safe','batchcount','stride','advance','address','element','row','visit','execute','copyback','temporary','tensor','command'))
FALLBACK=PREFIX+'previous_command'
DISPATCH=b'''fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  triangle_opcode:u64 = const() {"value":60013}
  selected:bool = compare.eq(opcode,triangle_opcode)
  branch selected triangle(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block triangle(tr_r:readbuf,tr_o:mutbuf,tr_s:mutbuf,tr_rec:u64,tr_at:u64,tr_floor:u64)
  result:u64 = call(tr_r,tr_o,tr_s,tr_rec,tr_at,tr_floor) {"function":"rankn_triwrite60013_overlap_command"}
  ret(result)
block previous(pr_r:readbuf,pr_o:mutbuf,pr_s:mutbuf,pr_rec:u64,pr_at:u64,pr_floor:u64)
  inherited:u64 = call(pr_r,pr_o,pr_s,pr_rec,pr_at,pr_floor) {"function":"rankn_triwrite60013_overlap_previous_command"}
  ret(inherited)
end
'''

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def need(value,why):
    if not value:
        raise ValueError(why)

def load(path,name,expected):
    raw=path.read_bytes()
    need(sha(raw)==expected,'complete fixed implementation: '+str(path))
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(path.read_bytes()==raw,'whole implementation unchanged while loading')
    return module

def layout_prune(source):
    """Remove only proven-unreachable clone blocks, retaining a full inverse."""
    def require(value, message):
        if not value:
            raise ValueError(message)
    def identify(value):
        raw=value.encode()
        return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    def blocks(value):
        matches=list(re.finditer(r'^block ([A-Za-z_][A-Za-z0-9_]*)\(',value,re.M))
        require(matches and value.endswith('end\n'),'complete layout block source')
        header=value[:matches[0].start()]
        rows={m[1]:value[m.start():matches[i+1].start() if i+1<len(matches) else len(value)-4]
              for i,m in enumerate(matches)}
        require(len(rows)==len(matches) and header+''.join(rows.values())+'end\n'==value,
                'unique complete layout blocks without hidden source')
        return header,rows
    header,original=blocks(source)
    edges={}
    for name,body in original.items():
        terminal=body.splitlines()[-1].strip()
        branch=re.fullmatch(r'branch [A-Za-z_][A-Za-z0-9_]* ([A-Za-z_][A-Za-z0-9_]*)\([^)]*\) ([A-Za-z_][A-Za-z0-9_]*)\([^)]*\)',terminal)
        jump=re.fullmatch(r'jump ([A-Za-z_][A-Za-z0-9_]*)\([^)]*\)',terminal)
        if branch:
            targets=list(branch.groups())
        elif jump:
            targets=[jump[1]]
        else:
            require(terminal.startswith('ret('),'complete layout terminal')
            targets=[]
        require(all(target in original for target in targets),'every layout edge resolves')
        edges[name]=targets
    reachable=set()
    pending=['start']
    while pending:
        name=pending.pop()
        if name not in reachable:
            require(name in original,'declared layout entry exists')
            reachable.add(name)
            pending.extend(edges[name])
    removed=[name for name in original if name not in reachable]
    require(removed==['storage','offsets','stride_bases','strides','varying',
                     'compare_stride','next_stride','unsupported'],
            'only the eight proven-unreachable legacy alias blocks are removed')
    pruned=header+''.join(body for name,body in original.items() if name in reachable)+'end\n'
    new_header,retained=blocks(pruned)
    require(new_header==header and list(retained)==[name for name in original if name in reachable],
            'all original live layout blocks and their order retained')
    inverse=new_header+''.join(retained[name] if name in retained else original[name]
                              for name in original)+'end\n'
    require(inverse==source,'complete expanded layout source recovered byte for byte')
    proof=dict(status='PASS_COMPLETE_EXPANDED_LAYOUT_SOURCE_INVERSE',
        original_expanded_layout=identify(source),emitted_layout=identify(pruned),
        reachable_blocks=list(retained),removed_unreachable_blocks={name:identify(original[name]) for name in removed},
        complete_original_expanded_layout_inverse=True,live_blocks_unchanged=True,
        only_unreachable_blocks_removed=True)
    return pruned,proof

def compose(parent):
    h=load(HELPER,'triangle_overlap_complete_source_helpers',HELPER_SHA)
    old=load(OLD_COMPOSE,'triangle_overlap_exact_original_write_source',OLD_COMPOSE_SHA)
    inputs={}
    def bind(path,expected=None):
        path=Path(path).resolve(strict=True)
        raw=h.read(path)
        observed=dict(bytes=len(raw),sha256=sha(raw))
        if expected is not None:
            need(observed==expected,'complete fixed input: '+str(path))
        need(inputs.setdefault(str(path),observed)==observed,'consistent whole input identity')
        return raw
    original=bind(parent,dict(bytes=PARENT_BYTES,sha256=PARENT_SHA256))
    before=h.functions(original)
    need(len(before)==PARENT_FUNCTIONS,'complete fixed2330 function census')
    need(before['command']==old.DISPATCH,'exact original60013 route selected in fixed parent')
    need(not (set(NAMES)|{FALLBACK})&set(before),'every added function name unassigned')
    original_kernel=bind(OLD_KERNEL,dict(bytes=26563,sha256=OLD_KERNEL_SHA))
    emitter=bind(HERE/'emit.py')
    need(sha(emitter)==EMITTER_SHA,'whole explicitly frozen HIA emitter')
    kernels=bind(HERE/'kernels.hepta')
    authored=h.functions(kernels)
    need(tuple(authored)==NAMES and b''.join(authored.values())==kernels,
         'exact whole authored function inventory without hidden source')
    emission=json.loads(bind(HERE/'emission.json'))
    need(emission['status']=='PASS_COMPLETE_HIA_EMISSION_ONLY'
         and emission['original']['path']=='tools/current_runtime/rankn_triangle_write_v1/kernels.hepta'
         and emission['original']['bytes']==len(original_kernel)
         and emission['original']['sha256']==OLD_KERNEL_SHA
         and emission['emitter']==dict(bytes=len(emitter),sha256=sha(emitter))
         and emission['kernels']==dict(bytes=len(kernels),sha256=sha(kernels))
         and emission['functions']=={name:dict(bytes=len(body),sha256=sha(body)) for name,body in authored.items()}
         and emission['parent_sha256']==PARENT_SHA256
         and emission['parent_functions']==PARENT_FUNCTIONS
         and emission['expected_composed_functions']==2346,
         'complete actual source-emission identities; no runtime qualification transferred')
    original_command=before['command']
    previous=h.once(original_command,b'fn command(',('fn '+FALLBACK+'(').encode())
    need(h.once(previous,('fn '+FALLBACK+'(').encode(),b'fn command(')==original_command,
         'complete original router retained')
    suffix=kernels+previous
    source=h.once(original,original_command,DISPATCH)+suffix
    after=h.functions(source)
    need(set(after)==set(before)|set(NAMES)|{FALLBACK} and len(after)==2346,
         'exact complete successor function inventory')
    need([name for name in before if before[name]!=after[name]]==['command'],
         'every inherited non-router function byte-identical')
    need(source.endswith(suffix) and h.once(source[:-len(suffix)],DISPATCH,original_command)==original,
         'every original2330 source byte recovered')
    need(h.external(after)==h.external(before),'no new external native dependency')
    for name,body in {'command':DISPATCH,**authored,FALLBACK:previous}.items():
        h.check_function(name,body)
        need(all(match[1].decode() in after for match in h.CALL.finditer(body)),
             'every authored and router call resolves: '+name)
    command=h.once(before['rankn_triwrite60013_command'],b'fn rankn_triwrite60013_command(',
                   ('fn '+PREFIX+'command(').encode())
    command=h.once(command,b'{"function":"rankn_triwrite60013_tensor"}',
                   ('{"function":"'+PREFIX+'tensor"}').encode())
    need(command==authored[PREFIX+'command'],
         'complete original header, admission priority, canonical return and response convention')
    layout=h.once(before['rankn_triwrite60013_layout'],b'fn rankn_triwrite60013_layout(',
                  ('fn '+PREFIX+'layout(').encode())
    layout=h.once(layout,b'storage(sh_s,sh_source,sh_target,sh_rank,sh_source_pointer,sh_target_pointer,sh_source_shape)',b'good()')
    layout_text,layout_proof=layout_prune(layout.decode())
    layout=layout_text.encode()
    need(layout==authored[PREFIX+'layout'] and emission['layout_pruning']==layout_proof,
         'whole original live dtype/rank/shape blocks and complete expanded layout inverse')
    dependencies=set()
    pending=list(NAMES)
    while pending:
        name=pending.pop()
        for match in h.CALL.finditer(after[name]):
            child=match[1].decode()
            need(child in after,'complete transitive dependency exists')
            if child not in dependencies:
                dependencies.add(child)
                pending.append(child)
    inherited=sorted(dependencies&set(before))
    need(all(before[name]==after[name] for name in inherited),'all inherited transitive helper bytes unchanged')
    bind(HELPER);bind(OLD_COMPOSE);bind(__file__)
    for path,expected in inputs.items():
        raw=h.read(path)
        need(expected==dict(bytes=len(raw),sha256=sha(raw)),'all complete composition inputs unchanged')
    report=dict(schema='heptatorch.rankn-triangle-write-overlap.source.v1',
        status='PASS_COMPLETE_SOURCE_INVERSE',parent=dict(bytes=len(original),sha256=sha(original)),
        source=dict(bytes=len(source),sha256=sha(source)),parent_functions=len(before),functions=len(after),
        complete_parent_inverse=True,changed_parent_functions=['command'],
        unchanged_parent_functions=len(before)-1,added_functions=[*NAMES,FALLBACK],
        opcode=OPCODE,protocol_version=1,existing_original_opcode_route_preserved=True,
        complete_original_header_inverse=True,complete_original_dtype_shape_validation_inverse=True,
        layout_pruning=layout_proof,
        native_dependencies=inherited,
        complete_transitive_dependency_identities={name:dict(bytes=len(before[name]),sha256=sha(before[name])) for name in inherited},
        new_external_dependencies=[],inputs=inputs,actions={'1':'tril_out','2':'triu_out','3':'tril_','4':'triu_'},
        dtype_ids=[0,1,2,4,5,6],ranks=[2,64],same_shape=True,same_dtype=True,
        signed_diagonal_bits=64,source_destination_shared_storage='CPU-pointer-identity-and-ordered-overlap-path',
        destination_layout='checked-positive-or-zero-stride-CPU-addresses',
        write_order='each-batch-row-masked-zero-first-then-selected-copy;direct-inplace-skips-selected',
        temporary_path='unchanged-native60010-owned-tensor;explicit-release-before-version-commit',
        temporary_copyback_order='TensorIterator contiguous-source varying axes by (target-stride,extent,-axis)',
        copyback_scratch_allocation=False,
        write_preflight='complete-selected-CPU-addresses-before-first-destination-store',
        version_delta=1,successful_empty_version_delta=1,additional_public_retain=False,
        autograd=False,resize=False,dtype_conversion=False,
        native_executed=False,torch_executed=False,runtime_qualified=False,
        parent_runtime_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    return source,report

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parent',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    options=parser.parse_args()
    source,report=compose(options.parent)
    options.output.mkdir(parents=True,exist_ok=False)
    (options.output/'aggregate.hepta').write_bytes(source)
    (options.output/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({key:report[key] for key in ('status','functions','parent','source','complete_parent_inverse')},sort_keys=True))

if __name__=='__main__':
    main()
