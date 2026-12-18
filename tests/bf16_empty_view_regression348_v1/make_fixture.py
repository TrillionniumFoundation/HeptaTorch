#!/usr/bin/env python3
import ast,hashlib,json,textwrap
from pathlib import Path
ROOT=Path(__file__).resolve().parent
FIXTURE=ROOT/'fixture'
source=(FIXTURE/'special4_original.py').read_text()
assert len(source.encode())==25949 and hashlib.sha256(source.encode()).hexdigest()=='b4fade1b61e3ac8b90686880fcaf28d05978ee1a4259a1fc3b02e34c9d999562'
tensor=source[source.index('    def tensor(memory,token):'):source.index('    for index,expected in enumerate(reference_data["rows"]):')]
observers=source[source.index('        def owner(label):'):source.index('        def read_value(token):')]
cleanup=source[source.index('            memory,raw=owner("all-public-and-graph-owned-objects-released")'):source.index('            result=dict(case=case,status="PASS_FINITE_INLINE_VIEW_CLONE_LIFECYCLE"')]
def indent(text,prefix):return textwrap.indent(textwrap.dedent(text),prefix)
case=(ROOT/'case_body.txt').read_text();assert case.count('@@CLEANUP@@')==1
case=case.replace('@@CLEANUP@@','   # BEGIN ORIGINAL COMPLETE CLEANUP\n'+indent(cleanup,'   ')+'   # END ORIGINAL COMPLETE CLEANUP')
result=(FIXTURE/'empty24.template.py').read_text()
for name,value in [('TENSOR',indent(tensor,' ')),('OBSERVERS',indent(observers,'  ')),('CASE_BODY',case),('FINISH',(ROOT/'finish.txt').read_text())]:
 marker='@@'+name+'@@';assert result.count(marker)==1;result=result.replace(marker,value)
assert '@@'not in result
ast.parse(result)
out=FIXTURE/'empty_views.py';assert not out.exists();out.write_text(result)
print(json.dumps(dict(path=str(out),bytes=len(result.encode()),sha256=hashlib.sha256(result.encode()).hexdigest())))
