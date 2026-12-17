"""Recover every277 complete prior source file before the real-view proof binding."""
import json
from pathlib import Path
import view_parent
need,identity=view_parent.need,view_parent.identity
def replay_predecessor(here):
    here=Path(here);manifest=json.loads(view_parent.stable(here/'v4-source-inverse.json'));old=here/'predecessor-v4'
    need({p.relative_to(old).as_posix() for p in old.rglob('*') if p.is_file()}==set(manifest['files'])
        and len(manifest['files'])==277,'all277 complete v4 source files retained')
    for relative,row in manifest['files'].items():
        original=view_parent.stable(old/relative);current=view_parent.stable(here/relative)
        need(identity(original)==row['original'] and identity(current)==row['derived'],'whole source identities across explicit join adapter')
        text=original.decode()
        for edit in row['edits']:
            need(text.count(edit['before'])==edit['count'] and edit['after'] not in text,'one complete predecessor transition');text=text.replace(edit['before'],edit['after'])
        need(text.encode()==current,'complete current source derived from retained original')
        for edit in reversed(row['edits']):
            need(text.count(edit['after'])==edit['count'],'complete inverse source population');text=text.replace(edit['after'],edit['before'])
        need(text.encode()==original,'every v4 source byte recovered')
    for relative,pin in manifest['additions'].items():need(identity(view_parent.stable(here/relative))==pin,'entire new explicit source module')
    return dict(schema='heptatorch.f6448.common2662.shared-reference-source-recovery.v5',
        original_v4_files=277,every_original_v4_source_byte_recovered=True,source_inverse=identity(view_parent.stable(here/'v4-source-inverse.json')),
        original_constructor_code_and_numerical_Owner_resource_predicates_preserved=True,previous_run_PASS_transferred=False)
