"""Derive the exact five-source installer check from the original complete one."""
import ast,runpy
from pathlib import Path
W=Path(__file__).resolve().parent
P=W.parents[1]/'precision-copy112-supervised65-v1'
F=runpy.run_path(str(W/'PREPARE_COMPLEX_COPY_ORIGINAL65.py'))
before=(P/'CHECK_READY_INSTALLATION.py').read_bytes();ls=before.splitlines(keepends=True)
n=next(n for n in ast.parse(before).body if isinstance(n,ast.FunctionDef)and n.name=='main')
old=b''.join(ls[n.lineno-1:n.end_lineno]);text=old.decode()
for a,b,count in [
 ('COPY112_SOURCE_BINDING.py','COMPLEX_COPY_SOURCE_BINDING.py',3),
 ('all61','all71',1),('all original50','all original61',1),
 ('copy112-cold-install-check-','complex-copy-cold-install-check-',1),
 ('PASS_ALL_FOUR_COMPLETE110_PRODUCTION_SOURCE_BINDINGS','PASS_ALL_FIVE_COMPLETE110_PRODUCTION_SOURCE_BINDINGS',1),
 ('r54.copy112-autograd.','r54.copy112-complex-logical-not.',1),
 ('installer_inverse_steps=9','installer_inverse_steps=7',1),
 ('whole61_controller_edits=True','whole71_controller_edits=True',1),
 ('complete_actual_four_source_binding','complete_actual_five_source_binding',1)]:
 assert text.count(a)==count,(a,text.count(a),count);text=text.replace(a,b)
after,inverse=F['whole_edits'](before,[('entire main: same original27 decoder, same filesystem predicates, exact fifth source identities',old,text.encode())])
(W/'CHECK_READY_INSTALLATION.py').write_bytes(after)
(W/'INSTALL_CHECK_WHOLE_INVERSE.json').write_bytes(F['enc'](inverse))
print(F['pin'](after))
