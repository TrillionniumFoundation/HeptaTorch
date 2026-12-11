#!/usr/bin/env python3
"""Execute exact production backward closures on fixed official-reference states."""
import argparse,hashlib,importlib.util,json,re,struct,subprocess,sys,time,traceback
from pathlib import Path
PARENT='da2a9974906d5ffb55d370ad96796ab2a11c53c12420ced7e8693f4e53ef34c9'
CANDIDATE='cb8d2a9d786ef6bd3a248565c58f79da144d6b90ddabc426ce86a1648970ba8e'
GRAD_IN=108000;GRAD_OUT=104000;MARKS=112000;PAGE=8192;DATA=143824
def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def load(path,name):
    raw=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m,raw
def read(path,pin):
    raw=path.read_bytes();assert sha(raw)==pin,(str(path),sha(raw));return raw
def calls(raw):return set(n.decode() for n in re.findall(rb'"function":"([^"]+)"',raw))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workspace',type=Path,required=True);p.add_argument('--reference',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();B=a.workspace.resolve();R=B/'HeptaTorch';H=Path(__file__).resolve().parent;O=a.output.resolve();O.mkdir(exist_ok=False)
    assert sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize and 'torch' not in sys.modules
    report=dict(status='PREPARING',full_runtime_executed=False,full_autograd_qualified=False,NaN_domain_qualified=False,full_pytorch_rewrite_complete=False)
    try:
        project,project_raw=load(H.parent/'softmax_lastdim_backward_f32/project.py','backward_source_project')
        parent=read(B/'softmax-normalization-draft-v1/aggregate.hepta',PARENT)
        candidate=project.construct(parent);assert sha(candidate)==CANDIDATE and project.recover_parent(candidate)==parent
        driver=(H/'native_driver.hepta').read_bytes()
        assert re.findall(rb'(?m)^fn (\w+)\(',driver)==[b'step',b'close']
        assert calls(driver)=={'read4','put4','get4','putw','getw','back_softmax_group'}
        reference_raw=a.reference.read_bytes();reference=json.loads(reference_raw)
        assert reference['status']=='CANDIDATE_BACKWARD_CASES_EXACT' and reference['source_sha256']==CANDIDATE
        assert reference['installation_unchanged'] and reference['installed_members_checked_before_and_after']==12567
        assert reference['torch_git_version']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e' and reference['torch_cpu_capability']=='AVX2'
        assert reference['actual_candidate_HIA_backward_executed'] and reference['saved_y_from_fixed_official_forward']
        assert len(reference['cases'])==84 and all(row['bit_equal'] for row in reference['cases'])
        cases=[];frames=bytearray();reference_files={}
        def append_case(name,kind,op,n,initial,indices,expected=None):
            ident=len(cases);assert 32<=len(initial)+32<=1048576 and len(initial)%4==0
            assert struct.unpack_from('<Q',initial,0)[0]==0
            header=struct.pack('<8I',ident,1,2,1,op,len(initial),0,0)
            frame=b'HTOWNR01'+struct.pack('<Q',len(header)+len(initial))+header+initial
            offset=len(frames);frames.extend(frame)
            row=dict(name=name,kind=kind,op=op,n=n,case_id=ident,state_bytes=len(initial),input_state_sha256=sha(initial),
                frame_offset=offset,frame_bytes=len(frame),frame_sha256=sha(frame),gradient_indices=indices,
                expected_state_sha256=sha(expected) if expected is not None else None)
            cases.append((row,initial,expected))
        for row in reference['cases']:
            assert '/' not in row['name'] and row['group']==1 and row['shape']==[3,row['n']] and row['axis']==1
            source=a.reference.parent/row['name'];initial=read(source/'before-state.bin',row['before_state_sha256'])
            previous=read(source/'after-state.bin',row['after_state_sha256']);n=row['n']
            expected=bytearray(initial)
            for i,w in zip(range(n,2*n),row['official_grad_input_words']):
                struct.pack_into('<I',expected,GRAD_IN+4*i,w);expected[MARKS+i]=1
            expected=bytes(expected);assert expected==previous
            assert [struct.unpack_from('<I',initial,GRAD_OUT+4*i)[0] for i in range(3*n)]==row['grad_output_words']
            assert [struct.unpack_from('<I',initial,DATA+4096+4*i)[0] for i in range(3*n)]==row['saved_official_y_words']
            reference_files[str(source/'before-state.bin')]=sha(initial);reference_files[str(source/'after-state.bin')]=sha(previous)
            append_case(row['name'],'official_backward',row['op'],n,initial,list(range(n,2*n)),expected)
        for operator,n in [('softmax',8),('softmax',17),('log_softmax',8),('log_softmax',17)]:
            row=next(x for x in reference['cases'] if x['operator']==operator and x['family']=='zero_tiny' and x['n']==n)
            initial=bytearray(read(a.reference.parent/row['name']/'before-state.bin',row['before_state_sha256']))
            for node in (1,2):
                d=PAGE+node*672
                for off,value in ((96,n),(104,3),(128,3),(136,1),(176,0)):struct.pack_into('<Q',initial,d+off,value)
            def transpose(ws):return [ws[j*n+i] for i in range(n) for j in range(3)]
            for base,words in ((DATA,row['x_words']),(DATA+4096,row['saved_official_y_words']),(GRAD_OUT,row['grad_output_words'])):
                for i,w in enumerate(transpose(words)):struct.pack_into('<I',initial,base+4*i,w)
            append_case(f'inherited-nonlast-{operator}-{n}','inherited_non_last_axis',row['op'],n,bytes(initial),[3*i+1 for i in range(n)])
        frames=bytes(frames);assert len(cases)==88
        (O/'requests.frames.bin').write_bytes(frames)
        expected_frames=bytearray()
        for row,initial,expected in cases:
            if expected is not None:
                payload=struct.pack('<4Q',0,1,len(expected),row['case_id'])+expected
                expected_frames+=b'HTOWNS01'+struct.pack('<Q',len(payload))+payload
        (O/'expected-official.frames.bin').write_bytes(expected_frames)
        dump(O/'fixtures.json',dict(reference_report_sha256=sha(reference_raw),cases=[x[0] for x in cases],requests_sha256=sha(frames),
            expected_official_frames_sha256=sha(expected_frames),reference_files=reference_files,
            expected_state_construction='Original fixture with only official grad_input words and corresponding first-write marks replaced.'))
        build,build_raw=load(R/'tools/current_runtime/build.py','native_source_build')
        home=B/'integrated-view-saved1177/cold-v1/two-cold/native-1/toolchain'
        tools={'compiler':(home/'stack-module-compiler','b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'),
            'linker':(home/'stack-linker-session','761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e')}
        tool_snapshots={n:read(path,pin) for n,(path,pin) in tools.items()}
        versions={};states={}
        for label,source in [('parent',parent),('candidate',candidate)]:
            V=O/label;V.mkdir();definitions=project.bodies(source)
            selected=calls(driver);pending=set(selected)
            while pending:
                name=pending.pop();assert name in definitions,name
                added=calls(definitions[name])-selected;pending|=added;selected|=added
            required={'back_softmax_group','tget','dptr','soft_index','so_storage_live','gadd','incoming_gadd'}
            assert required<=selected
            unit=b'hia-asm.v1 hepta.hia.program.v8 actual_backward_fixture\nexports(step,close)\n'+driver+b''.join(body for name,body in definitions.items() if name in selected)
            assert calls(unit)<=selected and len(re.findall(rb'(?m)^fn ',unit))==len(selected)+2
            build.parse_source(unit,unit=True);(V/'kernels.hepta').write_bytes(unit)
            commands=[]
            def execute(executable,payload,name,timeout):
                started=time.monotonic()
                try:r=subprocess.run([str(executable)],input=payload,capture_output=True,env={'PATH':''},cwd=V,timeout=timeout)
                except subprocess.TimeoutExpired as e:
                    (V/(name+'.stdout')).write_bytes(e.stdout or b'');(V/(name+'.stderr')).write_bytes(e.stderr or b'')
                    dump(V/(name+'.json'),dict(argv=[str(executable)],timed_out=True,stdout_EOF=False,stderr_EOF=False,elapsed_seconds=time.monotonic()-started));raise
                (V/(name+'.stdout')).write_bytes(r.stdout);(V/(name+'.stderr')).write_bytes(r.stderr)
                receipt=dict(argv=[str(executable)],environment={'PATH':''},exit_code=r.returncode,timed_out=False,stdout_EOF=True,stderr_EOF=True,
                    stdout_bytes=len(r.stdout),stderr_bytes=len(r.stderr),stdout_sha256=sha(r.stdout),stderr_sha256=sha(r.stderr),elapsed_seconds=time.monotonic()-started)
                dump(V/(name+'.json'),receipt);commands.append(receipt);assert r.returncode==0 and not r.stderr,receipt
                return r.stdout
            obj=execute(tools['compiler'][0],unit,'compile',240);assert obj[:4]==b'\x7fELF';(V/'kernels.o').write_bytes(obj)
            request=b'HIACGS01'+struct.pack('<3Q',1,4,0)+b'step'+struct.pack('<Q',len(obj))+obj
            (V/'link.request.bin').write_bytes(request)
            image=execute(tools['linker'][0],request,'link',240);assert image[:4]==b'\x7fELF'
            executable=V/'backward-kernels';executable.write_bytes(image);executable.chmod(0o500)
            output=execute(executable,frames,'execute',300)
            (V/'responses.frames.bin').write_bytes(output)
            results=[];at=0;state_rows={}
            for row,initial,expected in cases:
                assert output[at:at+8]==b'HTOWNS01' and at+16<=len(output),(label,row['name'],at)
                size=struct.unpack_from('<Q',output,at+8)[0];assert size==32+len(initial) and at+16+size<=len(output)
                payload=output[at+16:at+16+size];at+=16+size
                error,returned,state_size,ident=struct.unpack_from('<4Q',payload)
                assert (error,returned,state_size,ident)==(0,1,len(initial),row['case_id']),(label,row['name'],error,returned,state_size,ident)
                state=payload[32:];assert len(state)==len(initial) and struct.unpack_from('<Q',state,0)[0]==0
                indices=row['gradient_indices'];allowed=set()
                for i in indices:allowed.update(range(GRAD_IN+4*i,GRAD_IN+4*i+4));allowed.add(MARKS+i)
                differences=[i for i,(a,b) in enumerate(zip(initial,state)) if a!=b];assert all(i in allowed for i in differences)
                assert [state[MARKS+i] for i in range(3*row['n'])]==[int(i in indices) for i in range(3*row['n'])]
                native_words=[struct.unpack_from('<I',state,GRAD_IN+4*i)[0] for i in indices]
                exact=(state==expected) if expected is not None else None
                if expected is not None:
                    expected_words=[struct.unpack_from('<I',expected,GRAD_IN+4*i)[0] for i in indices]
                    mismatches=[i for i,(x,y) in enumerate(zip(native_words,expected_words)) if x!=y]
                else:expected_words=None;mismatches=None
                results.append(dict(**row,error_word=error,kernel_return=returned,whole_state_exact=exact,
                    actual_state_sha256=sha(state),actual_grad_words=native_words,expected_grad_words=expected_words,
                    differing_gradient_indices=mismatches,only_gradient_and_marks_changed=True,all_marks_correct=True))
                state_rows[row['name']]=state
            assert at==len(output)
            entry=dict(source_sha256=sha(source),native_sha256=sha(image),native_bytes=len(image),unit_source_sha256=sha(unit),object_sha256=sha(obj),
                production_functions={name:sha(definitions[name]) for name in sorted(selected)},production_bodies_unchanged=True,
                no_production_function_stubs=True,transport_only_extra_functions=['step','close'],cases=results,frames=len(results),
                official_whole_state_exact=sum(r['kind']=='official_backward' and r['whole_state_exact'] for r in results),commands=commands)
            dump(V/'report.json',entry);versions[label]=entry;states[label]=state_rows
            print(json.dumps(dict(label=label,production_functions=len(selected),frames=len(results),official_whole_state_exact=entry['official_whole_state_exact'],native_sha256=sha(image))),flush=True)
        assert versions['candidate']['official_whole_state_exact']==84
        assert versions['parent']['official_whole_state_exact']<84
        inherited=[]
        for row,_,_ in cases:
            if row['kind']=='inherited_non_last_axis':
                astate=states['parent'][row['name']];bstate=states['candidate'][row['name']]
                assert astate==bstate;inherited.append(dict(name=row['name'],whole_native_state_equal=True,parent_after_sha256=sha(astate),candidate_after_sha256=sha(bstate),official_non_last_axis_correctness_claimed=False))
        for n,(path,pin) in tools.items():assert read(path,pin)==tool_snapshots[n]
        for path,pin in reference_files.items():assert sha(Path(path).read_bytes())==pin
        assert a.reference.read_bytes()==reference_raw and (H/'native_driver.hepta').read_bytes()==driver
        assert project.construct(parent)==candidate and project.recover_parent(candidate)==parent
        report.update(status='PASS_NATIVE_BACKWARD_84_OFFICIAL_WHOLE_STATES_AND_4_INHERITED_CONTROLS',
            source_sha256=sha(candidate),parent_source_sha256=sha(parent),reference_report_sha256=sha(reference_raw),
            driver_sha256=sha(driver),script_sha256=sha(Path(__file__).read_bytes()),build_helper_sha256=sha(build_raw),project_script_sha256=sha(project_raw),
            native_executed=True,actual_production_backward_callers=True,real_descriptor_storage_gadd_incoming_gadd=True,
            no_production_stubs=True,frames_per_image=len(cases),candidate_official_whole_state_exact=84,
            parent_official_whole_state_exact=versions['parent']['official_whole_state_exact'],inherited_non_last_axis=inherited,
            all_fixture_non_gradient_bytes_unchanged=True,all_gradient_marks_correct=True,full_streams_consumed=True,all_bound_inputs_unchanged=True,
            images={k:{f:v[f] for f in ('source_sha256','native_sha256','native_bytes','unit_source_sha256','object_sha256')}|{'production_function_count':len(v['production_functions'])} for k,v in versions.items()})
        dump(O/'report.json',report);print(json.dumps({k:v for k,v in report.items() if k!='inherited_non_last_axis'},sort_keys=True),flush=True)
    except BaseException as e:
        report.update(status='FAILED',exception_type=type(e).__name__,exception=str(e),traceback=traceback.format_exc());dump(O/'failure.json',report);raise
if __name__=='__main__':main()
