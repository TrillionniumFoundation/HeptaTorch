#!/usr/bin/env python3
"""Independently replay the original source, ELF and stack computations on archived bytes."""
import argparse,ast,hashlib,json,struct,sys,time,types,zipfile,zlib
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise AssertionError(message)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def unique(rows):
    r={}
    for k,v in rows:need(k not in r,'duplicate JSON key');r[k]=v
    return r
def parse(b):return json.loads(b,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('nonfinite JSON')))
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return{k:r[k]for k in('bytes','sha256')}
def put(root,name,raw):
    p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(raw)
    need(p.read_bytes()==raw,'complete independent result readback')
    return dict(path=str(p),**pin(raw))
def module(raw,name,path):
    m=types.ModuleType(name);m.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__)
    return m
class ArchivePath:
    def __init__(self,archive,name):self.archive=archive;self.name=str(PurePosixPath(name))
    def __truediv__(self,p):return ArchivePath(self.archive,self.name+'/'+str(p))
    def __str__(self):return self.name
    def is_symlink(self):
        need(self.name in self.archive.names or any(x.startswith(self.name+'/')for x in self.archive.names),'declared archive source path')
        return False
class Archive:
    def __init__(self,z,manifest,root):self.z=z;self.rows=manifest['members'];self.names=set(self.rows);self.root=root;self.aliases={};self.relocations={}
    def raw(self,n):
        need(n in self.rows,'complete ZIP member: '+n);b=self.z.read(n);need(pin(b)==ident(self.rows[n]),'whole ZIP row: '+n);return b
    def doc(self,n):return parse(self.raw(n))
    def member(self,path):
        p=PurePosixPath(path);r=PurePosixPath(self.root)
        need(p.is_absolute()and p.is_relative_to(r)and '..'not in p.parts,'exact archived absolute locator')
        return p.relative_to(r).as_posix()
    def read(self,row):
        if row['path']in self.aliases:b=self.aliases[row['path']]
        elif row['path']in self.relocations:b=self.raw(self.relocations[row['path']])
        else:b=self.raw(self.member(row['path']))
        need(pin(b)==ident(row),'exact recorded row bytes');return b
def inflate(packed,expected):
    d=zlib.decompressobj();raw=d.decompress(packed,expected['bytes']+1)
    need(d.eof and not d.unused_data and not d.unconsumed_tail and len(raw)==expected['bytes'],'one bounded complete zlib stream')
    need(pin(raw)==expected,'complete decoded proof SHA');raw.decode('utf-8','strict')
    return raw
def original_header(machine_raw,supervisor_raw,supervisor_path):
    names=('need','pin','original_header_helper')
    tree=ast.parse(machine_raw);selected=[]
    for name in names:
        nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==name]
        need(len(nodes)==1,'original machine helper');selected+=nodes
    m=types.ModuleType('_independent_original_header_loader')
    m.__dict__.update(ast=ast,types=types,hashlib=hashlib,json=json,struct=struct)
    exec(compile(ast.Module(body=selected,type_ignores=[]),'<unchanged-original-machine-functions>','exec',dont_inherit=True,optimize=0),m.__dict__)
    return m.original_header_helper(supervisor_raw,supervisor_path)
