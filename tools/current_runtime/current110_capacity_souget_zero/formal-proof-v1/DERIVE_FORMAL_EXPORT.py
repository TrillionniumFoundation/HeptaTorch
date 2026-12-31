"""Preserve the full cp102 exporter while binding the new formal source route."""
import importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def main():
 spec=importlib.util.spec_from_file_location('capacity_formal_deriver',ROOT/'DERIVE_FORMAL_CONTROLLERS.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 old=(m.PARENT/'EXPORT_FORMAL_COMBINED.py').read_text();changes=[];current=old
 for a,b in [('heptatorch-souget-view-formal-v1','heptatorch-capacity-souget-zero-formal-v1'),('current110_souget_view_cache','current110_capacity_souget_zero'),('souget-view-formal','capacity-souget-zero-formal'),('current110-souget-view-cache','current110-capacity-souget-zero'),('EXPORT_FORMAL_COMBINED.py','EXPORT_FORMAL_CAPACITY_ZERO.py'),("len(report['files'])==23","len(report['files'])==25"),('original_archive_forward_reverse_steps=65','original_archive_forward_reverse_steps=67'),('blocks=44440,instructions=210465','blocks=44442,instructions=210408'),('external_calls=26586','external_calls=26596,owners_external_calls=66,aggregate_call_instructions=51403')]:
  count=current.count(a);assert count>0;changes.append((a,b,count));current=current.replace(a,b)
 old_marker="    local=dict(schema="
 new_marker="""    root_control=Path('/workspace/heptatorch-root-capacity-souget-zero-v1')
    for name in('NATIVE_BUILD_REPORT.json','SOURCE_PREPARATION_REPORT.json'):
        put('proof/ROOT_'+name,(root_control/name).read_bytes(),PREFIX+'/ROOT_'+name)
    local=dict(schema="""
 changes.append((old_marker,new_marker,1))
 m.derive('EXPORT_FORMAL_COMBINED.py','EXPORT_FORMAL_CAPACITY_ZERO.py',changes)
if __name__=='__main__':main()
