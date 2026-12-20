#!/usr/bin/env python3
"""Closed-package whole inverses and Saved-reference source-domain controls."""
import argparse, hashlib, importlib.util, json, stat, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent

def need(value,message):
    if not value:raise ValueError(message)

def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

def read(path):
    p=Path(path);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'regular single-link source')
    b=p.read_bytes();z=p.lstat();ident=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(ident(a)==ident(z) and len(b)==a.st_size,'stable complete source')
    return b

def package():
    need(not any(p.is_symlink() for p in HERE.rglob('*')),'no source symlinks')
    files={p.relative_to(HERE).as_posix():read(p) for p in HERE.rglob('*') if p.is_file()}
    lock=json.loads(files['source-lock.json']);names=[r['path'] for r in lock['files']]
    need(len(names)==len(set(names)) and set(files)==set(names)|{'source-lock.json'},'complete closed source package')
    for r in lock['files']:
        need(pin(files[r['path']])=={k:r[k] for k in ('bytes','sha256')} and stat.S_IMODE((HERE/r['path']).stat().st_mode)==0o644,'whole source identity/mode '+r['path'])
    return files

def module(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def controls(F,old,new):
    S='f32savedfill3840_saved_refs';R='f32savedfill3840_retained_valid';I='f32savedfill3838_incoming_valid';M='f32savedfill3836_metadata'
    edits=[
        ('omit-second-Saved-slot',S,'v77:u64 = const() {"value":2}','v77:u64 = const() {"value":1}'),
        ('do-not-count-matching-Saved',S,'select(matches_b31,v350,no_match_b31)','select(matches_b31,no_match_b31,no_match_b31)'),
        ('ignore-parent-incarnation-order',S,'compare.ge(v183,v202)','compare.lt(v183,v183)'),
        ('ignore-Saved-Storage-identity',S,'compare.ne(v229,v232)','compare.ne(v229,v229)'),
        ('ignore-Saved-Version-object-identity',S,'compare.ne(v260,v263)','compare.ne(v260,v260)'),
        ('ignore-Saved-storage-offset',S,'compare.ne(v290,v293)','compare.ne(v290,v290)'),
        ('ignore-binary-Saved-copy-flag',S,'compare.ne(v321,v322)','compare.ne(v321,v321)'),
        ('ignore-total-Saved-census',R,'compare.eq(do_held,do_total)','compare.eq(do_total,do_total)'),
        ('ignore-child-view-record',R,'compare.eq(or_root,or_target_node)','compare.ne(or_root,or_root)'),
        ('ignore-mask-record',R,'compare.eq(or_mask,or_target_node)','compare.ne(or_mask,or_mask)'),
        ('ignore-private-accumulator-record',R,'bool.and(or_private,or_accumulator_match)','bool.and(or_private,or_child)'),
        ('misread-public-reverse-cache-as-accumulator',R,'compare.eq(or_public,or_zero)','compare.eq(or_zero,or_zero)'),
        ('misread-tagged608-as-raw-target',R,'  or_accumulator_match:bool = compare.eq(or_accumulator,or_target_node)\n','  low_mask:u64 = const() {"value":65535}\n  masked_accumulator:u64 = bit.and(or_accumulator,low_mask)\n  or_accumulator_match:bool = compare.eq(masked_accumulator,or_target_node)\n'),
        ('ignore-Saved-in-total-incoming',I,'compare.eq(combined,v4)','compare.eq(v7,v4)'),
        ('deduplicate-two-parent-edges',I,'v40:u64 = const() {"value":1}','v40:u64 = const() {"value":2}'),
        ('ignore-full-graph-census',I,'compare.eq(done_internal,done_total)','compare.eq(done_internal,done_internal)'),
        ('ignore-nonzero-scratch',M,'compare.eq(scratch,zero)','compare.eq(zero,zero)'),
    ]
    out=[]
    for label,name,before,after in edits:
        need(new[name].count(before)==1,'one complete control edit '+label)
        bad=dict(new);bad[name]=new[name].replace(before,after,1)
        F.P.call_abis(bad[name],bad)
        try:F.check_domains(old,bad)
        except AssertionError as error:
            out.append({'name':label,'function':name,'before':before,'after':after,'refused':True,'reason':repr(error)})
        else:raise ValueError('semantic mutation accepted '+label)
    return out

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated source Python')
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True);p.add_argument('--candidate',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    files=package();D=module('saved3840_derive',HERE/'derive.py');F=module('saved3840_focused',HERE/'focused_check.py')
    parent=read(a.parent);candidate=read(a.candidate);need(pin(parent)==D.PARENT,'exact complete actual3838 parent')
    oldb=D.functions(parent);newb=D.functions(candidate);need(len(oldb)==3838 and len(newb)==3840,'full function populations')
    expected=parent;changes={}
    for name,fn in [('f32savedfill3838_incoming_valid',D.incoming),('f32savedfill3836_metadata',D.metadata)]:
        text,edits=fn(oldb[name].decode());raw=text.encode();need(newb[name]==raw and expected.count(oldb[name])==1,'whole old/new body')
        expected=expected.replace(oldb[name],raw,1);v=text
        for e in reversed(edits):need(v.count(e['after'])==1,'unique whole reverse edit');v=v.replace(e['after'],e['before'],1)
        need(v.encode()==oldb[name],'entire old function recovers')
        changes[name]={'before':pin(oldb[name]),'after':pin(raw),'edits':edits}
    additions={'f32savedfill3840_saved_refs':D.saved_reader(oldb['binary_saved_audit'].decode()).encode(),'f32savedfill3840_retained_valid':files['retained_valid.hepta']}
    suffix=b''.join(additions.values());need(expected+suffix==candidate,'whole candidate generated from exact parent')
    need(set(newb)==set(oldb)|set(additions),'only two new definitions')
    need(all(newb[n]==b for n,b in additions.items()),'complete two appended bodies')
    need(all(newb[n]==oldb[n] for n in set(oldb)-set(changes)),'all3836 other full bodies unchanged')
    restored=candidate[:-len(suffix)]
    for n in reversed(list(changes)):restored=restored.replace(newb[n],oldb[n],1)
    need(restored==parent,'complete source inverse')
    old={n:b.decode() for n,b in oldb.items()};new={n:b.decode() for n,b in newb.items()}
    full_blocks=full_ssa=0
    for body in new.values():
        _,blocks,types=F.P.parse(body);full_blocks+=len(blocks);full_ssa+=len(types)
    structure={}
    for name in [*changes,*additions]:
        _,blocks,types=F.P.parse(new[name]);calls=F.P.call_abis(new[name],new)
        structure[name]={'body':pin(newb[name]),'blocks':len(blocks),'SSA_names':len(types),'calls':calls}
    domain=F.check_domains(old,new);negative=controls(F,old,new)
    need(package()==files and read(a.parent)==parent and read(a.candidate)==candidate,'all complete inputs unchanged')
    report={'schema':'heptatorch.f32_saved_binary_retains3840.focused_source.v1','status':'PASS_FOCUSED_SOURCE_ONLY','parent':pin(parent),'candidate':pin(candidate),'whole_parent_inverse':True,'unchanged_functions':3836,'functions':3840,'full_global_SSA_names':full_ssa,'full_blocks':full_blocks,'structure':structure,'changes':changes,'domains':domain,'negative_controls':negative,'old_binary_saved_audit_unchanged':True,'old_saved_versions_remain_until_backward':True,'read_only_accepted_census':True,'word_memory_primitives':['getw','putw','so_uget','so_uput'],'native_executed':False,'Torch_executed':False,'all_inputs':{n:pin(b) for n,b in files.items()},'whole_original_projection_capacity_gate_pending':True,'full_parent_physical_admission_pending':True,'numeric_qualification_granted':False}
    raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with a.output.open('xb') as f:f.write(raw)
    a.output.chmod(0o644)
    print(json.dumps({'status':report['status'],'source':pin(candidate),'functions':3840,'unchanged':3836,'domains':len(domain['cases']),'negative_controls':len(negative),'full_blocks':full_blocks,'full_global_SSA_names':full_ssa,'report':pin(raw)},sort_keys=True))
if __name__=='__main__':main()
