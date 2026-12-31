"""Keep the complete prior custody controllers while changing isolated locations."""
from pathlib import Path
import importlib.util,json
ROOT=Path(__file__).resolve().parent
def main():
    s=importlib.util.spec_from_file_location('derive',ROOT/'DERIVE_COMBINED_CONTROLLERS.py');d=importlib.util.module_from_spec(s);s.loader.exec_module(d)
    def make(source,name,edits):
        before=source.read_text();after=before
        for a,b,n in edits:
            count=after.count(a);assert count>0 and(n is None or count==n),(name,a[:100],count)
            after=after.replace(a,b)
        return d.derive(source,name,[(before,after,1)])
    view=Path('/workspace/heptatorch-view-sync-read-cache-v1')
    so=Path('/workspace/heptatorch-souget-formal-v1')
    oldroot="root={'build':Path('/dev/shm/heptatorch-view-sync-read-cache-native-recovered-v1'),'source':Path('/dev/shm/heptatorch-view-sync-read-cache-source-v1'),'model':Path('/dev/shm/heptatorch-view-sync-read-cache-model-v4'),'model-failures':Path('/dev/shm/heptatorch-view-sync-model-failures-v1')}.get(a.label,Path('/dev/shm/heptatorch-view-sync-fixed-'+a.label+'-v1'))"
    report={}
    report['snapshot']=make(view/'SNAPSHOT_STAGE.py','SNAPSHOT_COMBINED_NATIVE.py',[
        ("choices=['build','original','candidate','source','model','model-failures']","choices=['build']",1),
        (oldroot,"root=Path('/dev/shm/heptatorch-souget-view-formal-v1/native-build')",1),
        ("/dev/shm/heptatorch-view-sync-stage-snapshots-v1","/dev/shm/heptatorch-souget-view-formal-v1/native-snapshots",1),
        ('heptatorch.view-sync-read-cache.','heptatorch.souget-view-cache.',None),
    ])
    report['transport']=make(view/'PREPARE_STAGE_TRANSPORT.py','PREPARE_NATIVE_TRANSPORT.py',[
        ("/dev/shm/heptatorch-view-sync-stage-snapshots-v1","/dev/shm/heptatorch-souget-view-formal-v1/native-snapshots",1),
        ("/dev/shm/heptatorch-view-sync-stage-transport-v1","/dev/shm/heptatorch-souget-view-formal-v1/native-transport",1),
        ("tools/current_runtime/current110_view_sync_read_cache_v1","tools/current_runtime/current110_souget_view_cache/formal-proof-v1/actual-native",1),
        ("sys.argv[1]in('source','build','model','model-failures','original','candidate')","sys.argv[1]=='build'",1),
        ('heptatorch.view-sync-read-cache.','heptatorch.souget-view-cache.',None),
    ])
    report['export']=make(so/'EXPORT_FORMAL_SOUGET.py','EXPORT_FORMAL_COMBINED.py',[
        ("PREPARED=Path('/tmp/heptatorch-souget-formal-v1/formal-combined')","PREPARED=Path('/dev/shm/heptatorch-souget-view-formal-v1/formal-combined')",1),
        ('current110_souget_fixed8','current110_souget_view_cache',None),
        ('current110-souget-fixed8','current110-souget-view-cache',None),
        ("out=ROOT/'delivery'","out=Path('/dev/shm/heptatorch-souget-view-formal-v1/formal-delivery')",1),
        ("len(report['files'])==21","len(report['files'])==23",1),
        ("or p.name=='EXPORT_FORMAL_SOUGET.py'","or p.name=='EXPORT_FORMAL_COMBINED.py'or '__pycache__'in p.parts or 'git-receipts'in p.parts",1),
        ('EXPORT_FORMAL_SOUGET.py','EXPORT_FORMAL_COMBINED.py',None),
        ('changed_canonical_source_files=5','changed_canonical_source_files=6',1),
        ('unchanged_canonical_source_files=105','unchanged_canonical_source_files=104',1),
        ('original_archive_forward_reverse_steps=63','original_archive_forward_reverse_steps=65',1),
        ('cumulative_changed_archive_members=15','cumulative_changed_archive_members=16',1),
        ('cumulative_unchanged_archive_members=95','cumulative_unchanged_archive_members=94',1),
        ('blocks=44438,instructions=210456','blocks=44440,instructions=210465',1),
        ('heptatorch.souget-formal.','heptatorch.souget-view-formal.',None),
    ])
    print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
