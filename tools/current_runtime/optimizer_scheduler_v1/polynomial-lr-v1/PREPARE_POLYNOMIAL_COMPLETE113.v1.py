#!/usr/bin/env python3
"""Construct an isolated complete PolynomialLR profile from exact D7 bytes."""
import argparse, copy, hashlib, json, os, re, resource, signal, time, types, zlib
from pathlib import Path

PROFILE = dict(bytes=86249, sha256='c22febfb63f43bd021b8f3d3d921a0c61bc217c029eabe3b31492ced3d2a6314')
RUNTIME = dict(bytes=16237479, sha256='240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7')
ENTRY = dict(bytes=11421, sha256='5bafa21593eff55e4cf4b765853748ed2c8e706604e8065296c469a2825be68f')
PATCH = dict(bytes=1891452, sha256='ab1662d4949477bc5be5d771d0e034e274f308841d00c907503d3cb2e1599375')
ROOT = 'source82/tools/current_runtime/source/runtime.hepta'
MANIFEST = 'source82/tools/current_runtime/source/manifest.json'
MATH = 'source82/tools/current_runtime/source/units/f64_normalization_math_r46_v1.hepta'
U26 = 'source82/tools/current_runtime/source/units/scan3920v1_26.hepta'
MOVES = ['pow192_put','powcompat_exp','powcompat_expscale','powcompat_exptail','powcompat_invc','powcompat_logc','powcompat_logtail','steplr_log_at_v1']
CHANGED = ['linearlr_command_v1','linearlr_header_valid_v1','linearlr_value_v1','linearlr_values_v1']
ADDED = ['polynomiallr_exponent_class_v1','polynomiallr_factor_v1','polynomiallr_power_v1','polynomiallr_ratio_v1','polynomiallr_value_v1']

def need(v,m):
    if not v: raise AssertionError(m)
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v): return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(path,b):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f: need(f.write(b)==len(b),'whole file write')
    need(path.read_bytes()==b,'whole independent written-file readback')
    return pin(b)
def module(b,p,name):
    m=types.ModuleType(name);m.__file__=str(p);exec(compile(b,str(p),'exec'),m.__dict__);return m
def one(s,a,b):
    need(s.count(a)==1,'one exact complete before');t=s.replace(a,b)
    need(t.count(b)==1 and t.replace(b,a)==s,'one complete inverse');return t
def spanmap(raw):
    out={}
    for m in re.finditer(rb'^fn (\w+)\([^\n]* entry\([^\n]*\)\n.*?^end\n',raw,re.M|re.S):
        n=m.group(1).decode();need(n not in out,'one runtime definition');out[n]=(m.start(),m.end())
    return out
def body(raw,spans,n):
    a,b=spans[n];return raw[a:b]
def abi(raw):
    h=raw.split(b'\n',1)[0];return re.findall(rb':(\w+)',h),h.split(b' -> ',1)[1].split(b' entry(',1)[0]
