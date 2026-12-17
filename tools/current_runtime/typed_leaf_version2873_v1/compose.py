#!/usr/bin/env python3
"""Preserve the fixed Torch copy-versus-clone initial gradient Version policy."""
import argparse,hashlib,importlib.util,json,re
from pathlib import Path

PARENT_SHA256='0b778db8ef648ec5c0335d8dd7e1ab46c37f0ca26c4f6b1c847a2ca32eab68f3'
PARENT_BYTES=9381699
FUNCTION=re.compile(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',re.M)
CALL=re.compile(r'"function"\s*:\s*"([^"]+)"')
CHECKER_SHA='9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):
    if isinstance(raw,str):raw=raw.encode('ascii')
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def bodies(text,count):
    matches=list(FUNCTION.finditer(text));result={x[1]:x[0]for x in matches}
    need(len(result)==len(matches)==len(re.findall(r'^fn ',text,re.M))==count,'entire unique function population');return result
def rename(body,old,new):
    a='fn '+old+'(';b='fn '+new+'('
    need(body.startswith(a)and body.count(a)==1,'whole declaration rename');return body.replace(a,b,1)
def replace(text,old,new):
    need(old!=new and text.count(old)==1,'exact unique original substitution');out=text.replace(old,new,1)
    need(out.count(new)==1 and out.replace(new,old,1)==text,'whole exact substitution inverse');return out
def graph(functions):
    edges={name:set(CALL.findall(body))for name,body in functions.items()};seen=set();active=set()
    def walk(name):
        need(name not in active,'acyclic native graph')
        if name in seen:return
        active.add(name)
        for target in sorted(edges[name]&functions.keys()):walk(target)
        active.remove(name);seen.add(name)
    for name in sorted(functions):walk(name)
    return set().union(*edges.values())-functions.keys()
def compose(parent):
    parent=Path(parent);raw=parent.read_bytes();need(pin(raw)==dict(bytes=PARENT_BYTES,sha256=PARENT_SHA256),'whole exact frozen actual2873 source')
    source=raw.decode('ascii');original=bodies(source,2873)
    kernel_path=Path(__file__).with_name('kernels.hepta');kernel_raw=kernel_path.read_bytes();kernels=bodies(kernel_raw.decode('ascii'),1)
    need(set(kernels)=={'leafversion2873_initial'} and FUNCTION.sub('',kernel_raw.decode('ascii'))=='','only one complete authored version helper')
    specifications={
        'typedclone2711_identity_gradient':[
            ('  branch v21 version(copy_s,copy_node) bad(copy_s)\n','  branch v21 version(copy_s,copy_leaf,copy_node) bad(copy_s)\n'),
            ('block version(version_s:mutbuf,version_node:u64)\n','block version(version_s:mutbuf,version_leaf:u64,version_node:u64)\n'),
            ('  v22:u64 = call(version_s,version_node) {"function":"bump_version"}\n','  v22:u64 = call(version_s,version_leaf,version_node) {"function":"leafversion2873_initial"}\n')],
        'typed_autograd217_backward':[
            ('  version_updated:u64 = call(s_bump,contribution_bump) {"function":"bump_version"}\n',
             '  version_updated:u64 = call(s_bump,base_bump,contribution_bump) {"function":"leafversion2873_initial"}\n')]}
    aliases={'typedclone2711_identity_gradient':'leafversion2873_previous_identity_gradient',
             'typed_autograd217_backward':'leafversion2873_previous_backward'}
    changed={};added=dict(kernels);proof={}
    for name,edits in specifications.items():
        body=original[name]
        for old,new in edits:body=replace(body,old,new)
        inverse=body
        for old,new in reversed(edits):inverse=replace(inverse,new,old)
        need(inverse==original[name],'whole two public-body substitution inverse')
        changed[name]=body;alias=aliases[name];need(alias not in original and alias not in added,'fresh preserved-body alias')
        added[alias]=rename(original[name],name,alias)
        proof[name]=dict(original=pin(original[name]),derived=pin(body),complete_original_body_inverse=True,
                         substitutions=[dict(before=a,after=b,count=1)for a,b in edits])
    combined=source
    for name,body in changed.items():combined=replace(combined,original[name],body)
    suffix=''.join(added.values());combined+=suffix;result=bodies(combined,2876)
    need(FUNCTION.sub('',combined)==FUNCTION.sub('',source),'all original nonfunction bytes unchanged')
    inverse=combined[:-len(suffix)]
    for name in reversed(list(changed)):
        preserved=rename(result[aliases[name]],aliases[name],name);need(preserved==original[name],'complete preserved original body')
        inverse=replace(inverse,result[name],preserved)
    need(inverse.encode('ascii')==raw,'independent entire2873 source inverse')
    need(all(result[name]==body for name,body in original.items()if name not in changed),'all2871 untouched original functions')
    need(graph(result)==graph(original),'entire native call graph acyclic with no new external imports')
    arities={name:(len(m[1].split(','))if m[1]else 0)for name,body in result.items()for m in [re.match(r'^fn [^(]+\(([^)]*)\)',body)]};calls=0
    for name in set(changed)|set(added):
        for args,target in re.findall(r'call\(([^)]*)\)\s+\{"function":"([^"]+)"\}',result[name]):
            if target in arities:need((len(args.split(','))if args else 0)==arities[target],'new complete call arity');calls+=1
    checker_path=Path(__file__).with_name('basis-source-checker.py');checker_raw=checker_path.read_bytes();need(pin(checker_raw)['sha256']==CHECKER_SHA,'original complete SSA checker')
    spec=importlib.util.spec_from_file_location('leafversion_original_ssa_checker',checker_path);checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    for name,body in result.items():checker.check_function(name,body.encode('ascii'))
    need(parent.read_bytes()==raw and kernel_path.read_bytes()==kernel_raw and checker_path.read_bytes()==checker_raw,'all complete source inputs unchanged')
    report=dict(schema='heptatorch.typed-leaf-version2876.source.v1',status='PASS_COMPLETE_ACTUAL2873_SOURCE_INVERSE_ONLY',
        parent=pin(raw),source=pin(combined),parent_functions=2873,functions=2876,changed_functions=list(changed),added_functions=list(added),
        unchanged_parent_functions=2871,complete_parent_source_inverse=True,complete_top_level_nonfunction_bytes_unchanged=True,
        complete_original_public_function_aliases=aliases,complete_helper_derivations=proof,kernels=pin(kernel_raw),source_checker=pin(checker_raw),
        all_function_SSA_and_block_arities_checked=True,new_internal_call_arities_checked=calls,native_call_graph_acyclic=True,no_new_external_calls=True,
        policy=dict(existing_unselected_leaf='Original bump_version call unchanged',new_dense_or_empty_leaf='copy_ construction: initial Version1',new_positive_holes_leaf='contiguous clone construction: initial Version0',later_accumulation='Complete original in-place accumulation Version bump unchanged'),
        allocation_geometry_address_reduction_and_owner_functions_unchanged=True,
        native_executed=False,Torch_executed=False,runtime_qualified=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    return combined.encode('ascii'),report
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    raw,report=compose(a.parent.resolve());a.output.mkdir(parents=True,exist_ok=False);(a.output/'aggregate.hepta').write_bytes(raw);(a.output/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:report[k]for k in ['status','functions','source']}))
if __name__=='__main__':main()
