"""Restore C source bytes from a verified E-first inverse and admit them anew."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,stat,sys

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
INPUTS={}
def read(p):
    p=Path(p).resolve(strict=True);s=p.stat();b=p.read_bytes();t=p.stat()
    assert stat.S_ISREG(s.st_mode) and (s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns)
    assert str(p)not in INPUTS or INPUTS[str(p)]==pin(b)
    INPUTS[str(p)]=pin(b);return b
def write(p,b):
    if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2)+'\n').encode()
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(b)
    assert p.read_bytes()==b
def main():
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    p=argparse.ArgumentParser(allow_abbrev=False)
    for n in('e-first','c-index','runtime','full-source','parent-reconstruction','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();index=json.loads(read(a.c_index));wanted={r['path']:r for r in index['members']}
    e_report=json.loads(read(a.e_first/'source-report.json'))
    runtime=read(a.runtime);full=read(a.full_source)
    assert pin(runtime)==dict(bytes=11856163,sha256='926250861e2ee4ec96d0abd0ec469e83229fd713c7d088dd06599d9ce015f4b8')
    assert pin(full)==dict(bytes=12997142,sha256='d1caba58814172741d56c96c827c67a840384fe3e3ce3e68a91db5b553c0f55e')
    certificate=json.loads(read(a.parent_reconstruction));assert certificate['source']==pin(runtime)and certificate['full_source']==pin(full)and certificate['status']=='PASS_EXACT_C_SOURCE_RECONSTRUCTION'
    parser=read(a.e_first/'sources/current-support-parser.py')
    assert pin(parser)==e_report['parser_derivation']['after']
    P=importlib.util.module_from_spec(importlib.util.spec_from_file_location('recovered_C_parser',a.e_first/'sources/current-support-parser.py'))
    exec(compile(parser,'current-support-parser.py','exec'),P.__dict__)
    parsed=P.parse_source(runtime);full_parsed=P.parse_source(full)
    assert parsed['functions']==3745 and full_parsed['functions']==3949
    assert all(full_parsed['definitions'][n]==b for n,b in parsed['definitions'].items())
    a.output.mkdir(parents=True,exist_ok=False)
    members=[]
    def original_member(rel,raw):
        row=wanted['artifact-0/'+rel]
        assert pin(raw)=={k:row[k]for k in('bytes','sha256')},rel
        write(a.output/rel,raw);(a.output/rel).chmod(row['mode'])
        members.append(dict(path=rel,mode=row['mode'],**pin(raw)))
    original_member('runtime.hepta',runtime);original_member('full-aggregate.hepta',full)
    original_member('sources/current-support-parser.py',parser)
    old_manifest=json.loads(read(a.e_first/'manifest.json'))
    manifest=dict(schema=old_manifest['schema'],name='f64_strided_view_native_v1',runtime=dict(path='runtime.hepta',sha256=pin(runtime)['sha256'],**{k:parsed[k]for k in('functions','blocks','instructions')}),units=[])
    for row in old_manifest['units']:
        name=row['name'];inverse=a.e_first/'unit-inverses'/(name+'.original.hepta')
        path=inverse if name in ('scan3920v1_03','scan3920v1_18')else a.e_first/row['path']
        raw=read(path);original_member('units/'+name+'.hepta',raw)
        manifest['units'].append(dict(name=name,path='units/'+name+'.hepta',sha256=pin(raw)['sha256']))
    assert len(manifest['units'])==31
    manifest_raw=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode()
    original_member('manifest.json',manifest_raw)
    checked,units,admitted=P.check_sources(manifest,a.output,lambda path,wanted=None:read(path))
    assert checked==runtime and len(units)==31
    for path,wanted_pin in list(INPUTS.items()):assert pin(Path(path).read_bytes())==wanted_pin
    report=dict(schema='heptatorch.recovered-C-source.fresh-admission.v1',status='PASS_COMPLETE_SOURCE_INVERSES_AND_31_UNIT_ADMISSION',source=pin(runtime),full_source=pin(full),projected_functions=parsed['functions'],full_functions=full_parsed['functions'],parser_derivation=e_report['parser_derivation'],limits=e_report['limits'],source_admission=admitted,inputs=INPUTS,original_C_functional_source_members_exact=members,original_C_manifest_exact=True,original_C_source_report_restored=False,fresh_current_admission=True,parent_reconstruction=certificate,native_executed=False,old_physical_qualification_transferred=False)
    write(a.output/'source-report.json',report)
    print(json.dumps({k:report[k]for k in('schema','status','source','full_source','original_C_manifest_exact','original_C_source_report_restored','fresh_current_admission','native_executed')},sort_keys=True),flush=True)

if __name__=='__main__':main()
