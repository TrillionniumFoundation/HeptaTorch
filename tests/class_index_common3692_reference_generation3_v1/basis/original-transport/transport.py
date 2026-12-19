"""Explicit complete preinstalled gh metadata and artifact-cache transport."""
import hashlib
import json
from pathlib import Path

class Transport:
    def __init__(self, common, config_path, config_sha, fixed, own, own_sha, inverse_path):
        self.common = common
        self.need = common.need
        self.config_path = Path(config_path).resolve(strict=True)
        raw = common.read(self.config_path)
        self.need(common.bytes_pin(raw)['sha256'] == config_sha, 'whole caller-pinned gh transport configuration')
        self.config = json.loads(raw)
        self.need(self.config['schema'] == 'heptatorch.fixed215.official-gh-transport.v4'
                  and self.config['repository'] == 'TrillionniumFoundation/HeptaTorch',
                  'explicit actual gh transport and authorized repository')
        self.fixed, self.own, self.own_sha = fixed, own, own_sha
        self.inputs = common.source_manifest(own, own_sha)
        self.inputs[str(self.config_path)] = common.identity(self.config_path)
        self.inputs[str(inverse_path)] = common.identity(inverse_path)
        self.metadata = {}
        for suffix, entry in self.config['metadata'].items():
            path = Path(entry['path']).resolve(strict=True)
            data = common.read(path, common.simple(entry))
            self.inputs[str(path)] = common.identity(path)
            self.metadata[suffix] = (json.loads(data), data)
        list_path = Path(self.config['whole_artifact_list']['path']).resolve(strict=True)
        self.artifact_list = json.loads(common.read(list_path, common.simple(self.config['whole_artifact_list'])))
        self.inputs[str(list_path)] = common.identity(list_path)
        self.need(len(self.artifact_list['artifacts']) == 34, 'complete original preserver artifact list')
        for row in self.config['artifacts']:
            suffix = '/actions/artifacts/' + str(row['id'])
            found = [item for item in self.artifact_list['artifacts'] if item['id'] == row['id']]
            self.need(len(found) == 1 and self.metadata[suffix][0] == found[0],
                      'every selected metadata row equals its whole original actual gh artifact-list row')
        for row in self.config['complete_gh_process_authorities']:
            path = Path(row['path']).resolve(strict=True)
            self.need(common.simple(common.identity(path)) == common.simple(row),
                      'every complete gh process authority and stream byte')
            self.inputs[str(path)] = common.identity(path)
        self.need(len(self.config['artifacts']) == 4
                  and {r['id'] for r in self.config['artifacts']} == {16999585935,16999675490,16999780419,16998044129},
                  'only the complete four fixed official artifacts')
        self.downloads = []
    def validate(self, pins, repository):
        self.need(pins['repository'] == self.config['repository']
                  and self.common.source_manifest(self.fixed, '39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'),
                  'entire unmodified original fixed source producer')
        wanted = {row['id']: row for row in pins['artifacts']}
        for row in self.config['artifacts']:
            self.need(row['pin'] == wanted[row['id']], 'all artifact IDs and complete original source pins')
        self.need(set(self.metadata) == {'/actions/runs/49777691222','/actions/runs/49794379678'}
                  | {'/actions/artifacts/'+str(x) for x in wanted}, 'all exact original run and artifact metadata routes')
        self.common.unchanged(self.inputs)
    def api(self, suffix):
        self.need(suffix in self.metadata, 'only exact whole previously obtained official metadata')
        value, raw = self.metadata[suffix]
        return value, raw
    def producer_inputs(self):
        self.common.unchanged(self.inputs)
        return dict(self.inputs)
    def download(self, wanted, destination):
        row = next((r for r in self.config['artifacts'] if r['id'] == wanted['id']), None)
        self.need(row is not None and row['pin'] == wanted, 'exact requested original artifact')
        source = Path(row['cache_path']).resolve(strict=True)
        before = self.common.identity(source)
        self.need(self.common.simple(before) == self.common.simple(wanted) and before['nlink'] == 1,
                  'entire original cache artifact without aliases')
        h, size = hashlib.sha256(), 0
        with source.open('rb') as original, destination.open('xb') as target:
            while block := original.read(self.common.CHUNK):
                h.update(block)
                size += len(block)
                self.need(size <= wanted['bytes'], 'entire fixed artifact size bound')
                target.write(block)
        self.need(dict(bytes=size,sha256=h.hexdigest()) == self.common.simple(wanted)
                  and self.common.identity(source) == before
                  and self.common.simple(self.common.identity(destination)) == self.common.simple(wanted),
                  'all original artifact bytes copied, complete EOF and both full files reread')
        result = dict(artifact_id=wanted['id'], transport='preinstalled-gh-api-complete-official-artifact-cache-v4',
                      source_cache_before=before, source_cache_after_equal=True,
                      complete_download_process_authority=row['complete_download_authority'],
                      final_complete_artifact=self.common.identity(destination),
                      cache_is_temporary_transport_copy=True, **self.common.simple(wanted))
        self.downloads.append(result)
        return result
