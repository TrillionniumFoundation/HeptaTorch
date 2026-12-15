import copy,fnmatch,hashlib,json,yaml
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def pin(text):
 raw=text.encode();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
before=yaml.load(row['before']['text'],Loader=yaml.BaseLoader);after=yaml.load(row['after']['text'],Loader=yaml.BaseLoader)
need(row['after']['text'].replace(row['inserted_line'],'')==row['before']['text'],'whole byte inverse')
for kind in ('before','after'):
 need(pin(row[kind]['text'])=={k:row[kind][k] for k in ('bytes','sha256','git_blob_sha1')},'whole source identity')
expected=copy.deepcopy(before);events=[]
negative='!tests/public_sgd_owned_state_reference_v2/**'
def matches(patterns,path):
 active=False
 for pattern in patterns:
  negate=pattern.startswith('!');body=pattern[1:] if negate else pattern
  if fnmatch.fnmatchcase(path,body):active=not negate
 return active
for event,value in expected['on'].items():
 if isinstance(value,dict) and 'paths' in value:
  patterns=value['paths'];need(negative not in patterns and patterns[-1]=='!tests/typed_saved219_v1/**','precise final old exclusion')
  patterns.append(negative);events.append(event)
  old=before['on'][event]['paths'];new=after['on'][event]['paths']
  for path in ('tests/public_sgd_owned_state_reference_v2/check.py','tests/public_sgd_owned_state_reference_v2/origin/check.py'):
   need(matches(old,path) and not matches(new,path),'only separately governed new source is excluded')
  for path in ('tests/current_runtime_process.py','tests/public_sgd_owned_state_reference_v20/check.py','tools/archive_evidence.py','tests/typed_saved219_v1/check.py'):
   need(matches(old,path)==matches(new,path),'all original unrelated trigger decisions retained')
need(len(events)==row['count'] and expected==after,'complete parsed YAML unchanged outside exact path filters')
print(json.dumps(dict(path=row['path'],status='PASS_PRECISE_NEW_DOMAIN_FILTER',events=events,before=pin(row['before']['text']),after=pin(row['after']['text']),full_jobs_unchanged=True,whole_inverse=True),sort_keys=True))
