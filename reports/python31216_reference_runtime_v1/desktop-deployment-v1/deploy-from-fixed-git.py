#!/usr/bin/env python3
import gzip,hashlib,json,os,re,shutil,stat,subprocess,sys,time,traceback,urllib.request
from pathlib import Path
MANIFEST = json.loads(r'''{"schema":"heptatorch.reference-python31216.fixed-git-transport.v1","repository":"TrillionniumFoundation/HeptaTorch","ref":"4fdac28b4b202065212d2343efb2032c70b648c7","transport_root":"/tmp/heptatorch-python31216-runtime-git-transport-c10d-v1","deployment_root":"/tmp/heptatorch-python31216-runtime-desktop-c10d-v1","archive_sha256":"5635e66b37c5cbc87e06de971ffec4bb6e92feed6a155018039ca9336df4700b","archive_bytes":33196128,"manifest_sha256":"e7aa2de3bf3e5fdb02486a46a45fc1588762c3f088dfa0b7203f6433ddb3f2cc","files":[{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/actual-tool-records.json","bytes":7578,"sha256":"d41989f90f2e0f6f22d690e1d93d1f74fbd976c8626852795ed85181943f2c7d","git_sha":"e8bdb5630bd18a1ad8de03847284fad5dc6d20c7"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-000.bin","bytes":1048572,"sha256":"5216e59621e716edfa7ea3327b7ef4ce858164974c4d8260ac66493ed4fe526d","git_sha":"e5f022917fb7c3036414ae0a3b7f75243731c477"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-001.bin","bytes":1048572,"sha256":"e8854fb3c8f7c63783a5df5ce66de2f1c62f472f2ab00110f758c0317e51e66b","git_sha":"fb830221571d54546c0515ec062d6f9fdce1d602"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-002.bin","bytes":1048572,"sha256":"89a322e4e5256d9ae952d627a3422951f91bb213ea0b8408dc445baf3492a980","git_sha":"ac18521714569382580ac7d4cac389aa30f1dafe"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-003.bin","bytes":1048572,"sha256":"96db2490675bdb8fab27adc8c222a82e36f519fe21d23e7b681169921aba609e","git_sha":"a1bc1904456a28efe693278cf7efe4b02cbbd070"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-004.bin","bytes":1048572,"sha256":"f6f4617d546d50631bcafe27fc3b275da1a74a6642b06b8f6bb3a184ac2c17bd","git_sha":"b9003dcda51203c54f0a445ab6e83e61e4c847e7"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-005.bin","bytes":1048572,"sha256":"fc307ddd61df17576081a206b08009e2bcaeba8f78dd302b5c132100987affaa","git_sha":"63839dd3bbab24dfc06abc4b3e6e2764eb203f38"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-006.bin","bytes":1048572,"sha256":"229e5782e8a47666aa8cf9edae6eb77041335c05998b3b4b4746dd8fce131289","git_sha":"1a93856e4b5a8ab821533a965e1319c4b4d0d589"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-007.bin","bytes":1048572,"sha256":"a42ce2705c7425394dd0632dfa745d8f31f418bf792962e2c3a4cdda8ecb3510","git_sha":"8304f8688bc8af778265532c230d49e3a6dd6a99"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-008.bin","bytes":1048572,"sha256":"ba230b80da12b03455cf404b560c2cd21ddfd4ed0964d1dc589169f255823647","git_sha":"10b0dab13f71d9963f66f29c615971777b74ae97"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-009.bin","bytes":1048572,"sha256":"2b763dba4ea44b1771c953244af3417ac7bdba71e3ac0b4fad02f21a850ed7a6","git_sha":"bf9032a8a9811a3a3f585cdba0873d0ad9f305bc"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-010.bin","bytes":1048572,"sha256":"b86dae6cbfd576e9309a90811f8169b58ab258f488925294830fdc5c1752227b","git_sha":"5e779486704eb8042bab09baa9e6beceaf76379e"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-011.bin","bytes":1048572,"sha256":"dce87bb2bca265c778885c0be7ae60eec2d19baf51b977d54d33be15044aafa1","git_sha":"1ecf0874416584c60f9684a4253e02428814311e"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-012.bin","bytes":1048572,"sha256":"539ac81e66b08ca01dfcea5da941856691dd3e179b418ab16cb9bbcfe494c785","git_sha":"8c9cedc59280a36d3852351e9816d42315b8b134"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-013.bin","bytes":1048572,"sha256":"806aa43883d6d85e94c6ba2724b2cedfc4c7f8426fe548cd3ed50c0b6afe12b5","git_sha":"4d55767fd03767c00092494957ac052670de294e"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-014.bin","bytes":1048572,"sha256":"ce4ff4e28e8349388690d1c4aa786c380d928a970f771e3dfb1587efa92198e0","git_sha":"648ca16478aebe1c3ca14d1759544654324d3e7b"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-015.bin","bytes":1048572,"sha256":"1a393eb8ac88ecbc35cc8821fbc0d2c0d5c4951c28c7d3b1d992de6f65b040fc","git_sha":"4613b3b27f311ccf7c68578cd74aa557860b2b9e"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-016.bin","bytes":1048572,"sha256":"eeedcaecffe83ca92a07a34f664c70a8365599f80f602cd909a7d205950199b5","git_sha":"5cb44174b48cfe5b3322a514d75559cb6363f886"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-017.bin","bytes":1048572,"sha256":"3b89b8adfa1cb638e071e7c45eed26f22b98d2e0fd22e4e02785287646add5aa","git_sha":"bb32899ce80bee9d2fc7abff62d5033a8dabb370"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-018.bin","bytes":1048572,"sha256":"613628feb8ead2972db726239db890c138c37a4eac6b5da4b70de7dd3524895b","git_sha":"7349ea782ff175afa68bb93a45969dbc3a7db4b3"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-019.bin","bytes":1048572,"sha256":"6f69270aad730170e6cb585ae694eb8e8b737c42a492fd9231512ac3f154d25a","git_sha":"9dad56fc11189e09a4bc4a22f535a04fc3f5fbd4"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-020.bin","bytes":1048572,"sha256":"8fa5219306d4d86ab792be0864cb2ca073eb52c4ce2f6418267add44b90f5646","git_sha":"a07244f302cd17da9d3f416e7649dfae4c949013"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-021.bin","bytes":1048572,"sha256":"802d90f9da6e5537f729ea9b02cdfcdd3a1f6d369e86954cce9c78cd5e19b390","git_sha":"c70483a6c06e8a521b98c07f37ec8db9048d7e7a"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-022.bin","bytes":1048572,"sha256":"57d66504c443dbc1f461ba5ee205d32e51aacbc0f09ca4866cf81495b05761e1","git_sha":"9c55a3050688dc213d63af3433ec84b5890cbfca"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-023.bin","bytes":1048572,"sha256":"29933d0d392fbe2f826271e170bd8d9a605708695f2030a023fc0bd48692b323","git_sha":"3bd0be8ff56986c16727249f61e674ccc260b7b8"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-024.bin","bytes":1048572,"sha256":"70e0ebf1ea618a8c8b837e790365793adccece80e7cf07580b542cf3814580cb","git_sha":"8342ea389fe5949786769ac6e895363faba2e889"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-025.bin","bytes":1048572,"sha256":"e62a04e7aa98f2e63f02c2f88cc1b13b053bf9c3b33f8e3101ce3bda62b8ce30","git_sha":"5f5895796d4c53f0fa384b60a87f87e91caf8c11"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-026.bin","bytes":1048572,"sha256":"bcc6c62e81ae36365250a484be3e3de805139895b627fbf75ef0d1cf80c1077d","git_sha":"a5f105426c6eefd8c14ab7c38988173e5e7d8e8b"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-027.bin","bytes":1048572,"sha256":"fb6745eb8b21df7c3bc4952080dae3fe3986a9bc87743ec7885a3f7fa106a9d5","git_sha":"9de3e8cd16b096bf0583c112abe1eff0c7c0dbbc"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-028.bin","bytes":1048572,"sha256":"7e34001aa475f77a031716313fe1d57091709d31ae62da08798e8fcc65e583e5","git_sha":"4bfe0416d19f174aff54b93dada7e91ce57ac75a"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-029.bin","bytes":1048572,"sha256":"d775f804221ff551e4c2780e20c16bb0cc64b114799cd3e2850d0c01422f7c04","git_sha":"ff756aa774be1ff88573114148e6e423e31b2ad6"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-030.bin","bytes":1048572,"sha256":"9e5497ceb43578317edf1c4f245640c175b0d6af2eec4ad22fae7af3897547b8","git_sha":"ffc749aa83ed9ed5b508ce81cee9c95228dfb312"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/archive-xz/part-031.bin","bytes":690396,"sha256":"794248791edb3394ace318a2166cca05855c9ef68657c4a0e75ab9b89f4b77a9","git_sha":"6e1193930c68e1a465e010e4dbf95354a65300b4"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/complete-local-deployment-report.json.gz","bytes":240802,"sha256":"380ea21179e7a9a3f7e7455d36884124d9b837dd38e7128b97a17bb1230e402b","git_sha":"7db6a7524164a31f61ec5d9baaf6dcc553042bc6"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/index.json","bytes":11163,"sha256":"dd9004589aff941645d03ddab8fc32d7dbdc0ba10350874a4b41fec09947fab6","git_sha":"d3a828d7bffd24034ffefeb490529be661d1c842"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/local-probe-request.json","bytes":1094,"sha256":"2c6f302ec38e824ad00b428891719b8dfe201517aef3feceb69f32159726a4f9","git_sha":"bf79affb87d206f75eb34837f3f117e489be6a2a"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/local-probe-terminal.json","bytes":129,"sha256":"e2175a58f885333e61e467616b7b792c92dfb2f19875d0c996379c200161a65d","git_sha":"a16825d22020cbd7eff75338181f27bbb31520db"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/local-probe.stderr","bytes":0,"sha256":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855","git_sha":"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/local-probe.stdout","bytes":583,"sha256":"dfbe0fa516071f25ede6e26b02a5cd56b9bbe0f8c3d0295f6044f03d716d1815","git_sha":"12615664a6fcf0230fff93006bf81cb8a0f24648"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/package-report.json","bytes":1016,"sha256":"84bfc4ca0ad91b0f95d1b1d377afba9fe0a602f5972a565f5622b5232969139e","git_sha":"48b2d2c7086161117a518274d5eac54e46df08ed"},{"path":"reports/python31216_reference_runtime_v1/runtime-package-v1/runtime-member-manifest.json.gz","bytes":198776,"sha256":"c78f6e0149c13971cd3d52ca19bbf1bda0fc8d70d0120e2cd6a10867cc98e13c","git_sha":"26a5774c53fef0791fc282d1b12a4e064cbd914f"},{"path":"tools/ci/python31216_runtime_deploy_v1/README.md","bytes":3461,"sha256":"fbda765ab0c2bed4daa30711c6aec1a8c3904d5601ec5ac51ca99454e05b1c20","git_sha":"b68479bd05e8569c9747fe47af45d053a95fee4b"},{"path":"tools/ci/python31216_runtime_deploy_v1/deploy.py","bytes":10350,"sha256":"92fed2c0bea2904eec3ab2d65ba09711d3d44497e2b9e140fbd6ef7c153cdc2d","git_sha":"4e22f8ef51b1b520eaccee84b82bafa4308c995e"},{"path":"tools/ci/python31216_runtime_deploy_v1/package.py","bytes":8288,"sha256":"2f344f8e2ddaeb56fd4f2ae7859bf771d4df28a87bedcc993d9a4f3ae3666ae9","git_sha":"60d2f9c553446216f381379249783b231f7eba7e"}]}''')

