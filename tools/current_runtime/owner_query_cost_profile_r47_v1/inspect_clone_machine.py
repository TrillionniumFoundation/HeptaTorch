"""Recheck object-local clone and allocation instructions; no linked PC map."""
import argparse, hashlib, json, re, struct, subprocess, types
from pathlib import Path

def pin(raw): return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def main():
    ap=argparse.ArgumentParser()
    for name in ('source-root','cold','inspector','output'): ap.add_argument('--'+name,required=True,type=Path)
    a=ap.parse_args(); a.output.mkdir(exist_ok=False)
    raw=a.inspector.read_bytes()
    assert pin(raw)['sha256']=='71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'
    module=types.ModuleType('original_inspector');exec(compile(raw,str(a.inspector),'exec'),module.__dict__)
    native=pin((a.cold/'heptatorch').read_bytes())
    assert native['sha256']=='83e04701393b98eb0508c4583aafdd7b42d2bea6f56660155e6612f3974668ab'
    report={'schema':'r47.clone-object-inspection.v1','native':native,'inspector':pin(raw),'units':{},'snippets':{},
            'scope':'Object-relative offsets only; no final linked PC map or sampled time attribution.'}
    def save(name,obj,start,end,code):
        argv=['objdump','-d','--start-address='+str(start),'--stop-address='+str(end),str(obj)]
        text=subprocess.check_output(argv)
        (a.output/(name+'.bin')).write_bytes(code);(a.output/(name+'.objdump.txt')).write_bytes(text)
        report['snippets'][name]={'machine':pin(code),'disassembly':pin(text),'objdump_argv':argv,'text_offset':start}
        return text
    for unit,name in [('scan3920v1_28','clone_state'),('owners','make_trial')]:
        source=(a.source_root/'units'/(unit+'.hepta')).read_bytes();assert source==(a.cold/(unit+'.hepta')).read_bytes()
        obj=a.cold/(unit+'.o');raw=obj.read_bytes();d=module.inspect(source,raw)
        row=next(r for r in d['records'] if r['name']==name);start=row['offset'];end=start+row['size']
        code=raw[d['text_at']+start:d['text_at']+end]
        report['units'][unit]={'source':pin(source),'object':pin(raw),'text_at':d['text_at'],'record':row,'all_local_calls_and_frames_checked':True}
        text=save(name,obj,start,end,code)
        if name=='clone_state':
            assert len(re.findall(rb'\brep movsb\b',text))==2
            report['snippets'][name]['rep_movsb_count']=2
        else:
            pattern=bytes.fromhex('48bf0100000000000000e8');assert code.count(pattern)==1
            at=code.index(pattern);target=start+at+15+struct.unpack_from('<i',code,at+11)[0]
            assert target>end
            begin=d['text_at']+target;finish=raw.index(bytes.fromhex('4831c0c3'),begin)+4
            text=save('allocator',obj,target,finish-d['text_at'],raw[begin:finish])
            assert b'$0x9,%rax' in text and b'$0x22,%r10' in text and len(re.findall(rb'\bsyscall\b',text))==1
            report['snippets']['allocator']['observed_machine_constants']={'syscall_number':9,'protection':3,'flags':34}
    (a.output/'REPORT.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({'native':native,'snippets':list(report['snippets'])}))

if __name__=='__main__':main()
