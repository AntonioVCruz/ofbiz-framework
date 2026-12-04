#!/usr/bin/env python3
# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements. See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership. The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License. You may obtain a copy of the License at
#
# https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied. See the License for the
# specific language governing permissions and limitations
# under the License.
"""Run an explicitly approved OFBiz suite; never replace its baseline."""

from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET


def sanitized(text, token):
    text = text.replace(token, '[REDACTED]') if token else text
    return re.sub(r'(https?://[^\s?]+)\?[^\s]+', r'\1?[QUERY OMITTED]', text)


def status(suite, token, branch=None, labels=None):
    parameters = {'branchName': branch} if branch else {}
    if labels:
        parameters['labels'] = ','.join(labels)
    query = '?' + urllib.parse.urlencode(parameters) if parameters else ''
    request = urllib.request.Request(
        f'https://app.testrigor.com/api/v1/apps/{suite}/status{query}',
        headers={'auth-token': token, 'Accept': 'application/json',
                 'User-Agent': 'ofbiz-e2e-ci/1.0'})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            code = response.status
            body = json.loads(response.read())
    except urllib.error.HTTPError as error:
        if error.code == 404 and branch is not None:
            return 404, {}
        raise RuntimeError(f'Suite access/status check failed: HTTP {error.code}') from None
    return code, body


def require_idle(code, new_branch=False):
    # CLI 3.0.0 treats 227/228 as queued/running and 229/230 as cancelled/failed.
    # A new suite without an established terminal status must be initialized first.
    if code not in (200, 229, 230) and not (new_branch and code == 404):
        raise RuntimeError(f'Refusing to start: busy or unrecognized suite status HTTP {code}')


def run_id(body):
    match = re.search(r'/runs/([a-zA-Z0-9]+)', body.get('detailsUrl', ''))
    return match.group(1) if match else None


def selected_cases(files, selection):
    available = {path.stem for path in files}
    if len(available) != len(files):
        raise RuntimeError('The supplied case files have ambiguous names')
    if not isinstance(selection, dict):
        raise RuntimeError('Case selection must be a JSON object mapping names to UUIDs')
    if not selection:
        return [path.stem for path in files], []
    if any(name not in available for name in selection):
        raise RuntimeError('Selected case names must match the checked-out case files')
    recovery = {path.stem for path in files if path.name.startswith(('TC-05 ', 'GUIDE-01 '))}
    if len(recovery) != 2 or set(selection) != recovery:
        raise RuntimeError('Focused selection must contain both TC-05 and GUIDE-01')
    identities = list(selection.values())
    if any(not isinstance(value, str) or not re.fullmatch(
            r'[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}', value)
           for value in identities):
        raise RuntimeError('Each selected case requires a valid testRigor case UUID')
    if len(set(value.lower() for value in identities)) != len(identities):
        raise RuntimeError('Selected case UUIDs must be unique')
    return list(selection), identities