def check_function_relation(before,after,relation):
    if relation['kind']=='three_exact_mode_constants':
        v=before
        for e in relation['edits']:
            need(e['occurrences']==1,'one mode constant');v=one(v,e['before'].encode(),e['after'].encode())
        need(v==after,'whole three-constant forward')
        for e in reversed(relation['edits']):v=one(v,e['after'].encode(),e['before'].encode())
        need(v==before,'whole three-constant inverse')
    else:
        need(relation['kind']=='complete_original_blocks_exact_suffix','known prefix relation')
        head,blocks=before.split(b'\n',1);pre=relation['added_complete_prefix'].encode()
        need(head.decode()==relation['original_header'] and pre+blocks==after,'whole retained block suffix')
        need(head+b'\n'+after[len(pre):]==before,'whole prefix inverse')
    need(abi(before)==abi(after),'ordered types/result/effects original ABI')

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in ('package','entry','patch','output'):ap.add_argument('--'+n,type=Path,required=True)
    a=ap.parse_args();need(not a.output.exists(),'new isolated preparation directory');a.output.mkdir(parents=True)
    started,cpu=time.monotonic(),time.process_time()
    report=dict(schema='heptatorch.polynomiallr.complete113-source.v1',status='FAIL',native_executed=False,source_VM_executed=False,Torch_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19))
    try:
        resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
        signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('original15wall')));signal.alarm(15)
        need(os.nice(0)==19,'original nice19')
        eraw=a.entry.read_bytes();need(pin(eraw)==ENTRY,'exact complete parent ENTRY');E=module(eraw,a.entry,'_polynomial_parent_entry')
        need(E.EXPECTED_PROFILE==PROFILE,'exact parent profile')
        p_raw,p_version=E.read(a.patch,PATCH);p=E.parse(p_raw)
        need(p['schema']=='heptatorch.polynomiallr.scoped-five-function-HIA.v1' and p['parent_runtime']==RUNTIME,'exact complete source patch')
        need(sorted(p['changed'])==CHANGED and sorted(p['additions'])==ADDED,'precise four old and five new functions')
        need([r['name']for r in p['relocations']]==MOVES and set(p['complete_units'])=={MATH,U26},'precise eight unchanged relocations and two units')
        c=E.load(a.package);need(len(c['data'])==113 and pin(c['data'][ROOT])==RUNTIME,'original complete113 runtime')
        report['parent_source_check']=E.check(c)
        oldraw=c['data'][ROOT];oldsp=spanmap(oldraw);need(len(oldsp)==4671,'all original4671 definitions')
        relations={r['name']:r for r in p['relations']};need(set(relations)==set(CHANGED),'all four exact relations')
        newraw=oldraw;newmath=c['data'][MATH];new26=c['data'][U26]
        for n in CHANGED:
            before=p['changed'][n]['before'].encode();after=p['changed'][n]['after'].encode()
            need(body(oldraw,oldsp,n)==before and newmath.count(before)==1,'complete original body in runtime and math unit')
            check_function_relation(before,after,relations[n]);newraw=one(newraw,before,after);newmath=one(newmath,before,after)
        imports=[]
        for row in p['relocations']:
            n=row['name'];b=row['body'].encode();decl=row['source_import'].encode()
            need(row['source_unit']==U26 and row['destination_unit']==MATH and row['complete_body_unchanged'] is True,'explicit relocation roles')
            need(body(oldraw,oldsp,n)==b and new26.count(b)==1 and b.splitlines()[0].decode()==row['original_header'],'whole unchanged provider')
            h=b.splitlines()[0];need(decl==h[:h.index(b' entry(')]+b' external()\n','exact provider ABI import')
            new26=new26.replace(b,b'')
            imports.append(decl);newmath+=b
        additions=[]
        for n in ADDED:
            b=p['additions'][n].encode();need(n not in oldsp and p['placement'][n]==MATH,'unique new function and explicit unit')
            need(re.match(rb'^fn '+n.encode()+rb'\(',b) and b.endswith(b'end\n'),'one complete new function')
            additions.append(b)
        # The generator's lexical addition order is retained exactly in each unit.
        ordered_additions=[p['additions'][n].encode()for n in ['polynomiallr_exponent_class_v1','polynomiallr_power_v1','polynomiallr_ratio_v1','polynomiallr_factor_v1','polynomiallr_value_v1']]
        tail=b''.join(ordered_additions);newraw+=tail;newmath+=tail
        ex=p['unit_export_relations']
        oldmx=ex['math_exports_before'].encode();newmx=ex['math_exports_after'].encode();old26x=ex['unit26_exports_before'].encode();new26x=ex['unit26_exports_after'].encode()
        oldmnames=oldmx[8:-2].decode().split(',');old26names=old26x[8:-2].decode().split(',')
        need(newmx==('exports('+','.join(oldmnames+MOVES+[re.match(rb'fn (\w+)',b).group(1).decode()for b in ordered_additions])+')\n').encode(),'math only exact appended export names')
        need(new26x==('exports('+','.join(n for n in old26names if n not in MOVES)+')\n').encode(),'unit26 exact export removal')
        newmath=one(newmath,oldmx,newmx);new26=one(new26,old26x,new26x+b''.join(imports))
        for u,new in [(MATH,newmath),(U26,new26)]:
            need(c['data'][u].decode()==p['complete_units'][u]['before'] and new.decode()==p['complete_units'][u]['after'],'both complete unit bodies independently reproduced')
            need(pin(c['data'][u])=={k:p['parent_units'][u][k]for k in ('bytes','sha256')},'parent whole unit pin')
        # Invert the complete unit relocation, then invert all four body changes.
        invmath=one(newmath,newmx,oldmx);need(invmath.endswith(tail),'all new definitions exact suffix');invmath=invmath[:-len(tail)]
        for row in reversed(p['relocations']):
            b=row['body'].encode();need(invmath.endswith(b),'whole provider relocation reverse order');invmath=invmath[:-len(b)]
        for n in reversed(CHANGED):invmath=one(invmath,p['changed'][n]['after'].encode(),p['changed'][n]['before'].encode())
        need(invmath==c['data'][MATH],'complete math-unit inverse')
        # Source26 has arbitrary interleaving; exact original spans determine restoration.
        stripped=one(new26,new26x+b''.join(imports),old26x)
        original26=c['data'][U26];cuts=[]
        for row in p['relocations']:
            b=row['body'].encode();pos=original26.index(b);cuts.append((pos,b))
        cursor=0;stripped_parts=[]
        for pos,b in sorted(cuts):stripped_parts.append(original26[cursor:pos]);cursor=pos+len(b)
        stripped_parts.append(original26[cursor:]);need(b''.join(stripped_parts)==stripped,'complete unit26 inverse from original positions')
        invraw=newraw[:-len(tail)]
        for n in reversed(CHANGED):invraw=one(invraw,p['changed'][n]['after'].encode(),p['changed'][n]['before'].encode())
        need(invraw==oldraw,'whole aggregate source inverse');del invraw,invmath
        newsp=spanmap(newraw);need(list(newsp)==list(oldsp)+[re.match(rb'fn (\w+)',b).group(1).decode()for b in ordered_additions],'complete function order and additions')
        for n in oldsp:
            before=body(oldraw,oldsp,n);after=body(newraw,newsp,n)
            need(abi(before)==abi(after),'all4671 original ordered ABI: '+n)
            if n not in CHANGED:need(before==after,'all4667 other complete bodies unchanged: '+n)
        counts=dict(functions=len(newsp),blocks=len(re.findall(rb'^block ',newraw,re.M)),instructions=newraw.count(b' = '),units_planned=64)
        need(counts['functions']==4676,'precise new function population')
        manifest=E.parse(c['data'][MANIFEST]);manifest['name']='current4676-polynomiallr-public-v1';manifest['runtime'].update({k:counts[k]for k in ('functions','blocks','instructions')});manifest['runtime']['sha256']=pin(newraw)['sha256']
        changes={ROOT:newraw,MATH:newmath,U26:new26};touched=[]
        for row in manifest['units']:
            path='source82/tools/current_runtime/source/'+row['path']
            if path in (MATH,U26):row['sha256']=pin(changes[path])['sha256'];touched.append(path)
        need(set(touched)=={MATH,U26} and len(touched)==2,'precise two manifest unit entries')
        changes[MANIFEST]=enc(manifest);profile=copy.deepcopy(c['profile']);profile['name']=manifest['name'];profile['source_counts']=counts
        profile['source_derivation']=dict(schema='heptatorch.polynomiallr.complete-source-derivation.v1',parent_profile=PROFILE,parent_runtime=RUNTIME,parent_source_derivation=c['profile']['source_derivation'],patch=PATCH,generator=pin(Path(__file__).read_bytes()),changed_functions=CHANGED,added_functions=ADDED,relocated_unchanged_functions=MOVES,scope=p['scope'],all_original_ABI_preserved=True,all_original14_limits_unchanged=True,native_qualification_inherited=False)
        for name,b in changes.items():profile['files'][name]=pin(b)
        changes['PROFILE.json']=enc(profile);newprofile=pin(changes['PROFILE.json']);target=a.output/'package'
        for name,b in sorted(c['data'].items()):put(target/name,changes.get(name,b))
        oldline=('EXPECTED_PROFILE = '+json.dumps(PROFILE,separators=(',',':'))+'\n').encode();newline=('EXPECTED_PROFILE = '+json.dumps(newprofile,separators=(',',':'))+'\n').encode()
        newentry=one(eraw,oldline,newline);put(a.output/'ENTRY.py',newentry);N=module(newentry,a.output/'ENTRY.py','_polynomial_candidate_entry');nc=N.load(target);report['candidate_source_check']=N.check(nc)
        unchanged=sorted(set(c['data'])-set(changes));need(len(unchanged)==108 and len(nc['data'])==113,'all113 population and exactly five changes')
        need(all(nc['data'][n]==c['data'][n]for n in unchanged) and all(nc['data'][n]==b for n,b in changes.items()),'complete all113 byte comparison')
        for key in ('original14_limits','toolchain','builder','stack_inspector','original_supervised_gate','source_origin_index','source_roots','expected_native_sha256','runtime_qualified','full_pytorch_rewrite_complete'):
            need(profile[key]==c['profile'][key],'unchanged original policy: '+key)
        E.recheck(c);N.recheck(nc);last,lastv=E.read(a.patch,PATCH);need(last==p_raw and lastv==p_version and a.entry.read_bytes()==eraw,'original immutable controls final full read')
        relation=dict(schema='heptatorch.polynomiallr.complete-source-and-profile-inverses.v1',complete_patch=p,runtime_before=RUNTIME,runtime_after=pin(newraw),manifest_before=c['data'][MANIFEST].decode(),manifest_after=changes[MANIFEST].decode(),profile_before=c['data']['PROFILE.json'].decode(),profile_after=changes['PROFILE.json'].decode(),entry_before=eraw.decode(),entry_after=newentry.decode(),unchanged_complete_members=unchanged,all4671_original_ABI_preserved=True,all4667_unchanged_old_bodies_byte_exact=True,eight_provider_bodies_relocated_byte_exact=True,complete_runtime_two_units_and_entry_inverses=True)
        raw=enc(relation);proof=put(a.output/'COMPLETE_SOURCE_RELATION.json',raw);compressed=zlib.compress(raw,9);need(zlib.decompress(compressed)==raw,'whole source proof compression inverse');compressed_pin=put(a.output/'COMPLETE_SOURCE_RELATION.json.zlib',compressed)
        elapsed=time.monotonic()-started;used=time.process_time()-cpu;need(used<=10 and elapsed<=15,'actual original source CPU/wall bounds')
        report.update(status='PASS_COMPLETE113_ORIGINAL64_SOURCE_ONLY',runtime=pin(newraw),profile=newprofile,ENTRY=pin(newentry),changed_units={MATH:pin(newmath),U26:pin(new26)},source_counts=counts,complete_relation=proof,complete_relation_zlib=compressed_pin,unchanged_files=108,original14_limits=profile['original14_limits'],parent_input_versions={k:list(map(str,v))for k,v in c['versions'].items()},candidate_input_versions={k:list(map(str,v))for k,v in nc['versions'].items()},all113_final_whole_reads=True,observed_CPU_seconds=used,observed_wall_seconds=elapsed)
        signal.alarm(0)
    except BaseException as e:
        report.update(error_type=type(e).__name__,error=str(e),observed_CPU_seconds=time.process_time()-cpu,observed_wall_seconds=time.monotonic()-started);raise
    finally:
        put(a.output/'REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],report=pin(enc(report)),output=str(a.output))))
if __name__=='__main__':main()