def need(ok, message):
    if not ok: raise RuntimeError(message)

def sha(raw): return hashlib.sha256(raw).hexdigest()
def physical(st): return {k:getattr(st,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')}
def dump(path, value):
    raw=value if type(value) is bytes else (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
    with path.open('xb') as handle: handle.write(raw)
    path.chmod(0o644)
    need(path.read_bytes()==raw,'complete newly written file')
    return dict(path=str(path),bytes=len(raw),sha256=sha(raw))
def read(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'regular single-link file')
    with path.open('rb') as handle:
        need(physical(os.fstat(handle.fileno()))==physical(a),'same opened file')
        raw=handle.read()
        need(physical(os.fstat(handle.fileno()))==physical(a),'unchanged opened file')
    need(physical(path.lstat())==physical(a) and len(raw)==a.st_size,'whole unchanged input')
    return raw,physical(a)

def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,'isolated transport')
    need(MANIFEST['repository']=='TrillionniumFoundation/HeptaTorch' and re.fullmatch('[0-9a-f]{40}',MANIFEST['ref']) is not None,'fixed repository commit')
    need(len(MANIFEST['files'])==44,'complete fixed package population')
    root=Path(MANIFEST['transport_root'])
    need(root.is_absolute() and root.parent.resolve(strict=True)==root.parent and not root.exists() and not root.is_symlink(),'new independent transport destination')
    need(shutil.disk_usage(root.parent).free>=2*(1<<30),'room for interpreter-only transport')
    root.mkdir(mode=0o700)
    dump(root/'fixed-inputs.json',MANIFEST)
    dump(root/'executed.py',Path(__file__).read_bytes())
    rows=[]
    try:
        for row in MANIFEST['files']:
            rel=Path(row['path'])
            need(not rel.is_absolute() and '..' not in rel.parts and rel.as_posix()==row['path'],'canonical fixed source path')
            url='https://raw.githubusercontent.com/'+MANIFEST['repository']+'/'+MANIFEST['ref']+'/'+row['path']
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'HeptaTorch-fixed-reference-runtime-transport'}),timeout=60) as response:
                need(response.status==200,'complete immutable HTTP response')
                raw=response.read(row['bytes']+1)
            need(len(raw)==row['bytes'] and sha(raw)==row['sha256'],'whole immutable Git source')
            need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_sha'],'complete Git object identity')
            target=root/'repository'/rel;target.parent.mkdir(parents=True,exist_ok=True)
            dump(target,raw);check,identity=read(target);need(check==raw,'complete new local source')
            rows.append(dict(row,absolute_path=str(target),physical=identity))
        index=json.loads((root/'repository/reports/python31216_reference_runtime_v1/runtime-package-v1/index.json').read_bytes())
        chunks=[];offset=0
        for part in index['archive']['parts']:
            raw,identity=read(root/'repository'/part['path'])
            need(part['offset']==offset and len(raw)==part['bytes'] and sha(raw)==part['sha256'],'ordered complete original archive segment')
            chunks.append(raw);offset+=len(raw)
        archive_raw=b''.join(chunks)
        need(offset==MANIFEST['archive_bytes'] and sha(archive_raw)==MANIFEST['archive_sha256'],'whole reconstructed archive')
        archive=root/'runtime.tar.xz';dump(archive,archive_raw)
        deploy=root/'repository/tools/ci/python31216_runtime_deploy_v1/deploy.py'
        argv=[sys.executable,'-I','-S','-B',str(deploy),'--archive',str(archive),'--expected-sha256',MANIFEST['archive_sha256'],'--expected-bytes',str(MANIFEST['archive_bytes']),'--expected-manifest-sha256',MANIFEST['manifest_sha256'],'--output',MANIFEST['deployment_root']]
        request=dict(argv=argv,cwd=str(root),timeout_seconds=300,system_interpreter_replaced=False)
        dump(root/'deployment-request.json',request)
        start=time.monotonic()
        try:
            result=subprocess.run(argv,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=300,check=False)
            stdout,stderr=result.stdout,result.stderr
            terminal=dict(exit_code=result.returncode,timed_out=False,elapsed_seconds=time.monotonic()-start,stdout_bytes=len(stdout),stderr_bytes=len(stderr))
        except subprocess.TimeoutExpired as error:
            stdout,stderr=error.stdout or b'',error.stderr or b''
            terminal=dict(exit_code=None,timed_out=True,elapsed_seconds=time.monotonic()-start,stdout_bytes=len(stdout),stderr_bytes=len(stderr))
        dump(root/'deployment.stdout',stdout);dump(root/'deployment.stderr',stderr);dump(root/'deployment-terminal.json',terminal)
        need(terminal['exit_code']==0 and not terminal['timed_out'] and stderr==b'','actual full desktop deployment')
        summary=json.loads(stdout)
        deployment_report=Path(MANIFEST['deployment_root'])/'deployment-report.json'
        raw,identity=read(deployment_report)
        need(len(raw)==summary['report_bytes'] and sha(raw)==summary['report_sha256'],'complete actual desktop report')
        report=json.loads(raw)
        need(report['status']=='PASS_COMPLETE_RELOCATED_PYTHON31216_RUNTIME_ONLY' and report['actual_probe']['version_info']==[3,12,16] and len(report['members'])==4272 and report['all_runtime_members_unchanged'] is True,'actual entire deployed interpreter')
        compressed=gzip.compress(raw,compresslevel=9,mtime=0)
        need(gzip.decompress(compressed)==raw,'complete compressed report CRC/EOF')
        saved_report=dump(root/'desktop-complete-deployment-report.json.gz',compressed)
        for row in rows:
            raw,identity=read(Path(row['absolute_path']))
            need(identity==row['physical'] and len(raw)==row['bytes'] and sha(raw)==row['sha256'],'all complete fixed inputs unchanged')
        final=dict(schema='heptatorch.reference-python31216.fixed-git-desktop-deployment.v1',status='PASS_COMPLETE_GIT_TRANSPORT_AND_ACTUAL_DESKTOP_PYTHON31216_ONLY',inputs=rows,all_inputs_unchanged=True,archive=dict(bytes=len(archive_raw),sha256=sha(archive_raw)),actual_deployment=summary,complete_deployment_report_gzip=saved_report,source_commit=MANIFEST['ref'],Torch_executed=False,HIA_native_executed=False,original35_execution_qualified=False)
        descriptor=dump(root/'transport-report.json',final)
        print(json.dumps(dict(status=final['status'],executable=summary['executable'],runtime_root=summary['runtime_root'],transport_report=descriptor,complete_deployment_report_gzip=saved_report),sort_keys=True),flush=True)
    except BaseException:
        dump(root/'failure.json',dict(status='FAIL_REFERENCE_RUNTIME_TRANSPORT_OR_DEPLOYMENT',completed_fixed_inputs=rows,traceback=traceback.format_exc(),Torch_executed=False,HIA_native_executed=False))
        raise

if __name__=='__main__':main()