def junit_result(path, expected, started, selection=None):
    if not path.is_file() or path.stat().st_mtime < started:
        raise RuntimeError('A fresh JUnit report is required')
    tree = ET.parse(path)
    cases = list(tree.iter('testcase'))
    totals = {kind: len(list(tree.iter(tag))) for kind, tag in (
        ('tests', 'testcase'), ('failures', 'failure'), ('errors', 'error'), ('skipped', 'skipped'))}
    if len(cases) != len(expected):
        raise RuntimeError('JUnit case names or execution multiplicity differ from the supplied scope')
    if any(totals[key] for key in ('failures', 'errors', 'skipped')):
        raise RuntimeError('JUnit reports failures, errors or skipped executions')
    for group in tree.iter():
        if group.tag in ('testsuite', 'testsuites'):
            for key, tag in (('tests', 'testcase'), ('failures', 'failure'),
                             ('errors', 'error'), ('skipped', 'skipped')):
                if key in group.attrib and int(group.get(key)) != len(list(group.iter(tag))):
                    raise RuntimeError('Declared JUnit totals do not match its executions')
    if any(case.get('status') != 'success' for case in cases):
        raise RuntimeError('JUnit contains a non-success execution')
    identities = []
    selected_names = {identity.lower(): name for name, identity in (selection or {}).items()}
    for case in cases:
        uuid = next((p.get('value') for p in case.iter('properties')
                     if p.get('name') == 'testCaseUuid'), None)
        if not uuid:
            raise RuntimeError('JUnit is missing a case identity')
        name = case.get('name')
        if selection:
            selected_name = selected_names.get(uuid.lower())
            if selected_name is None or name not in (selected_name, 'Test Case UUID=' + uuid):
                raise RuntimeError('JUnit case identities differ from the explicitly selected scope')
            name = selected_name
        identities.append({'name': name, 'uuid': uuid})
    if Counter(case['name'] for case in identities) != Counter(expected):
        raise RuntimeError('JUnit case names or execution multiplicity differ from the supplied scope')
    if len({case['uuid'] for case in identities}) != len(identities):
        raise RuntimeError('JUnit repeats a case identity')
    task = next((p.get('value') for p in tree.iter('properties')
                 if p.get('name') == 'taskId'), None)
    if not task:
        raise RuntimeError('JUnit is missing the run identity')
    return {'totals': totals, 'cases': identities, 'runId': task}


