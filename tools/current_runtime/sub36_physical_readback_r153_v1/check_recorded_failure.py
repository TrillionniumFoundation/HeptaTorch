"""Check the independent decoder against the preserved actual Version failure."""
import ast,base64,hashlib,importlib.util,json,lzma
from pathlib import Path
HERE=Path(__file__).resolve().parent
INPUTS=Path('/workspace/scratch/26f138161a0c/heptatorch-owner148-recovery-r151/sub3398-shared-published-r153-v1/repository/reports/resource_frame_domain_sub3398_shared_r153_v1/independent-review/inputs')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def git_read(path,git):
 raw=path.read_bytes()
 if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!=git:raise ValueError('whole original Git blob identity')
 return raw
def main():
 source=(HERE/'physical_owner.py').read_bytes()
 spec=importlib.util.spec_from_file_location('independent_physical_owner',HERE/'physical_owner.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 original=git_read(INPUTS/'original-case18-diagnostic.py','68abe23b35c5e2ae1cfca0a1902d534f4ba6a1f5')
 nodes=[x for x in ast.parse(original).body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='compressed' for t in x.targets)]
 module.need(len(nodes)==1,'one complete immutable archived data literal');call=nodes[0].value
 module.need(isinstance(call,ast.Call) and isinstance(call.func,ast.Attribute) and isinstance(call.func.value,ast.Name) and call.func.value.id=='base64' and call.func.attr=='b64decode' and len(call.args)==1 and not call.keywords,'literal data only; never execute the diagnostic producer')
 compressed=base64.b64decode(ast.literal_eval(call.args[0]),validate=True);decoder=lzma.LZMADecompressor();raw=decoder.decompress(compressed)
 module.need(decoder.eof and not decoder.unused_data and pin(raw)==dict(bytes=699024,sha256='9f9865e21ec397772af8a609794acfb37e1fa7929be1b9d2b776ce5b0f3353e0'),'complete actual failed Owner and exact compression EOF')
 memory=module.Owner(raw);leaves=[memory.descriptor(i) for i in range(1,memory.next_index)];leaves=[x for x in leaves if x[30]==x[38]==x[4]==1 and x[5]==0]
 module.need(len(leaves)==1,'one whole recorded shared leaf');leaf=leaves[0];gradient=memory.descriptor(leaf[48])
 module.need(gradient[40]==leaf[49],'whole private gradient incarnation');actual=memory.snapshot(gradient)
 report_raw=git_read(INPUTS/'original-case18-diagnostic.json','236e7c59dbc2008754444972e8b451898228069f');original_report=json.loads(report_raw)
 module.need(gradient==original_report['all84gradient_words'],'every original physical word')
 module.need(actual=={k:v for k,v in original_report['actual'].items() if k!='is_view'},'every original independent physical snapshot field')
 differences={k:dict(actual=v,expected=original_report['expected'][k]) for k,v in actual.items() if v!=original_report['expected'][k]}
 module.need(differences=={'version':dict(actual=1,expected=0)},'the unchanged original failure remains detectable')
 module.need((HERE/'physical_owner.py').read_bytes()==source,'complete actual decoder reread unchanged')
 result=dict(status='PASS_INDEPENDENT_PHYSICAL_DECODER_RETAINS_ORIGINAL_VERSION_FAILURE',decoder=pin(source),original_diagnostic_source=pin(original),original_diagnostic_report=pin(report_raw),complete_owner=pin(raw),complete_gradient_words=gradient,complete_physical_snapshot=actual,original_expected_snapshot=original_report['expected'],differences=differences,all_eight_live_table_counts={k:len(v) for k,v in memory.tables().items()},native_or_Torch_executed=False,original_diagnostic_producer_executed=False,current_successor_numerical_qualification_claimed=False,public_is_view_not_rederived=True)
 out=HERE/'recorded-failure-check.json';data=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with out.open('xb') as stream:stream.write(data)
 module.need(out.read_bytes()==data,'entire decoder control report readback')
 print(json.dumps(dict(status=result['status'],report=pin(data),decoder=pin(source))))
if __name__=='__main__':main()
