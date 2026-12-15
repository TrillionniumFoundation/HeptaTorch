#!/usr/bin/env python3
"""Check the complete workflow append; no reference or native execution."""
import argparse, ast, hashlib, json, re, subprocess, sys, tempfile
from pathlib import Path

def need(ok, message):
    if not ok: raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('delta','parent-review','generator','output'):p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();parent_raw=a.parent_review.read_bytes();parent=json.loads(parent_raw)
    need(pin(parent_raw)==dict(bytes=17906745,sha256='5da5e9cd174ec2c03e503f6fd90703e8d8b7037ae829b5fee8ef946f833bef43',git_blob_sha1='76a4b912a129fb875fbce79e2b12a4f5076d92fa'),'complete parent')
    raw=a.delta.read_bytes();delta=json.loads(raw);files=parent['files'];oldpins=parent['pins']
    need(len(files)==len(oldpins)==65,'all original65 UTF8 sources')
    for name,text in files.items():need(pin(text.encode())==oldpins[name],('whole source',name))
    workflow='.github/workflows/typed-chain2073-native-baseline.yml';edit=delta['whole_edit']
    before=edit['before_text'];after=edit['after_text'];extra=edit['insertion']
    need(before==files[workflow] and pin(before.encode())==edit['before'] and pin(after.encode())==edit['after'],'complete workflow endpoints')
    need(edit['offset_bytes']==len(before.encode()) and after==before+extra and after[:-len(extra)]==before,'one append full forward/inverse')
    names=re.findall(r'^      - name: (.+)$',extra,re.M)
    need(names==['Archive an additional compact complete reference record set','Upload compact reference observations custody and source bindings','Require the separately finalized compact artifact'],'three additional transport steps only')
    need(extra.count('if: always()')==3 and extra.count('uses: actions/upload-artifact@')==1 and 'actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02'in extra,'fixed original action')
    need(not any(v in extra for v in ('workflow_dispatch','gh workflow','pip install','pip download','/bin/python3.12')),'no additional product launch or installation')
    changed=[];seen=set()
    for row in delta['publication_files']:
        name=row['path'];need(name not in seen,'unique leaf');seen.add(name)
        value=pin((after if name==workflow else files[name]).encode())
        need(value=={k:row[k]for k in value},'all complete publication pins')
        if value!=oldpins[name]:changed.append(name)
    need(len(seen)==30 and changed==[workflow],'only workflow changes;29 original sources unchanged')
    includes=delta['compact_includes'];need(len(includes)==len(set(includes))==86,'86 explicit positive selectors')
    need(re.findall(r'^            --include ([^ ]+?)(?: \\)?$',extra,re.M)==includes,'actual full shell argv')
    need(len(delta['reference_members'])==23 and len(delta['selected_sources'])==40,'23 original reference records and40 complete sources')
    need(all('/installed-reference/'not in x and '/wheels/'not in x and ('/private-reference/'not in x or x.endswith('/private-reference/strict-oracle.lock'))for x in includes),'bulky bodies excluded only from extra transport')
    code=delta['complete_inline_checker'];ast.parse(code);compile(code,'compact-inline','exec')
    need(''.join('          '+line+'\n'for line in code.splitlines())in extra,'exact entire embedded Python')
    blocks=[];lines=after.splitlines();i=0
    while i<len(lines):
        if lines[i]=='        run: |':
            i+=1;block=[]
            while i<len(lines)and(lines[i].startswith('          ')or not lines[i]):
                block.append(lines[i][10:]if lines[i]else'');i+=1
            blocks.append('\n'.join(block)+'\n')
        else:i+=1
    for index,block in enumerate(blocks):
        result=subprocess.run(['bash','-n'],input=block.encode(),capture_output=True,timeout=10)
        need(result.returncode==0,('full bash syntax',index,result.stderr.decode()))
    generator=a.generator.read_bytes();ast.parse(generator);compile(generator,'generator','exec')
    with tempfile.TemporaryDirectory(prefix='hepta-compact-regenerate-')as directory:
        root=Path(directory);repo=root/'integration-v2/files';repo.mkdir(parents=True)
        for name,text in files.items():
            target=repo/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(text)
        script=root/'add_compact_reference_artifact.py';script.write_bytes(generator)
        result=subprocess.run([sys.executable,'-I','-S','-B',str(script)],capture_output=True,timeout=30)
        need(result.returncode==0,('full generator',result.stderr.decode()))
        need((root/'integration-compact-v1/compact-delta-review.json').read_bytes()==raw,'complete exact delta regenerated')
        need((root/'integration-compact-v1/files'/workflow).read_bytes()==after.encode(),'entire workflow regenerated')
    result=dict(status='PASS_APPEND_ONLY_COMPACT_WORKFLOW_AND_FULL_REGENERATION',parent=pin(parent_raw),delta=pin(raw),generator=pin(generator),workflow=edit['after'],original_workflow=edit['before'],unchanged_publication_files=29,locked_inputs_still=64,new_transport_steps=3,source_files=40,reference_files=23,positive_selections=86,shell_blocks_parsed=len(blocks),original_archive_and_upload_byte_identical=True,reference_native_comparator_byte_identical=True,new_CI_executed=False)
    body=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    with a.output.open('xb')as f:f.write(body)
    need(a.output.read_bytes()==body,'complete result readback')
    print(json.dumps(dict(status=result['status'],**pin(body)),sort_keys=True))

if __name__=='__main__':main()