def main():
    root = Path(__file__).resolve().parents[3]
    token = os.environ.get('TESTRIGOR_API_KEY', '')
    suite = os.environ.get('TESTRIGOR_SUITE_ID', '')
    if not token or not re.fullmatch(r'[a-zA-Z0-9]+', suite):
        raise RuntimeError('The CI token and explicit suite ID are required')
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
    if revision != os.environ.get('OFBIZ_E2E_COMMIT'):
        raise RuntimeError('Checked-out source differs from the approved workflow revision')
    branch = 'ci/' + os.environ['OFBIZ_E2E_BRANCH']
    version = subprocess.check_output(['testrigor', '--version'], text=True)
    if not re.search(r'/3\.0\.0(?:\s|$)', version):
        raise RuntimeError('Expected testRigor CLI 3.0.0')
    if subprocess.check_output(['node', '--version'], text=True).strip() != 'v22.15.0':
        raise RuntimeError('Expected Node 22.15.0')
    directory = Path(os.environ['OFBIZ_E2E_ARTIFACT_DIR']).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    report = directory / 'junit.xml'
    if report.exists():
        raise RuntimeError('Refusing to reuse an existing JUnit path')
    files = sorted((root / 'tests/E2E/test-cases').glob('*.yaml'))
    files += sorted((root / 'tests/E2E/guides').glob('*.yaml'))
    selection = json.loads(os.environ.get('OFBIZ_E2E_CASES', '{}'))
    expected, selected_ids = selected_cases(files, selection)
    labels = ['ofbiz-page-load-recovery'] if selected_ids else []
    if not expected or len(set(expected)) != len(expected):
        raise RuntimeError('The supplied case scope is empty or ambiguous')
    metadata = {
        'suiteId': suite, 'sourceSha': revision, 'harnessSha': revision,
        'branch': branch, 'cliVersion': '3.0.0', 'nodeVersion': '22.15.0',
        'expectedCases': expected, 'expectedExecutions': len(expected),
        'selectedCaseIds': selection,
        'selectedLabels': labels,
        'targetUrl': 'https://localhost:8443/catalog/control/login',
        'runtimeSettings': {'useParallelCombinator': False},
        'harnessFileHashes': {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
                              for path in sorted((root / 'tests/E2E').rglob('*')) if path.is_file()},
        'approvalScope': 'Repository opt-in, manually dispatched default branch, approved OFBiz suite with exclusive run access',
        'diagnosticLimit': 'JUnit/status checks do not establish absence of step warnings/retries; review the run before counting a clean reliability streak.'}
    exit_code = 1
    previous_runs = set()
    try:
        image = subprocess.check_output(
            ['docker', 'inspect', '--format', '{{.Image}}', os.environ['OFBIZ_E2E_NAME']], text=True).strip()
        metadata['imageId'] = image
        for selected in (None, branch):
            code, body = status(suite, token, selected)
            require_idle(code, new_branch=selected is not None)
            if run_id(body):
                previous_runs.add(run_id(body))
        with tempfile.TemporaryDirectory(prefix='ofbiz-e2e-vars-') as temporary:
            variables = Path(temporary) / 'variables.json'
            # Public synthetic credentials from the isolated OFBiz demo image only.
            variables.write_text(json.dumps({'ofbizUsername': 'admin', 'ofbizPassword': 'ofbiz'}))
            variables.chmod(0o600)
            command = ['testrigor', 'test-suite', 'run', suite,
                       '--localhost', '--url', metadata['targetUrl'],
                       '--branch', branch, '--commit', revision,
                       '--test-cases-path', 'tests/E2E/{test-cases,guides}/*.yaml',
                       '--rules-path', 'tests/E2E/rules/*.txt',
                       '--settings-path', 'tests/E2E/settings.yaml',
                       '--variables-path', str(variables),
                       '--min-port', '49187', '--max-port', '49187',
                       '--junit-report-save-path', str(report)]
            if labels:
                command.extend(['--labels', ','.join(labels)])
            # Check again immediately before the CLI, which otherwise can cancel an active run.
            for selected in (None, branch):
                code, body = status(suite, token, selected)
                require_idle(code, new_branch=selected is not None)
                if run_id(body):
                    previous_runs.add(run_id(body))
            started = time.time()
            metadata['startedEpoch'] = started
            with (directory / 'cli.log').open('w', encoding='utf-8') as log:
                with subprocess.Popen(command, cwd=root, stdout=subprocess.PIPE,
                                      stderr=subprocess.STDOUT, text=True, encoding='utf-8',
                                      errors='replace') as process:
                    for line in process.stdout:
                        safe = sanitized(line, token)
                        log.write(safe)
                        log.flush()
                        print(safe, end='', flush=True)
                    exit_code = process.wait()
            metadata['cliExitCode'] = exit_code
        if report.exists():
            if report.stat().st_mtime < started:
                raise RuntimeError('The CLI returned a stale JUnit report')
            # Scrub values in XML nodes rather than breaking markup around URL attributes.
            raw = report.read_text(encoding='utf-8').replace(token, '[REDACTED]')
            report.write_text(raw, encoding='utf-8')
            tree = ET.parse(report)
            for element in tree.iter():
                if element.text:
                    element.text = sanitized(element.text, token)
                for key, value in element.attrib.items():
                    element.set(key, sanitized(value, token))
            tree.write(report, encoding='utf-8', xml_declaration=True)
        if exit_code == 0:
            result = junit_result(report, expected, started, selection)
            if selection and {case['name']: case['uuid'].lower() for case in result['cases']} != {
                    name: identity.lower() for name, identity in selection.items()}:
                raise RuntimeError('JUnit case identities differ from the explicitly selected scope')
            metadata['junit'] = result
            code, remote = status(suite, token, branch, labels)
            if code != 200 or run_id(remote) != result['runId'] or result['runId'] in previous_runs:
                raise RuntimeError('Final remote status/run identity does not match JUnit')
            metadata['runUrl'] = f'https://app.testrigor.com/test-suites/{suite}/runs/{result["runId"]}'
            metadata['result'] = 'Passed; exact JUnit scope and final remote run reconciled'
    except Exception as error:
        metadata['error'] = sanitized(str(error), token)
        if exit_code == 0:
            exit_code = 1
    finally:
        metadata['finishedEpoch'] = time.time()
        metadata['exitCode'] = exit_code
        (directory / 'run.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    return exit_code


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as error:
        print(sanitized(str(error), os.environ.get('TESTRIGOR_API_KEY', '')), file=sys.stderr)
        sys.exit(1)
