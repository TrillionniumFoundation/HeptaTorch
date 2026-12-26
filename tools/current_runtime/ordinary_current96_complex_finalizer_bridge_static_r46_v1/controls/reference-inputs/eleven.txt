CHECKS = {
    'python_matches': (OBSERVED['python']['implementation'] == EXPECTED['python']['implementation']
                       and OBSERVED['python']['version'] == EXPECTED['python']['version']),
    'platform_matches': OBSERVED['platform'] == EXPECTED['platform'],
    'version_backend_matches': (OBSERVED['version'] == EXPECTED['version']
                                and OBSERVED['backend_versions'] == EXPECTED['backend_versions']),
    'git_matches_oracle_build_pin': OBSERVED['git_commit'] == EXPECTED['git_commit'],
    'distribution_version_matches': OBSERVED.get('distribution_version') == EXPECTED['version'],
    'direct_url_matches': DIRECT.get('url') == EXPECTED['wheel']['url'],
    'direct_url_archive_sha256_matches': DIRECT.get('archive_info', {}).get('hashes', {}).get('sha256') == EXPECTED['wheel']['sha256'],
    'pip_report_url_matches': DOWNLOAD.get('url') == EXPECTED['wheel']['url'],
    'pip_report_archive_sha256_matches': DOWNLOAD.get('archive_info', {}).get('hashes', {}).get('sha256') == EXPECTED['wheel']['sha256'],
    'pip_report_version_matches': OBSERVED.get('install_report', {}).get('metadata_version') == EXPECTED['version'],
    'pip_report_requested': OBSERVED.get('install_report', {}).get('requested') is True,
}