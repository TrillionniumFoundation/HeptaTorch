"""Independently read MSE v3r1 source, exact inverse and all 66 cold products.

No compiler, linker, native tensor program or Torch is executed. The pinned
builder is imported under a non-main name only for parse_source/check_sources;
the pinned inspector reads the existing objects. Outputs have new identities.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import time
import types

PRODUCTION = Path('/var/tmp/HeptaTorch-root-env6-mse93-v1/production-v3r1')
BASIS = Path('/var/tmp/HeptaTorch-root-env6-loadstate286-v1/primary-entry-v1/replay/basis/candidate')
FUNCTION = 'scanpartial_v1_previous_incoming_describe'
UNIT = 'scan3920v1_14'
PINS = {
 'runtime': (12347157, '320f441170fb16746b6550c1e04ca1ab1a500603f2819de8406412781dbc74af'),
 'basis_runtime': (12347960, '6120f4f22f1cf22a50db53d165390e4193597d3645408caf6bfcdf6dc7672066'),
 'manifest': (5764, '9e52bf4ccc4e873ff7e6e6b4e28a31368056324b9a9af98a84fc10d9f2cf9b1f'),
 'basis_manifest': (6419, '897a07f5d0e4e5ce80ce5e311f3f3658cb992a8b0e464464b406d746b5b6a24d'),
 'image': (14278656, 'fc8f021dc32e69b027fa4f63d6e97f807585070e1f5a629688d686e5804a9ecd'),
 'build': (48472, 'a3901fa44896914cd9dc3def09b9f19b7c29b573f8935bd9f014d488d8a798b2'),
 'builder': (18797, '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'),
 'inspector': (4962, '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'),
 'before': (3870, 'b73d66c366cbfd17029467b5b16b986e01e290ed179c283738e161ba03e9e05c'),
 'after': (3067, '58ab935bb87dfc02d03f6a2e66a2554f72dbad3c23765121d79d627712997d78'),
 'source_proof': (24835, 'ce168459227d39dc63d79a9bb56bb0c051c4ad8e5fd36c4391505dfd6910cf0e'),
 'axis_reader': (12959, '3351ecb35c04062f16750f3a3749fc59ad9c486c80c87b99e0338ac25d59c90d'),
}
LIMITS = {'source_bytes':1048576,'object_bytes':1048576,'functions':256,
 'blocks':2560,'blocks_per_function':256,'instructions':8192,'parameters':16,
 'results':3,'objects':64,'link_bytes':33554432,'image_bytes':16777216,
 'stack_path_bytes':8384512,'stack_bytes':8388608,'stack_reserve_bytes':4096}
PHYSICAL_FIELDS = ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')

def pin(raw):
    return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

def encoded(obj):
    return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def physical(path):
    s=path.lstat()
    assert stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink==1, str(path)
    return [getattr(s,k) for k in PHYSICAL_FIELDS]

def save(path, obj):
    with path.open('xb') as f:
        f.write(encoded(obj)); f.flush(); os.fsync(f.fileno())

def deny_execution(event, args):
    if event in {'subprocess.Popen','os.system','os.posix_spawn','os.exec','os.fork','os.forkpty','pty.spawn'}:
        raise RuntimeError('read-only MSE checker cannot execute processes: '+event)
    if event=='import' and args and str(args[0]).split('.')[0]=='torch':
        raise RuntimeError('read-only MSE checker cannot import Torch')

# Explicit path/identity adapter; source and product gates remain unchanged.
HISTORICAL_CHECKER = PRODUCTION.parent/'scan-verify-mse-products-v1.py'
HISTORICAL_INPUTS = PRODUCTION.parent/'scan-independent-products-v2/inputs.json'
HISTORICAL_INPUTS_PIN = (71365, 'c04c1e0e6a09cdb0d3bdfd2802a3678f03c46391b4e25de2806aebac2b631ef8')
HISTORICAL_CHECKER_PIN = (20132, 'd8cb033be1a0260c8834cd40b8e94a8f2503e54d1b35fbeae0c6e10912ffbc46')
MANIFEST_PHYSICAL_FIELDS = PHYSICAL_FIELDS + ('st_uid','st_gid')

class PortableIdentity:
    def __init__(self, manifest_path, production, basis):
        self.aux = {}; self.used = {}; self.by_source = {}; self.by_current = {}
        self.manifest_path = Path(manifest_path).resolve(strict=True)
        raw = self.read_aux(self.manifest_path, 'identity_manifest')
        self.manifest_pin = pin(raw)
        value = json.loads(raw, object_pairs_hook=self.unique_object)
        assert isinstance(value, dict) and isinstance(value.get('files'), list)
        assert isinstance(value.get('restore_root'), str)
        self.restore_root = Path(value['restore_root']).resolve(strict=True)
        assert self.restore_root.is_dir()
        assert production.is_relative_to(self.restore_root) and basis.is_relative_to(self.restore_root)
        for row in value['files']:
            assert isinstance(row, dict)
            assert all(k in row for k in ('source','path','bytes','sha256','mode','physical'))
            src = row['source']; rel = row['path']
            assert isinstance(src, str) and Path(src).is_absolute() and str(Path(src)) == src and '..' not in Path(src).parts
            assert isinstance(rel, str) and rel and '\\' not in rel
            q = PurePosixPath(rel)
            assert q.parts and not q.is_absolute() and str(q) == rel and '..' not in q.parts and '.' not in q.parts
            assert type(row['bytes']) is int and row['bytes'] >= 0
            assert isinstance(row['sha256'], str) and re.fullmatch('[0-9a-f]{64}', row['sha256'])
            assert type(row['mode']) is int and 0 <= row['mode'] <= 0o7777
            ph = row['physical']
            assert isinstance(ph, dict) and set(ph) == set(MANIFEST_PHYSICAL_FIELDS)
            assert all(type(ph[k]) is str and str(int(ph[k])) == ph[k] and int(ph[k]) >= 0 for k in ph)
            assert stat.S_ISREG(int(ph['st_mode'])) and int(ph['st_nlink']) >= 1
            assert stat.S_IMODE(int(ph['st_mode'])) == row['mode'] and int(ph['st_size']) == row['bytes']
            current = self.restore_root / rel
            assert current.is_relative_to(self.restore_root)
            assert src not in self.by_source and str(current) not in self.by_current
            self.by_source[src] = (current, row); self.by_current[str(current)] = (current, row)
        oldpath, oldrow = self.entry(HISTORICAL_INPUTS)
        oldraw = self.read_aux(oldpath, 'pinned_historical_185_input_ledger')
        assert (len(oldraw), pin(oldraw)['sha256']) == HISTORICAL_INPUTS_PIN
        assert pin(oldraw) == {k:oldrow[k] for k in ('bytes','sha256')}
        assert stat.S_IMODE(oldpath.stat().st_mode) == oldrow['mode']
        old_inputs = json.loads(oldraw, object_pairs_hook=self.unique_object)
        assert isinstance(old_inputs, list) and len(old_inputs) == 185
        self.expected = {}
        for previous in old_inputs:
            assert set(previous) == {'path','bytes','sha256','mode','physical'}
            assert previous['path'] not in self.expected
            current, row = self.entry(previous['path'])
            assert row['source'] == previous['path']
            assert {k:row[k] for k in ('bytes','sha256','mode')} == {k:previous[k] for k in ('bytes','sha256','mode')}
            assert self.historical_physical(previous['path']) == previous['physical']
            assert int(row['physical']['st_nlink']) == 1
            for original_root, restored_root in ((PRODUCTION, production), (BASIS, basis)):
                old = Path(row['source'])
                if old.is_relative_to(original_root):
                    assert current == restored_root / old.relative_to(original_root)
            self.expected[previous['path']] = previous
        assert str(HISTORICAL_CHECKER) in self.expected

    @staticmethod
    def unique_object(pairs):
        result = {}
        for k,v in pairs:
            assert k not in result, ('duplicate JSON member', k)
            result[k] = v
        return result

    @staticmethod
    def full_physical(path):
        physical(path)  # Preserve original regular/no-symlink/nlink==1 gate.
        s = path.lstat()
        return {k:str(getattr(s,k)) for k in MANIFEST_PHYSICAL_FIELDS}

    def read_aux(self, path, role):
        path = Path(path); before = self.full_physical(path); raw = path.read_bytes()
        assert self.full_physical(path) == before
        row = {'path':str(path),'role':role,**pin(raw),
               'mode':stat.S_IMODE(int(before['st_mode'])),'physical':before}
        assert str(path) not in self.aux or self.aux[str(path)] == row
        self.aux[str(path)] = row
        return raw

    def entry(self, path):
        text = str(Path(path))
        if text in self.by_source: return self.by_source[text]
        assert text in self.by_current, ('path absent from explicit identity manifest', text)
        return self.by_current[text]

    def current_path(self, path):
        return self.entry(path)[0]

    def historical_path(self, path):
        return self.entry(path)[1]['source']

    def historical_physical(self, path):
        row = self.entry(path)[1]
        return [int(row['physical'][k]) for k in PHYSICAL_FIELDS]

    def check_read(self, path, raw, before):
        current, row = self.entry(path)
        assert current == path and row['source'] in self.expected
        assert pin(raw) == {k:row[k] for k in ('bytes','sha256')}
        assert stat.S_IMODE(before[2]) == row['mode']
        actual = self.full_physical(current)
        assert [int(actual[k]) for k in PHYSICAL_FIELDS] == before
        record = {'source':row['source'],'path':str(current),**pin(raw),'mode':row['mode'],
                  'historical_physical':row['physical'],'current_physical':actual,
                  'original_seven_fields_equal':self.historical_physical(current) == before}
        assert row['source'] not in self.used or self.used[row['source']] == record
        self.used[row['source']] = record

    def complete(self, ledger, prelaunch):
        assert set(self.used) == set(self.expected) and len(self.used) == len(ledger) == 185
        assert {r['path'] for r in self.used.values()} == set(ledger)
        for record in self.used.values():
            path = Path(record['path'])
            assert self.full_physical(path) == record['current_physical']
            assert pin(path.read_bytes()) == {k:record[k] for k in ('bytes','sha256')}
        for name, record in self.aux.items():
            path = Path(name)
            assert self.full_physical(path) == record['physical']
            assert pin(path.read_bytes()) == {k:record[k] for k in ('bytes','sha256')}
        assert len(prelaunch) == 37
        same = all(self.used[r['path']]['original_seven_fields_equal'] for r in prelaunch)
        return {'schema':'heptatorch.mse.products.explicit-restored-identity.v1',
                'manifest':{'path':str(self.manifest_path),**self.manifest_pin},
                'restore_root':str(self.restore_root),'historical_input_ledger':dict(zip(('bytes','sha256'),HISTORICAL_INPUTS_PIN)),
                'original_185_complete_bytes_modes_and_seven_physical_fields_bound':True,
                'historical_full_manifest_physical_preserved':True,
                'current_identities_measured_and_unchanged':True,
                'original_37_current_physical_equal':same,
                'historical_input_count':185,'auxiliary_input_count':len(self.aux),
                'historical_reads':[self.used[k] for k in sorted(self.used)],
                'auxiliary_reads':[self.aux[k] for k in sorted(self.aux)]}


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--production',type=Path,default=PRODUCTION)
    parser.add_argument('--basis',type=Path,default=BASIS)
    parser.add_argument('--axis-reader',type=Path,required=True)
    parser.add_argument('--identity-manifest',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    root=args.production.resolve(strict=True);basis=args.basis.resolve(strict=True)
    out=args.output.resolve();assert not out.exists()
    assert root not in out.parents and basis not in out.parents
    out.mkdir(parents=True)
    sys.addaudithook(deny_execution)
    started=time.monotonic();ledger={};identity=None
    def read(path, expected=None):
        path=identity.current_path(path);before=physical(path);raw=path.read_bytes()
        assert physical(path)==before, ('changed during read',str(path))
        identity.check_read(path,raw,before)
        row={'path':str(path),**pin(raw),'mode':stat.S_IMODE(before[2]),'physical':before}
        assert str(path) not in ledger or ledger[str(path)]==row
        ledger[str(path)]=row
        if expected is not None:
            p=pin(raw)
            if isinstance(expected,str):assert p['sha256']==expected,(str(path),p,expected)
            elif isinstance(expected,tuple):assert (p['bytes'],p['sha256'])==expected,(str(path),p,expected)
            else:assert p==expected,(str(path),p,expected)
        return raw
    try:
        identity=PortableIdentity(args.identity_manifest,root,basis)
        self_raw=identity.read_aux(Path(__file__).resolve(),'portable_checker_source')
        original_self_raw=read(HISTORICAL_CHECKER,HISTORICAL_CHECKER_PIN)
        axis_raw=read(args.axis_reader.resolve(strict=True),PINS['axis_reader'])
        source=root/'candidate/tools/current_runtime/source'
        oldsource=basis/'tools/current_runtime/source'
        native=root/'cold/native';cold=root/'cold'
        builder_path=root/'candidate/tools/current_runtime/build.py'
        builder_raw=read(builder_path,PINS['builder'])
        assert builder_raw==read(basis/'tools/current_runtime/build.py',PINS['builder'])
        B=types.ModuleType('fixed_mse_read_only_builder');B.__file__=str(builder_path)
        exec(compile(builder_raw,str(builder_path),'exec'),B.__dict__)
        assert B.LIMITS==LIMITS and len(B.LIMITS)==14
        build_raw=read(native/'build.json',PINS['build']);build=json.loads(build_raw)
        proof_raw=read(root/'source-proof.json',PINS['source_proof']);proof=json.loads(proof_raw)
        assert build['status']=='PASS_NATIVE_BUILD_ONLY' and build['all_inputs_unchanged']
        for flag in ('objects_reused','historical_runtime_executed','result_executable_executed','torch_executed','runtime_qualified','full_pytorch_rewrite_complete'):
            assert build[flag] is False,flag
        assert build['limits']==proof['limits']==LIMITS
        assert proof['status']=='PASS_SINGLE_FUNCTION_MSE_CONTIGUOUS_LAYOUT_DELTA'
        assert proof['changed_functions']==[FUNCTION] and proof['unchanged_functions']==3828
        assert all(proof[k] is True for k in ('inverse_byte_exact','all_30_other_units_unchanged','all_imports_signatures_unchanged','parent_edge_and_rank_validation_preserved','no_Version_field_write_or_extra_bump'))
        assert all(proof[k] is False for k in ('native_executed','Torch_executed','source33','original35','default_changed'))
        pre=json.loads(read(cold/'inputs-before.json'));post=json.loads(read(cold/'inputs-after.json'))
        assert pre['input_count']==len(pre['inputs'])==len(build['inputs'])==37
        assert pre['limits']==LIMITS and post['all_unchanged'] and pre['inputs']==post['inputs']
        paths=[r['path'] for r in pre['inputs']];assert len(set(paths))==37 and set(paths)==set(build['inputs'])
        for row in pre['inputs']:
            path=Path(row['path']);raw=read(path,{k:row[k] for k in ('bytes','sha256')})
            assert identity.historical_physical(path)==row['physical'],('historical physical differs from manifest',str(path))
            assert build['inputs'][str(path)]==pin(raw)
        terminal=json.loads(read(cold/'terminal.json'));request=json.loads(read(cold/'request.json'))
        assert terminal['exit_code']==0 and terminal['process_stopped'] and terminal['stdout_EOF'] and terminal['stderr_EOF']
        assert not terminal['timed_out'] and terminal['all_37_inputs_unchanged']
        assert request['limits']==LIMITS and request['objects_reused'] is False and request['stdin_bytes']==0
        argv=request['argv']
        assert argv[1:4]==['-I','-S','-B'] and argv[4:]==[
            str(PRODUCTION/'candidate/tools/current_runtime/build.py'),'--manifest',str(PRODUCTION/'candidate/tools/current_runtime/source/manifest.json'),'--source-root',str(PRODUCTION/'candidate/tools/current_runtime/source'),
            '--compiler',str(PRODUCTION/'toolchain/stack-module-compiler'),
            '--linker',str(PRODUCTION/'toolchain/stack-linker-session'),'--output',str(PRODUCTION/'cold/native')]
        for stream in ('stdout','stderr'):
            p=cold/(stream+'.bin');raw=read(p,{k:terminal[stream][k] for k in ('bytes','sha256')})
            assert terminal[stream]['path']==identity.historical_path(p) and identity.historical_physical(p)==terminal[stream]['physical']
            if stream=='stderr':assert raw==b''
        mraw=read(source/'manifest.json',PINS['manifest']);m=json.loads(mraw,object_pairs_hook=B.unique_object)
        omraw=read(oldsource/'manifest.json',PINS['basis_manifest']);om=json.loads(omraw,object_pairs_hook=B.unique_object)
        assert omraw==read(root/'original-manifest.json',PINS['basis_manifest'])
        assert B.json_bytes(m)==mraw and B.json_bytes(om)==omraw
        runtime,units,summary=B.check_sources(m,source,read)
        old_runtime,old_units,old_summary=B.check_sources(om,oldsource,read)
        assert pin(runtime)==dict(zip(('bytes','sha256'),PINS['runtime']))==proof['candidate_runtime']
        assert pin(old_runtime)==dict(zip(('bytes','sha256'),PINS['basis_runtime']))==proof['original_runtime']
        assert pin(omraw)==proof['basis_manifest']
        assert summary==proof['source_summary']
        for k,v in summary.items():assert build[k]==v,k
        assert summary['functions']==summary['complete_core_bodies_matched']==old_summary['functions']==3829
        assert build['manifest_sha256']==pin(mraw)['sha256'] and build['profile']==m['name']
        assert read(native/'runtime.hepta')==runtime and read(native/'manifest.json')==mraw
        parsed_runtime=B.parse_source(runtime);old_parsed=B.parse_source(old_runtime)
        defs=parsed_runtime['definitions'];old_defs=old_parsed['definitions']
        assert list(defs)==list(old_defs) and len(defs)==3829
        changed=[n for n in defs if defs[n]!=old_defs[n]];assert changed==[FUNCTION]
        before=read(root/'delta/before.hepta',PINS['before']);after=read(root/'delta/after.hepta',PINS['after'])
        assert defs[FUNCTION]==after and old_defs[FUNCTION]==before
        assert runtime.count(after)==old_runtime.count(before)==1
        assert runtime.replace(after,before,1)==old_runtime and old_runtime.replace(before,after,1)==runtime
        assert parsed_runtime['signatures']==old_parsed['signatures']
        assert all(defs[n].splitlines(keepends=True)[0]==old_defs[n].splitlines(keepends=True)[0] for n in defs)
        old_prefix=before[:before.index(b'block dense(')];new_prefix=after[:after.index(b'block dense(')]
        assert old_prefix==new_prefix and before[before.index(b'block done('):]==after[after.index(b'block done('):]
        assert b'"function":"incoming_contiguous_layout"' in after
        assert b'"function":"bump_version"' not in after
        assert all(n not in after for n in (b'"function":"native_incoming_mark_merge_preserve_targets"',b'"value":63280',b'"value":63281',b'"value":63282'))
        inspector_raw=read(root/'candidate/tools/stack_budget/inspect_stack.py',PINS['inspector'])
        assert inspector_raw==read(basis/'tools/stack_budget/inspect_stack.py',PINS['inspector'])
        I=types.ModuleType('fixed_mse_read_only_stack_inspector')
        exec(compile(inspector_raw,'<fixed-stack-inspector>','exec'),I.__dict__)
        assert len(units)==len(old_units)==len(build['units'])==len(proof['units'])==31
        assert len(build['processes'])==32 and build['units_planned']==31<=LIMITS['objects']
        products={'build.json':pin(build_raw),'manifest.json':pin(mraw),'runtime.hepta':pin(runtime)}
        views=[];objects=[];unit_rows=[];inverse_rows=[];external=0;baseline_external=0;changed_units=[]
        for (entry,raw,parsed),(oldentry,oldraw,oldparsed),record,process,proof_unit in zip(units,old_units,build['units'],build['processes'],proof['units']):
            name=entry['name'];assert name==oldentry['name']==record['name']==process['name']
            assert entry['path']==oldentry['path']==proof_unit['path']
            assert pin(raw)==proof_unit['after'] and pin(oldraw)==proof_unit['before']
            assert raw==read(native/(name+'.hepta'))
            assert pin(raw)['sha256']==entry['sha256']==record['source_sha256']==process['input_sha256']
            assert len(raw)==process['input_bytes']
            assert list(parsed['definitions'])==list(oldparsed['definitions']) and parsed['exports']==oldparsed['exports']
            assert parsed['imports']==oldparsed['imports'] and parsed['signatures']==oldparsed['signatures']
            external_headers=lambda b:[x for x in b.splitlines(keepends=True) if x.startswith(b'fn ') and x.endswith(b' external()\n')]
            assert external_headers(raw)==external_headers(oldraw)
            if raw!=oldraw:
                assert name==UNIT and raw.count(after)==oldraw.count(before)==1
                assert raw.replace(after,before,1)==oldraw and oldraw.replace(before,after,1)==raw
                changed_units.append(name)
            else:assert name!=UNIT
            inverse_rows.append({'unit':name,'before':pin(oldraw),'after':pin(raw),'whole_inverse':True,'imports_and_all_signatures_unchanged':True})
            assert stat.S_IMODE((source/entry['path']).stat().st_mode)==stat.S_IMODE((oldsource/oldentry['path']).stat().st_mode)
            obj=read(native/(name+'.o'))
            assert pin(obj)['sha256']==record['object_sha256']==process['stdout_sha256']
            assert len(obj)==record['object_bytes']==process['stdout_bytes']<=LIMITS['object_bytes']
            if 'expected_object_sha256' in entry:assert pin(obj)['sha256']==entry['expected_object_sha256']
            assert obj[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<HH',obj,16)==(1,62)
            err=read(native/(name+'.stderr'));assert err==b''
            assert process['stderr_bytes']==record['compiler_stderr_bytes']==0 and process['stderr_sha256']==pin(err)['sha256']
            assert process['started'] and process['exit_code']==record['compiler_exit']==0
            assert process['stdout_EOF'] and process['stderr_EOF']
            for key in ('functions','blocks','instructions'):assert record[key]==parsed[key]==proof_unit[key],(name,key)
            assert len(parsed['imports'])==proof_unit['imports'] and len(parsed['signatures'])==proof_unit['signatures']
            view=I.inspect(raw,obj);assert view['function_count']==len(parsed['signatures'])<=LIMITS['functions'];views.append(view)
            offset=struct.unpack_from('<Q',obj,40)[0];count=struct.unpack_from('<H',obj,60)[0]
            assert struct.unpack_from('<H',obj,58)[0]==64 and offset+count*64<=len(obj)
            sections=[struct.unpack_from('<IIQQQQIIQQ',obj,offset+64*i) for i in range(count)]
            reloc=[s for s in sections if s[1]==4]
            assert len(reloc)==1 and reloc[0][9]==24 and reloc[0][5]%24==0
            assert reloc[0][4]+reloc[0][5]<=len(obj)
            calls=sum(x.decode() not in parsed['definitions'] for x in B.CALL.findall(raw))
            oldcalls=sum(x.decode() not in oldparsed['definitions'] for x in B.CALL.findall(oldraw))
            assert reloc[0][5]//24==calls
            external+=calls;baseline_external+=oldcalls;objects.append(obj)
            products[name+'.hepta']=pin(raw);products[name+'.o']=pin(obj)
            unit_rows.append({'unit':name,'source':pin(raw),'object':pin(obj),'signatures':len(parsed['signatures']),
              'blocks':parsed['blocks'],'instructions':parsed['instructions'],'external_calls':calls,'old_external_calls':oldcalls})
        assert changed_units==[UNIT] and external==32502<=32768 and baseline_external==32504
        reversed_manifest=copy.deepcopy(m);reversed_manifest['name']=om['name'];reversed_manifest['runtime']=om['runtime']
        assert set(m)==set(om)
        for i,entry in enumerate(m['units']):
            if entry['name']==UNIT:reversed_manifest['units'][i]=om['units'][i]
            else:assert entry==om['units'][i]
        assert B.json_bytes(reversed_manifest)==omraw
        stack=I.longest(views);assert {k:v for k,v in stack.items() if k!='per_function_path_bytes'}==build['stack']
        assert stack['maximum_path_bytes']<=LIMITS['stack_path_bytes'] and stack['required_stack_bytes']<=LIMITS['stack_bytes']
        assert stack['reserved_helper_and_startup_bytes']==LIMITS['stack_reserve_bytes']
        link=b'HIACGS01'+struct.pack('<3Q',31,4,0)+b'step'+b''.join(struct.pack('<Q',len(x))+x for x in objects)
        assert link==read(native/'link.request.bin') and len(link)<=LIMITS['link_bytes']
        process=build['processes'][-1];assert process['name']=='link'
        assert pin(link)=={'bytes':process['input_bytes'],'sha256':process['input_sha256']}
        image=read(native/'heptatorch',PINS['image']);assert len(image)<=LIMITS['image_bytes']
        assert image[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<HH',image,16)==(2,62)
        assert stat.S_IMODE((native/'heptatorch').stat().st_mode)==0o500
        assert pin(image)=={'bytes':process['stdout_bytes'],'sha256':process['stdout_sha256']}
        assert build['native_bytes']==len(image) and build['native_sha256']==pin(image)['sha256']
        assert process['started'] and process['exit_code']==build['link_exit']==0 and process['stdout_EOF'] and process['stderr_EOF']
        err=read(native/'link.stderr');assert err==b'' and process['stderr_bytes']==0 and process['stderr_sha256']==pin(err)['sha256']
        products['heptatorch']=pin(image);assert len(products)==66
        for name,expected,key in [('stack-module-compiler',B.COMPILER,'compiler_sha256'),('stack-linker-session',B.LINKER,'linker_sha256')]:
            raw=read(root/'toolchain'/name,expected);assert raw==read(native/'toolchain'/name,expected)
            assert build[key]==expected and stat.S_IMODE((native/'toolchain'/name).stat().st_mode)==0o500
        assert build['stack_inspector_sha256']==PINS['inspector'][1]
        for path,row in ledger.items():
            assert physical(Path(path))==row['physical'] and pin(Path(path).read_bytes())=={k:row[k] for k in ('bytes','sha256')},path
        identity_report=identity.complete(ledger,pre['inputs'])
        save(out/'identity-mapping.json',identity_report)
        save(out/'inputs.json',list(ledger.values()));save(out/'whole-unit-inverses.json',inverse_rows)
        save(out/'products.json',products);save(out/'stack-paths.json',stack)
        report={'schema':'heptatorch.scan.mse-v3r1.portable-product-review.v1','status':'PASS_COMPLETE_MSE_SOURCE_AND_66_COLD_PRODUCTS',
         'portable_identity_manifest':identity_report['manifest'],'original_checker':pin(original_self_raw),
         'original_185_complete_closure':True,'auxiliary_inputs_read':identity_report['auxiliary_input_count'],
         'historical_identity_policy':'Original seven recorded fields equal pinned history and full manifest; current nine fields measured separately',
         'seconds':time.monotonic()-started,'production':str(root),'basis':str(basis),'checker':pin(self_raw),
         'axis_checker_provenance':{'git_blob':'922d4811d9cf0b02cdca13880f498b9697b6afd4',**pin(axis_raw),'executed':False,'axis_specific_conditions_not_reused':True},
         'source':pin(runtime),'basis_runtime':pin(old_runtime),'manifest':pin(mraw),'basis_manifest':pin(omraw),'build':pin(build_raw),'image':pin(image),
         'function_count':3829,'changed_functions':changed,'unchanged_functions':3828,'changed_units':changed_units,'unchanged_units':30,
         'whole_runtime_unit14_all31_manifest_inverses':True,'all_imports_signatures_byte_unchanged':True,
         'source_summary':summary,'original_limits':LIMITS,'external_calls':external,'baseline_external_calls':baseline_external,'external_calls_limit':32768,
         'prelaunch_inputs':37,'original_before_after_inputs_and_physical_equal':True,'current_original_37_physical_equal':identity_report['original_37_current_physical_equal'],
         'original_37_historical_physical_equal_to_manifest':True,'current_identity_is_separately_measured':True,
         'tool_count':32,'product_count':66,'all_tool_exit0_doubleEOF_stderr0':True,'link_request':pin(link),'stack':build['stack'],'units':unit_rows,
         'inputs_read':len(ledger),'all_current_read_inputs_unchanged':True,'read_execution_is_new':True,
         'numeric_93_not_reexecuted_or_requalified':True,'native_executed':False,'compiler_executed':False,'linker_executed':False,'Torch_executed':False,
         'source33_qualified':False,'original35_qualified':False,'default_promoted':False}
        save(out/'report.json',report)
        print(json.dumps({k:report[k] for k in ('status','seconds','function_count','unchanged_functions','changed_units','tool_count','product_count','prelaunch_inputs','external_calls','inputs_read')},sort_keys=True))
        return 0
    except BaseException as error:
        save(out/'failure.json',{'status':'FAIL_READONLY_CHECK','type':type(error).__name__,'error':str(error),'seconds':time.monotonic()-started,'inputs':list(ledger.values()),'native_compiler_torch_executed':False})
        raise

if __name__=='__main__':raise SystemExit(main())
