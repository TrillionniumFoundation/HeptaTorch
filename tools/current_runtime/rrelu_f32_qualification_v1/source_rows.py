"""Whole frozen RReLU corpus and wire scope checks; no native execution."""
def verify_rows(rows,rejected,lifecycle,cases,contract):
 def need(value,message):
  if not value:raise AssertionError(message)
 need(cases.digest(rows)=='931f2e6fd8624b145a6a822a94639778d8e3fe22b39099a8ed59084e02e20c87'==contract['cases_sha256']and cases.summary()==contract['matrix'],'entire main corpus and all backward denominators')
 need(cases.digest(rejected)=='f230521787f2d8e22b29cab03e3728dd5677cbce9c0f143c24066b25188ab69d'==contract['rejections_sha256']and len(rejected)==100,'entire refusal corpus')
 need(cases.digest(lifecycle)=='31155221aa2177b280da69d86cc19303c292451fcdc98afaa5d69af80c5c5167'==contract['lifecycle_specifications_sha256']and len(lifecycle)==116,'entire lifetime corpus')
 original=cases.original_specifications();need(len(original)==1826 and len(rows)==1754,'all original rows');used=set()
 for index,row in enumerate(rows):
  i=row['original_index'];rank=len(row['shape']);need(i not in used and row['index']==index and row['original']==original[i]and cases.classify(original[i])=='success','exact successful row mapping');used.add(i)
  need(0<=rank<=4 and len(row['input_strides'])==len(row['seed_strides'])==rank,'full shapes and layouts')
  need(row['output_shape']==row['shape']and row['requires_grad']is True and row['direct_leaf']is True and row['leaf_mode']=='view','real strided gradient leaves')
  need(type(row['training'])is bool and type(row['wire_training'])is int and row['wire_training']==int(row['training']),'explicit training or inference mode')
  extent,physical=cases.storage(row['shape'],row['input_strides'],row['input_offset'],row['original']['input_words'])
  seed_extent,seed=cases.storage(row['shape'],row['seed_strides'],row['seed_offset'],row['original']['seed_words'])
  need(row['root_shape']==[extent]and row['root_hex']==physical and row['seed_extent']==seed_extent and row['seed_root_hex']==seed,'all physical bytes, offsets and gaps')
 invalid=[r for r in rejected if r['reference_parity_claimed']]
 need(len(invalid)==72 and all(r['dtype']==0 and r['expected_status']==1 for r in invalid),'all original forward parameter refusals')
 for row in invalid:
  i=row['original_index'];need(i not in used and row['original']==original[i]and cases.classify(original[i])=='refusal','exact original refusal mapping');used.add(i)
 need(used==set(range(1826)),'every original row exactly once')
 bounded=[r for r in rejected if r['dtype']!=0]
 need(len(bounded)==22 and {r['dtype']for r in bounded}==set(range(1,7))and all(r['expected_status']==7 and r['reference_parity_claimed']is False for r in bounded),'bounded dtype refusal has no reference parity credit')
 private=[r for r in bounded if r['dtype']==3]
 need(len(private)==2 and all(r['shape']==[]and len(bytes.fromhex(r['root_hex']))==8 for r in private),'actual private scalar64 shape')
 modes=[r for r in rejected if r['family']=='explicit-mode-boundary']
 need(len(modes)==6 and {r['wire_training']for r in modes}=={2,1<<63,(1<<64)-1}and all(r['expected_status']==1 and not r['reference_parity_claimed']for r in modes),'raw mode boundaries')
 roles={'repeat','release-root-first','release-view-first','saved-version','output-version','late-error','default-saved-free','release-without-backward','saved-noise-version','release-generator-first','generator-state-change-after-forward'}
 for training in(False,True):
  half=[r for r in lifecycle if r['training']is training];need(len(half)==58 and len([r for r in half if r['direct']])==3,'both complete lifetime mode sets')
  for name in('overlap','dense-singleton','empty','transposed','scalar-view'):need({r['mode']for r in half if r['name']==name}==roles,'all lifetime roles for every view layout')
