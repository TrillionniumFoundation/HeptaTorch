"""Preserve the previous complete64 builder while compiling both changed providers."""
from pathlib import Path
import importlib.util,json
ROOT=Path(__file__).resolve().parent
def main():
    s=importlib.util.spec_from_file_location('derive',ROOT/'DERIVE_COMBINED_CONTROLLERS.py');d=importlib.util.module_from_spec(s);s.loader.exec_module(d)
    source=Path('/workspace/heptatorch-view-sync-read-cache-v1/BUILD_VIEW_SYNC_RECOVERED.py');before=source.read_text();value=before
    def edit(a,b,count=1):
        nonlocal value
        assert value.count(a)==count,(a[:100],value.count(a));value=value.replace(a,b)
    edit('Compile the actual new provider and link the complete64 retained v10 objects.','Compile both actual providers and link the complete64 retained v10 objects.')
    edit('The previous executor disconnected before its two-process build was collected.\nThis is a separate actual attempt. Its 63 reused objects are read completely','This is a separate actual three-process combination build.\nIts 62 reused objects are read completely')
    edit("CAND=Path('/dev/shm/heptatorch-view-sync-read-cache-source-v1/candidate')","PACKAGE=Path('/dev/shm/heptatorch-souget-view-formal-v1/formal-combined/package')\nCAND=PACKAGE/'runtime/current110_souget_view_cache/source82/tools/current_runtime/source'")
    edit("OUT=Path('/dev/shm/heptatorch-view-sync-read-cache-native-recovered-v1')","OUT=Path('/dev/shm/heptatorch-souget-view-formal-v1/native-build')")
    edit("PROVIDER='scan3920v1_25'","PROVIDERS={'scan3920v1_00':PACKAGE/'tools/current_runtime/current110_souget_view_cache/SOUGET_COMPLETE_FUNCTION_INVERSE.json','scan3920v1_25':PACKAGE/'tools/current_runtime/current110_souget_view_cache/VIEW_COMPLETE_FUNCTION_INVERSE.json'}")
    edit('heptatorch.view-sync-read-cache.recovered-two-process-build.v1','heptatorch.souget-view-cache.actual-three-process-build.v1')
    edit('reused_original_objects=63','reused_original_objects=62')
    edit('maximum_children=2','maximum_children=3')
    edit('heptatorch-v10-view-sync-read-cache-diagnostic-recovered-v1','heptatorch-v10-souget-view-cache-diagnostic-v1')
    edit("name in ('runtime.hepta','units/'+PROVIDER+'.hepta')","name=='runtime.hepta'or name in['units/'+x+'.hepta'for x in PROVIDERS]")
    edit("expected=OUT/('compiler'if not launched else'linker')","expected=OUT/('compiler'if len(launched)<2 else'linker')")
    edit("need(len(launched)<2 and str(exe)==str(expected)","need(len(launched)<3 and str(exe)==str(expected)")
    edit("'two exact own original native tools'","'three exact own original native tools'")
    edit('def run(name,body):','def run(name,body,tool=None):')
    edit("p=subprocess.run([str(OUT/name)],input=body","p=subprocess.run([str(OUT/(tool or name))],input=body")
    edit('if name==PROVIDER:','if name in PROVIDERS:')
    edit("old_unit=read(CANON/('units/'+PROVIDER+'.hepta'))","old_unit=read(CANON/('units/'+name+'.hepta'))")
    edit("relation=json.loads(read(CAND.parent/'COMPLETE_FUNCTION_INVERSE.json'))","relation=json.loads(read(PROVIDERS[name]))")
    edit("objects[i]=run('compiler',source)","objects[i]=run('compiler_'+name,source,'compiler')")
    edit('fresh_compilation=name==PROVIDER','fresh_compilation=name in PROVIDERS')
    print(json.dumps(d.derive(source,'BUILD_COMBINED_NATIVE.py',[(before,value,1)]),sort_keys=True))
if __name__=='__main__':main()
