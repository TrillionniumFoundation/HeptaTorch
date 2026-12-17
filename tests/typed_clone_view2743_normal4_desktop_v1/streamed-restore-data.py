#!/usr/bin/env python3
"""Restore all complete normal4 originals and rerun their pure proof without old-path access."""
import argparse,base64,builtins,contextlib,hashlib,importlib.util,io,json,lzma,os,pathlib,stat,sys,tarfile,traceback,types
from pathlib import Path
def need(v,r):
    if not v:raise ValueError(r)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def main():
    a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--package',type=Path,required=True);a.add_argument('--output',type=Path,required=True);o=a.parse_args()
    o.package=o.package.resolve();o.output=o.output.resolve();o.output.mkdir(parents=True,exist_ok=False)
    index_raw=(o.package/'archive-index.json').read_bytes();index=json.loads(index_raw)
    encoded=[];package_inputs={'archive-index.json':pin(index_raw)}
    for row in index['parts']:
        b=(o.package/row['name']).read_bytes();need(pin(b)=={k:row[k] for k in ('bytes','sha256')},'complete original encoded part')
        encoded.append(b);package_inputs[row['name']]=pin(b)
    compressed=base64.b64decode(b''.join(encoded),validate=True);need(pin(compressed)==index['archive'],'complete XZ bytes')
    # Consume the complete fixed XZ/TAR incrementally, retaining one member.
    del encoded
    catalogue={r['member']:r for r in index['content_members'].values()}
    need(len(catalogue)==index['unique_content_members'],'all unique fixed CAS members')
    class CompleteXZStream:
        def __init__(self):
            self.source=io.BytesIO(compressed)
            self.decoder=lzma.LZMADecompressor()
            self.count=0;self.digest=hashlib.sha256();self.finished=False
        def read(self,size=-1):
            need(size>0,'explicit bounded streaming read')
            result=bytearray()
            while len(result)<size and not self.finished:
                block=self.source.read(1<<20) if self.decoder.needs_input else b''
                need(block or not self.decoder.needs_input,'complete XZ input before EOF')
                value=self.decoder.decompress(block,max_length=min(size-len(result),1<<20))
                self.count+=len(value);self.digest.update(value);result.extend(value)
                need(self.count<=index['tar']['bytes'],'bounded complete original TAR size')
                if self.decoder.eof:
                    need(not self.decoder.unused_data and not self.source.read(1),
                         'one complete XZ stream with no trailing bytes')
                    self.finished=True
            return bytes(result)
        def finish(self):
            while self.read(1<<20):pass
            need(self.finished and dict(bytes=self.count,sha256=self.digest.hexdigest())==index['tar'],
                 'entire XZ CRC/EOF and complete TAR digest')
    tree=o.output/'tree';tree.mkdir();restored={};targets={}
    for original,r in sorted(index['files'].items()):
        p=Path(original);need(p.is_absolute() and '..' not in p.parts and r['original_path']==original,
                              'exact bounded original pathname')
        need(r['member'] in catalogue,'every original has a complete fixed content member')
        targets.setdefault(r['member'],[]).append((original,r))
    seen=set();stream=CompleteXZStream()
    with tarfile.open(fileobj=stream,mode='r|') as archive:
        for member in archive:
            need(member.name in catalogue and member.name not in seen,
                 'whole unique content population')
            seen.add(member.name);expected=catalogue[member.name]
            need(member.isfile() and member.mode==0o600 and member.size==expected['bytes'],
                 'ordinary immutable complete content member')
            content_file=archive.extractfile(member);need(content_file is not None,'complete member stream')
            b=content_file.read()
            need(pin(b)=={k:expected[k] for k in ('bytes','sha256')},
                 'every complete raw immutable content member')
            for original,r in targets.get(member.name,()):
                target=tree/original.lstrip('/');target.parent.mkdir(parents=True,exist_ok=True)
                need(pin(b)=={k:r[k] for k in ('bytes','sha256')},
                     'complete deduplicated original identity')
                with target.open('xb') as destination:destination.write(b)
                target.chmod(r['mode'])
                need(target.read_bytes()==b and stat.S_IMODE(target.stat().st_mode)==r['mode'],
                     'every original byte and permission restored')
                restored[original]=dict(path=str(target),bytes=r['bytes'],sha256=r['sha256'],mode=r['mode'])
            del b
    need(seen==set(catalogue) and set(restored)==set(index['files']),
         'all fixed content members and all complete originals restored')
    stream.finish()
    del stream,compressed,targets
    def record(original):return restored[str(original)]
    def local(original):return Path(record(original)['path'])
    def document(original):return json.loads(local(original).read_bytes())
    native=document(index['native_root']+'/native4-v1/report.json')
    pure=document(index['pure_root']+'/pure4-v1/report.json')
    complete=document(index['pure_root']+'/pure4-v1/complete-readback.json')
    need(native['status']=='PASS_TYPED_CLONE2732_NORMAL4_NATIVE' and pure['status']=='PASS_TYPED_CLONE2732_NORMAL4_RAW_REPLAY'
        and len(native['rows'])==4 and not native['failures'],'all original native4 and pure4 successes')
    for field in ('rows','sessions','failures','source','native','sources','actual_reference','original_transport_proof'):
        need(pure[field]==native[field],'every original pure/native field agrees')
    need(complete['status']=='PASS_COMPLETE2732_NEW_CLOUD_NORMAL4_RAW_REPLAY' and complete['frames']==56 and complete['owners']==64
        and complete['complete_logical_owner_bytes']==44737536 and complete['children_started']==0,'complete original raw replay outcome')
    for root in index['setup_failure_roots']:
        terminal=document(root+'/native-terminal.json')
        need(terminal['exit_code']==1 and terminal['permitted_native_processes']==[] and terminal['frozen_input_census_unchanged'],'all four original setup failures precede any native child and remain intact')
        for stream in ('stdout','stderr'):need(pin(local(root+'/native.'+stream).read_bytes())==terminal[stream],'every complete failed setup stream')
    for root,label in ((index['native_root'],'native'),(index['pure_root'],'pure')):
        terminal=document(root+'/'+label+'-terminal.json')
        need(terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'],'all original successful authoritative terminals')
        for stream in ('stdout','stderr'):need(pin(local(root+'/'+label+'.'+stream).read_bytes())==terminal[stream],'all original successful full streams')
    # Only the declared original file population and exact aliases can resolve.
    frozen=document(index['frozen_map']);original_names=set(restored);alias_names=set(frozen)
    for name in tuple(original_names):original_names.update(str(p) for p in Path(name).parents if str(p)!='/')
    for name in tuple(alias_names):alias_names.update(str(p) for p in Path(name).parents if str(p)!='/')
    original_prefixes={'/home/qian-qi'}
    for original in set(restored)|set(frozen):
        parts=Path(original).parts
        if len(parts)>=3 and parts[:2]==('/','data'):original_prefixes.add(str(Path(*parts[:3])))
        if len(parts)>=4 and parts[:3]==('/','home','agent'):original_prefixes.add(str(Path(*parts[:4])))
    def old_host_path(path):
        p=str(path)
        return p in restored or any(p==root or p.startswith(root+os.sep) for root in original_prefixes)
    for new_path in (o.package,o.output,tree):
        need(not old_host_path(new_path),'new physical restore paths never reuse an old logical host root')
    concrete=type(Path())
    class FrozenPath(concrete):
        def __new__(cls,*parts):return super().__new__(cls)
        def __init__(self,*parts):
            value=concrete(*parts);s=str(value)
            if s in original_names:value=tree/s.lstrip('/')
            elif s in alias_names:value=tree/(index['frozen_root'].lstrip('/')+'/'+s.lstrip('/'))
            super().__init__(value)
    facade=types.ModuleType('pathlib');facade.__dict__.update(vars(pathlib));facade.Path=FrozenPath
    original_import=builtins.__import__
    portable=o.output/'portable-pure';portable.mkdir();reader_dir=portable/'source';reader_dir.mkdir()
    scopes=(str(tree)+os.sep,str(portable)+os.sep)
    def imported(name,globals=None,locals=None,fromlist=(),level=0):
        if name=='pathlib' and str((globals or {}).get('__file__','')).startswith(scopes):return facade
        return original_import(name,globals,locals,fromlist,level)
    violations=[]
    def audit(event,args):
        if event=='subprocess.Popen' or event in ('os.system','os.exec') or event.startswith(('os.fork','os.spawn','os.posix_spawn')):
            violations.append(event);raise RuntimeError('restoration pure reader cannot start any native or child')
        if event=='import' and str(args[0]).split('.')[0]=='torch':raise RuntimeError('restoration pure reader cannot import Torch')
        if event=='open' and isinstance(args[0],(str,bytes)):
            path=os.path.abspath(os.fsdecode(args[0]))
            if old_host_path(path):
                violations.append(path);raise RuntimeError('original host path access is forbidden: '+path)
    sys.addaudithook(audit);builtins.__import__=imported
    def canonical_path(path):
        s=str(path);prefix=str(tree)+os.sep
        return '/'+s[len(prefix):] if s.startswith(prefix) else s
    def canonical(value):
        if isinstance(value,str):return canonical_path(value)
        if isinstance(value,list):return [canonical(x) for x in value]
        if isinstance(value,dict):return {canonical(k):canonical(v) for k,v in value.items()}
        return value
    old_controller=local(index['original_pure_controller']).read_text();controller=old_controller
    changes=[("original['sources'][str(path)]","original['sources'][CANONICAL_PATH(path)]"),
             ("need(cold==json.loads(","need(CANONICAL(cold)==json.loads("),
             ("need(current[field]==original[field],","need(CANONICAL(current[field])==original[field],")]
    for before,after in changes:
        need(controller.count(before)==1 and after not in controller,'one bounded portable metadata-path adaptation');controller=controller.replace(before,after)
    reverse=controller
    for before,after in reversed(changes):
        need(reverse.count(after)==1,'complete portable metadata inverse');reverse=reverse.replace(after,before)
    need(reverse==old_controller,'the entire original successful pure controller is recovered')
    controller_path=reader_dir/'replay.py';controller_path.write_text(controller)
    (reader_dir/'basis-complete-pure-controller.py').write_text(old_controller)
    (reader_dir/'portable-source-inverse.json').write_text(json.dumps(dict(edits=[dict(before=a,after=b,count=1) for a,b in changes],complete_original_source_inverse=True,numerical_and_Owner_predicates_unchanged=True),sort_keys=True,indent=2)+'\n')
    try:
        with (portable/'stdout').open('x') as out,(portable/'stderr').open('x') as err,contextlib.redirect_stdout(out),contextlib.redirect_stderr(err):
            common_profile=FrozenPath('/data/heptatorch-26f138-clone720-common2662-v1/source/tests/rankn_clone_retain_grad_common_v1/profile.py')
            need(pin(common_profile.read_bytes())['sha256']=='04923aa5199eacab9afb4cf0f8a6ab87404a6451f341eacf89091a6d99be640a','whole original plain profile')
            load(common_profile,'profile')
            namespace=dict(__name__='portable_complete_normal4_pure',__file__=str(controller_path),CANONICAL=canonical,CANONICAL_PATH=canonical_path)
            exec(compile(controller,str(controller_path),'exec'),namespace)
            # Recompute every original HIA source inverse as well.
            package=FrozenPath(index['candidate_root']+'/source/tools/current_runtime/typed_clone_v4')
            composer=load(package/'compose.py','portable2732_source_composer')
            source,admission=composer.compose(FrozenPath(index['candidate_root']+'/parent2696.hepta'))
            need(hashlib.sha256(source).hexdigest()==index['source'] and admission['complete_parent_inverse'] and admission['functions']==2732,'whole current HIA source and2696 inverse')
        terminal=dict(exit_code=0,stdout_EOF=True,stderr_EOF=True,stdout=pin((portable/'stdout').read_bytes()),stderr=pin((portable/'stderr').read_bytes()))
    except BaseException as error:
        (portable/'failure.json').write_text(json.dumps(dict(type=type(error).__name__,error=str(error),traceback=traceback.format_exc()),indent=2)+'\n')
        raise
    finally:builtins.__import__=original_import
    again=json.loads((portable/'pure4-v1/complete-readback.json').read_bytes())
    need(again['cases']==4 and again['frames']==56 and again['owners']==64 and again['complete_logical_owner_bytes']==44737536
        and again['children_started']==0 and not violations,'all restored capture frames and Owners independently consumed without old-path access')
    for original,r in restored.items():
        p=Path(r['path']);need(pin(p.read_bytes())=={k:r[k] for k in ('bytes','sha256')} and stat.S_IMODE(p.stat().st_mode)==r['mode'],'every restored original byte and mode remains unchanged')
    for name,want in package_inputs.items():need(pin((o.package/name).read_bytes())==want,'all transport package bytes unchanged')
    report=dict(schema='heptatorch.cloud2732.normal4.complete-restored-pure.v1',
        status='PASS_COMPLETE_ARCHIVE_AND_INDEPENDENT_RESTORED_NORMAL4_PURE',originals=restored,
        complete_original_files=len(restored),complete_original_bytes=sum(x['bytes'] for x in restored.values()),
        unique_content_members=index['unique_content_members'],complete_original_modes=True,
        source=index['source'],native=index['native'],cases=4,frames=56,owners=64,logical_owner_bytes=44737536,
        all_four_prior_setup_failures_preserved=True,all_current_HIA_source_inverses_regenerated=True,
        independently_replayed_originals=True,old_host_path_reads=0,native_executed=False,Torch_executed=False,child_processes_started=0,
        current_pure_terminal=terminal,current_pure_report=pin((portable/'pure4-v1/complete-readback.json').read_bytes()),
        desktop48_qualification_transferred=False,
        complete_original_logical_roots_denied=sorted(original_prefixes),
        new_physical_data_roots_not_impersonating_old_roots=True)
    (o.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','complete_original_files','complete_original_bytes','unique_content_members','cases','frames','owners','logical_owner_bytes')},sort_keys=True))
if __name__=='__main__':main()

