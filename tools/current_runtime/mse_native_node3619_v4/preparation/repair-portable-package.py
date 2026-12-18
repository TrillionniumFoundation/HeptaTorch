from pathlib import Path
import json
R=Path('/tmp/HeptaTorch-root-recovery-v1')
G=R/'mse-native-node-v2-preparation'
def replace_once(text,old,new):
    if text.count(old)!=1:raise ValueError('one complete portable producer replacement: '+old[:80])
    return text.replace(old,new)
compose=(G/'compose-template.py').read_text()
start=compose.index(' inverse=json.loads(inputs["generator-inverse.json"])')
end=compose.index(' C=module(HERE/"basis-call-checker.py"',start)
compose=compose[:start]+''' inverse=json.loads(inputs["generator-inverse.json"]);old=inputs["basis-generate.py"];new=inputs["producer-source.py"]
 need(pin(old)==inverse["original"] and pin(new)==inverse["derived"],"whole original generator and producer")
 back=new.decode()
 for e in reversed(inverse["changes"]):
  need(back.count(e["after"])==e["count"],"exact complete producer inverse count")
  back=back.replace(e["after"],e["before"])
 need(back.encode()==old,"every original generator byte restored, including literal indentation")
'''+compose[end:]
(G/'compose-template-v3.py').write_text(compose)
prep=(G/'prepare-package.py').read_text()
prep=replace_once(prep,'OUT=R/"mse_native_node3617_v2"','OUT=R/"mse_native_node3617_v3"')
start=prep.index('prefix="from pathlib import Path')
end=prep.index('inverse=dict(schema=',start)
prep=prep[:start]+'''new=body.encode();ast.parse(new);back=body
for e in reversed(changes):
 need(back.count(e["after"])==e["count"],"exact generator inverse");back=back.replace(e["after"],e["before"])
need(back.encode()==old,"all original producer bytes inverse")
(OUT/"basis-generate.py").write_bytes(old);(OUT/"producer-source.py").write_bytes(new)
wrapper=__WRAPPER_LITERAL__
ast.parse(wrapper);(OUT/"producer.py").write_text(wrapper)
'''+prep[end:]
prep=replace_once(prep,',prefix=prefix,suffix=suffix',',literal_indentation_preserved=True')
wrapper='from pathlib import Path\nHERE=Path(__file__).resolve().parent\ndef generate(parent,out):\n    namespace={"__file__":str(HERE/"producer-source.py"),"HERE":HERE,"parent":parent,"out":out}\n    exec(compile((HERE/"producer-source.py").read_bytes(),str(HERE/"producer-source.py"),"exec"),namespace,namespace)\n    return namespace["source"].encode(),namespace["proof"]\n'
prep=replace_once(prep,'__WRAPPER_LITERAL__',repr(wrapper))
prep=replace_once(prep,'(G/"compose-template.py").read_bytes()','(G/"compose-template-v3.py").read_bytes()')
(G/'prepare-package-v3.py').write_text(prep)
print(json.dumps({'status':'PORTABLE_PRODUCER_LITERAL_INDENTATION_FIXED','new_package':'mse_native_node3617_v3'}))