def replay(A,label,package,nstage,mstage,out,M,inspector,machine_raw,header_raw):
    S=A.doc(nstage+'/result/REPORT.json');R=A.doc(mstage+'/result/REPORT.json')
    req=A.doc(nstage+'/result/REQUEST.json');J=A.doc(nstage+'/result/cold/build.json')
    profile=A.doc(package+'/PROFILE.json');limits=profile['original14_limits']
    need(limits==M.LIMITS and len(limits)==14,'all original14 limits')
    need(S['status']=='PASS_CI_FRESH_ORIGINAL65_BUILD'and R['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY','actual successful independent65 and64 stages')
    need(S['historical_H_job_completion_claimed']is R['historical_H_job_completion_claimed']is False
         and S['full_SOURCE_admission']is R['full_SOURCE_admission']is None,'no inherited H or fullSOURCE qualification')
    need(J['status']=='PASS_NATIVE_BUILD_ONLY'and J['objects_reused']is False and J['all_inputs_unchanged']is True
         and J['limits']==limits and len(J['units'])==64 and len(J['processes'])==65,'all64 fresh objects and65 original records')
    files=profile['files'];need(len(files)==110,'complete source110')
    for role,count in(('source82',82),('client14',14),('canonical-client14',14)):
        expected={n:ident(v)for n,v in files.items()if n.startswith(role+'/')}
        actual={n[len(package)+1:]:ident(v)for n,v in A.rows.items()if n.startswith(package+'/'+role+'/')}
        need(len(expected)==count and actual==expected,'complete closed source role: '+role)
    source_locator_mapping={}
    need(PurePosixPath(req['package']).is_absolute()and '..'not in PurePosixPath(req['package']).parts,'recorded exact original source root')
    for name,row in files.items():
        target=package+'/'+name;need(pin(A.raw(target))==ident(row),'all110 exact bytes')
        original=req['package']+'/'+name
        need(original not in A.relocations or A.relocations[original]==target,'one explicit source locator relation')
        A.relocations[original]=target;source_locator_mapping[original]=dict(archive_member=target,**ident(row))
    source_root=package+'/source82/tools/current_runtime/source'
    manifest_raw=A.raw(source_root+'/manifest.json');manifest=parse(manifest_raw)
    def bind(path,expected=None):
        n=str(path);b=A.raw(n)
        if expected is not None:need(pin(b)['sha256']==expected,'manifest exact source identity')
        return b
    runtime,checked,summary=M.check_sources(manifest,ArchivePath(A,source_root),bind)
    need(len(checked)==64 and all(J[k]==v for k,v in summary.items()),'entire original source parser, ABI and module DAG')
    need(summary==R['source_summary'],'actual machine source summary fully equal')
    cold=nstage+'/result/cold';cold_abs=A.root+'/'+cold
    need(A.raw(cold+'/manifest.json')==manifest_raw and A.raw(cold+'/runtime.hepta')==runtime,'complete cold original source snapshots')
    proofrow=R['complete_machine_proof'];packed=A.read(proofrow['compressed']);decoded=inflate(packed,proofrow['decoded']);proof=parse(decoded)
    need(proof['original_limits']==limits and proof['original_processes']==J['processes']
         and S['preserved_original_process_records']==J['processes']and len(proof['units'])==64,'complete proof original process and unit population')
    children=[dict(executable=cold_abs+'/toolchain/'+('stack-module-compiler'if i<64 else'stack-linker-session'),
       argv=[cold_abs+'/toolchain/'+('stack-module-compiler'if i<64 else'stack-linker-session')],cwd=cold_abs,env={'PATH':''})for i in range(65)]
    need(S['children']==proof['runtime_observed_children']==children,'all65 actual argv/executable/cwd/env')
    views=[];objects=[];unitrows=[];totalcounts=dict(functions=0,blocks=0,instructions=0);imported=0
    for i,((entry,source,parsed),unit,process,saved)in enumerate(zip(checked,J['units'],J['processes'][:64],proof['units'])):
        name=entry['name'];need(name==unit['name']==process['name']==saved['name'],'complete unit ordering')
        need(process['started']is True and process['exit_code']==0 and process['stdout_EOF']is process['stderr_EOF']is True
             and not process.get('timed_out',False),'all original compiler terminals')
        need(pin(source)==dict(bytes=process['input_bytes'],sha256=process['input_sha256'])
             and unit['source_sha256']==pin(source)['sha256'],'whole compiler input')
        need(A.raw(cold+'/'+name+'.hepta')==source==A.read(saved['original_source'])==A.read(saved['cold_source']),'all source bytes and actual locators')
        obj=A.raw(cold+'/'+name+'.o')
        need(pin(obj)==dict(bytes=unit['object_bytes'],sha256=unit['object_sha256'])
             ==dict(bytes=process['stdout_bytes'],sha256=process['stdout_sha256'])
             ==ident(saved['object'])and len(obj)<=limits['object_bytes'],'full compiler output/object limit')
        need(obj[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<HH',obj,16)==(1,62),'original ELF REL machine')
        need(A.raw(cold+'/'+name+'.stderr')==b''and process['stderr_bytes']==0 and process['stderr_sha256']==pin(b'')['sha256'],'full empty stderr')
        counts={k:parsed[k]for k in totalcounts}
        need(counts==saved['counts']and all(unit[k]==v for k,v in counts.items()),'all original parsed unit counts')
        for k,v in counts.items():totalcounts[k]+=v
        imports=set(parsed['imports']);count=sum(t.decode()in imports for t in M.CALL.findall(source));imported+=count
        need(count==saved['imported_call_occurrences'],'whole imported call count')
        view=inspector.inspect(source,obj);need(view==saved['decoded'],'all source calls and actual decoded machine frames: '+name)
        views.append(view);objects.append(obj);unitrows.append(dict(name=name,source=pin(source),object=pin(obj),functions=view['function_count'],decoded_frame_checks=True))
    budget=inspector.longest(views)
    need(budget==proof['complete_stack'],'every complete function path and original maximum')
    need(budget['maximum_path_bytes']<=limits['stack_path_bytes']and budget['required_stack_bytes']<=limits['stack_bytes']
         and budget['reserved_helper_and_startup_bytes']==limits['stack_reserve_bytes'],'original stack limits')
    need(totalcounts==R['whole_machine_counts']and imported==R['imported_call_occurrences'],'entire machine counts')
    link=b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step'+b''.join(struct.pack('<Q',len(o))+o for o in objects)
    need(len(link)<=limits['link_bytes']and A.raw(cold+'/link.request.bin')==link
         and pin(link)==proof['complete_link_payload'],'complete original64 link request')
    lp=J['processes'][-1];need(lp['name']=='link'and lp['started']is True and lp['exit_code']==0
         and lp['stdout_EOF']is lp['stderr_EOF']is True and not lp.get('timed_out',False)
         and pin(link)==dict(bytes=lp['input_bytes'],sha256=lp['input_sha256']),'actual original linker input and terminal')
    image=A.raw(cold+'/heptatorch');imagepin=pin(image)
    need(imagepin==ident(S['native'])==ident(R['native'])==ident(proof['native'])
         ==dict(bytes=lp['stdout_bytes'],sha256=lp['stdout_sha256'])
         ==dict(bytes=J['native_bytes'],sha256=J['native_sha256']),'entire actual native output')
    need(image[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<HH',image,16)==(2,62)
         and len(image)<=limits['image_bytes']and A.raw(cold+'/link.stderr')==b'','original ELF executable and16MiB bound')
    product=parse(A.read(S['product_readback']))
    need(product['children']==children and product['all65_original_records']==J['processes']
         and product['link_payload']==pin(link)and ident(product['native'])==imagepin,'whole actual65 product readback')
    expected_products=[dict(name=e['name'],source=pin(s),object=pin(o),stderr=pin(b''))for(e,s,_),o in zip(checked,objects)]
    need(product['units']==expected_products,'all64 complete product rows')
    for field,name in(('compiler','stack-module-compiler'),('linker','stack-linker-session')):
        raw=A.read(dict(path=req[field],**profile['toolchain'][field]))
        need(A.raw(cold+'/toolchain/'+name)==raw,'entire fixed tool snapshot')
    # Re-execute the original complete startup/header VM with exact archived source inputs.
    supervisor=A.raw(nstage+'/result/CONTROLLER.py')
    H=original_header(machine_raw,supervisor,req['controller']['path'])
    toolroot=str(PurePosixPath(req['linker']).parent)
    fixed={
      'header_parent_source':dict(path=toolroot+'/sources/parent-linker.hepta',bytes=307129,sha256='cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c'),
      'header_candidate_source':dict(path=toolroot+'/sources/candidate-linker.hepta',bytes=309879,sha256='0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0'),
      'header_source_derivation':dict(path=toolroot+'/sources/page_stack_source.py',bytes=7824,sha256='d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c'),
      'header_model':dict(path=str(PurePosixPath(req['controller']['path']).with_name('CHECK_COMPLETE_ORIGINAL_HEADER.py')),**pin(header_raw))}
    A.aliases[fixed['header_model']['path']]=header_raw
    H.FRESH_STARTUP_FROZEN=fixed;H.EXPECTED_FILES={'PARENT_SOURCE.hepta':ident(fixed['header_parent_source']),'CANDIDATE_SOURCE.hepta':ident(fixed['header_candidate_source']),'page_stack_source.py':ident(fixed['header_source_derivation'])}
    startup=H.fresh_image_stack(A.read,fixed,image,budget['maximum_path_bytes'],budget['required_stack_bytes'])
    startup_raw=A.read(S['complete_current_image_startup_stack'])
    need(enc(startup)==startup_raw and startup==proof['complete_current_startup'],'complete startup result and all original VM records byte-identical')
    details=dict(exact_source_locator_mapping=source_locator_mapping,source_summary=summary,all64_units=unitrows,complete_stack=budget,all65_observed_children=children,original_limits=limits,complete_startup=startup,native=imagepin,decoded_proof=pin(decoded))
    drow=put(out,label+'/COMPLETE_MACHINE_REPLAY.json',enc(details))
    return dict(label=label,status='PASS_COMPLETE_ORIGINAL_SOURCE64_MACHINE_STACK_REPLAY',source_functions=summary['functions'],units=64,function_paths=len(budget['per_function_path_bytes']),original_children=65,native=imagepin,image_headroom_bytes=limits['image_bytes']-len(image),maximum_path_bytes=budget['maximum_path_bytes'],required_stack_bytes=budget['required_stack_bytes'],all14_original_limits=True,whole_proof=pin(decoded),details=drow,header_model_exact_local_alias=fixed['header_model'],new_native_started=False)
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--zip',type=Path,required=True);ap.add_argument('--manifest',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated pure replay')
    need(not a.output.exists(),'fresh machine replay output');a.output.mkdir();start=time.monotonic()
    fixed={'build.py':(18797,'1c3f8d451bd862dc852b48d68e7bce8694ab462c5eb9e4209f5e1fff9395d717'),'inspect_stack.py':(4962,'71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'),'current110_machine64.py':(42267,'0301168f3872e660b241867c6f79d4e309f122bd44947ebe9a696e10d61bdb97'),'CHECK_COMPLETE_ORIGINAL_HEADER.py':(24974,'039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c')}
    inputs={}
    for n,(size,sha)in fixed.items():
        b=(HERE/'inputs'/n).read_bytes();need(pin(b)==dict(bytes=size,sha256=sha),'entire original helper: '+n);inputs[n]=b
    M=module(inputs['build.py'],'_original_builder',HERE/'inputs/build.py');inspector=module(inputs['inspect_stack.py'],'_original_inspector',HERE/'inputs/inspect_stack.py')
    manifest=parse(a.manifest.read_bytes())
    with zipfile.ZipFile(a.zip)as z:
        collector=parse(z.read('_capacity-collection/REPORT.json'))
        need(collector['head']=='b6bbc25ef118ae630be1dc510a77444eba1cb8a6'and int(collector['run_id'])==52901716347,'exact actual repaired run')
        A=Archive(z,manifest,collector['root']);result=[]
        for args in [('baseline','restored','native','machine'),('candidate','capacity-prepare/result/package','capacity-native','capacity-machine')]:
            result.append(replay(A,*args,a.output,M,inspector,inputs['current110_machine64.py'],inputs['CHECK_COMPLETE_ORIGINAL_HEADER.py']))
    report=dict(schema='r56.capacity.repaired.independent-machine-replay.v1',status='PASS_BOTH_COMPLETE_ORIGINAL_MACHINE_REPLAYS',results=result,elapsed_seconds=time.monotonic()-start,original_computations_unmodified=True,new_native_processes_started=False,full_SOURCE_admission=None)
    row=put(a.output,'REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],report=row,results=[{k:v for k,v in r.items()if k in('label','units','function_paths','native','image_headroom_bytes','maximum_path_bytes','required_stack_bytes')}for r in result]),sort_keys=True))
if __name__=='__main__':main()
