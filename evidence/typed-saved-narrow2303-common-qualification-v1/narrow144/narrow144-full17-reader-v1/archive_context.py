"""Retained-record adapter: original metadata is never used as current inode."""
import gzip
import hashlib
import json
from pathlib import Path
import stat

def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()

class Archive:
    def __init__(self,recovered,s):
        self.recovered=recovered.resolve(strict=True);self.payload=self.recovered/'payload'
        self.s=s;self.inputs=s.Inputs();self.omitted={};self.producer_identities={};self.source_inputs={}
        self.recovery=json.loads(self.read(self.recovered/'recovery-report.json','1bcb1942bcffeea8aac86ed95a841cac050da1b0fab4809ce2e0d9697b93954c'))
        self.census=json.loads(self.read(self.recovered/'original-input-census.json','e2ab103592030217493ff2c23176ad3b225fa7e1c88974602023b40bb8f5991d'))
        self.original_root=Path(self.census['root'])
        need(str(self.original_root)=='/home/runner/work/_temp/narrow-copy60002-reference-ci','fixed original root')
        need(self.recovery['status']=='PASS_ENTIRE_ORIGINAL_COMPACT_BYTES'
             and self.recovery['entries']==157 and self.recovery['files']==113
             and self.recovery['payload_bytes']==37780365 and self.recovery['all_original_entries']==37527,
             'complete compact recovery denominator')
        need(self.census['all_original_observations_and_processes_included'] is True
             and self.census['missing_expected_compact_roots']==[]
             and set(self.census['explicit_omitted_roots'])=={'reference','wheels','private-reference'},
             'explicit retained and omitted source domains')
        self.originals=self.census['complete_original_census']
        need(len(self.originals)==37527 and self.census['entries']==self.recovery['original_members'],
             'all compact entries exactly tied to original historical census')
        present={}
        for path in sorted(self.payload.rglob('*')):
            st=path.lstat();need(path.resolve(strict=True)==path,'no restored path aliases')
            if stat.S_ISDIR(st.st_mode):continue
            need(stat.S_ISREG(st.st_mode) and st.st_nlink==1,'restored regular single-link file only')
            rel=str(path.relative_to(self.payload));raw=self.inputs.read(path)
            fact=self.recovery['files_recovered'][rel]
            need(len(raw)==fact['bytes'] and sha(raw)==fact['sha256'],'all restored compact body bytes')
            orig=self.originals[rel]
            need(orig==self.recovery['original_members'][rel] and orig['kind']=='file'
                 and orig['bytes']==len(raw) and orig['sha256']==sha(raw)
                 and orig['mode']==stat.S_IMODE(st.st_mode),'all historical byte/mode facts, with current inode separate')
            present[rel]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(st.st_mode))
        need(set(present)==set(self.recovery['files_recovered']) and len(present)==113
             and sum(p['bytes'] for p in present.values())==37780365,'entire current compact body census')
        for rel,row in self.recovery['symlinks_preserved_not_followed'].items():
            need(not (self.payload/rel).exists() and not (self.payload/rel).is_symlink(),'archived symlink not materialized')
            need(self.originals[rel]['kind']=='symlink','explicit original symbolic link metadata')
        self.present=present
        obs=self.read(self.recovered/'observations.jsonl','beeb77e6fadad9dd83dd099860e7c41eb3a3c837648b69930426a0749f72bf51')
        raw=self.inputs.read(self.payload/'capture/reference/observations.jsonl.gz')
        need(gzip.decompress(raw)==obs and len(obs.splitlines())==144,'whole original compressed and decoded rows')
        self.observations=dict(bytes=len(obs),sha256=sha(obs))

    def read(self,path,digest):
        raw=self.inputs.read(path);need(sha(raw)==digest,'exact whole archive input');return raw

    def relative(self,path):
        p=Path(path);need(p.is_absolute(),'ordinary original absolute path')
        rel=p.relative_to(self.original_root)
        need('..' not in rel.parts and str(rel) in self.originals,'contained original recorded path')
        return str(rel)

    def read_original_sources(self,startup,inp,s):
        lock=json.loads(inp.read(self.payload/'reference-repository/tests/rankn_narrow_copy60002_v1/reference-source-lock.json'))
        expected={str(self.original_root/'reference-repository'/rel) for rel in lock['repository']}
        expected|={str(self.original_root/'reference-repository/tests/rankn_narrow_copy60002_v1'/rel) for rel in lock['local']}
        expected|={str(self.original_root/'reference-repository/tests/rankn_narrow_copy60002_v1/reference-source-lock.json'),
                   str(self.original_root/'evidence/copied-environment.json'),str(self.original_root/'private-reference/bin/python3.12')}
        need(set(startup['source_inputs'])==expected,'entire original16 source dependency population')
        before=json.loads(inp.read(self.payload/'capture/reference/private-installation-before.json'))
        after=json.loads(inp.read(self.payload/'capture/reference/private-installation-after.json'))
        copied=json.loads(inp.read(self.payload/'capture/reference/copied-environment-manifest.json'))
        need(before==after,'whole original private installation unchanged')
        for path,fact in startup['source_inputs'].items():
            rel=self.relative(path);orig=self.originals[rel]
            need(orig['kind']=='file' and orig['bytes']==fact['bytes'] and orig['sha256']==fact['sha256']
                 and orig['physical']==fact['physical'],'whole original source identity against historical archive census')
            if rel=='private-reference/bin/python3.12':
                need(rel not in self.recovery['files_recovered'] and rel in self.census['omitted_entries'],
                     'interpreter body truly omitted; no fabricated bytes')
                st=before['files']['bin/python3.12'];ph=fact['physical']
                expected_private=dict(bytes=fact['bytes'],sha256=fact['sha256'],mode=stat.S_IMODE(ph[2]),
                    device=ph[0],inode=ph[1],links=ph[3],mtime_ns=ph[5],ctime_ns=ph[6])
                need(st==expected_private and st['bytes']==8020928
                     and st['sha256']=='e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f'
                     and all(copied['bin/python3.12'][k]==st[k] for k in ('bytes','sha256','mode')),
                     'original private Python identity cross-bound, not physically replayed')
                self.omitted[path]=dict(original_source=fact,original_census=orig,original_private_before=st,
                                       original_private_after=after['files']['bin/python3.12'],body_verified_here=False)
            else:
                need(rel in self.recovery['files_recovered'],'every other source body is in compact')
                inp.read(self.payload/rel,fact)
                self.source_inputs[path]=dict(restored_path=str(self.payload/rel),original_source=fact)
        need(len(self.omitted)==1 and len(self.source_inputs)==15,'precise15-body plus one recorded-interpreter boundary')

    def original_producer_identity(self,path,fact,current,inp,s):
        path=Path(path);rel=str(path.relative_to(self.payload));orig=self.originals[rel];ph=orig['physical']
        original_fact=dict(bytes=orig['bytes'],sha256=orig['sha256'],path=str(self.original_root/rel),
                           device=ph[0],inode=ph[1],mode=orig['mode'],mtime_ns=ph[5])
        need(original_fact==fact,'exact original file_identity including original uint64 metadata')
        need(all(current[k]==fact[k] for k in ('bytes','sha256','mode'))
             and current['path']==str(path),'actual restored producer bytes/mode; current identity kept separate')
        self.producer_identities[rel]=dict(original=fact,current=current)

    def proof(self):
        self.inputs.recheck()
        return dict(schema='heptatorch.own2303.narrow144.retained-official-admission.v1',
            original_run=49572840056,original_job=152642756484,
            compact_bodies=113,compact_bytes=37780365,historical_total_entries=37527,
            copied_private_files=17467,wheel_member_rows=12567,observations=self.observations,
            retained_source_bodies=self.source_inputs,omitted_interpreter=self.omitted,
            original_and_current_producer_identities=self.producer_identities,inputs=self.inputs.rows,
            all17_comparison_unmodified=True,full_private_installation_body_replay=False,
            wheel_body_replay=False,private_Python_body_replay=False,
            native_executed=False,Torch_executed=False,
            boundary='Original before/after12567+copied inventories and retained record bytes checked. Omitted private Python, wheel and install bodies are not read or recreated.')
