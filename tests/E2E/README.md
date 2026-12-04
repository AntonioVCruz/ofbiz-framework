<!--
Licensed to the Apache Software Foundation (ASF) under one
or more contributor license agreements. See the NOTICE file
distributed with this work for additional information
regarding copyright ownership. The ASF licenses this file
to you under the Apache License, Version 2.0 (the
"License"); you may not use this file except in compliance
with the License. You may obtain a copy of the License at

http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing,
software distributed under the License is distributed on an
"AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
KIND, either express or implied. See the License for the
specific language governing permissions and limitations
under the License.
-->

# OFBiz browser E2E coverage

Ten primary cases cover rendered business behavior, with three additional guide
flows demonstrating testRigor authoring and owned-data cleanup. See
[the coverage map](COVERAGE.md) and [the guide notes](guides/README.md).
The [optional CI workflow](CI.md) is manual-only and disabled by default.
On 2026-12-03, the complete 13-case set passed three consecutive clean cloud
branch runs on the source revision below. Each run had CLI exit 0, fresh JUnit
13/0/0/0, matching case/flow outcomes and verified guide cleanup, with no reported
step warnings. The five-run TC-01 evidence below remains historical evidence.

TC-01 logs into Catalog Manager, uses its dedicated ID lookup to find the seeded
`GZ-1000` product, and verifies the Internal Name and Product Name values on its
detail form before logging out. This covers rendered login, lookup, navigation
and field binding beyond the native product service tests. The controls were
inspected in cloud browser screenshots. The theme's unlabeled profile icon uses
a visual AI click after scrolling back to the header.

## Local application

Run through Linux Bash, WSL, or Git Bash with Docker available:

```bash
bash tests/E2E/scripts/install-ofbiz.sh up
bash tests/E2E/scripts/install-ofbiz.sh status
bash tests/E2E/scripts/install-ofbiz.sh logs
bash tests/E2E/scripts/install-ofbiz.sh restart
```

The installer builds the committed `HEAD` through the upstream Dockerfile's
`demo` target (JDK 25), exporting source with LF line endings. Uncommitted source
changes are not included. Set `OFBIZ_E2E_SOURCE_REF` to build another commit.
The image carries its source revision label. Plugins are not included unless
present in that committed source.

The default instance is `ofbiz-e2e-local` at
`https://localhost:8443/catalog/control/main`, bound only to `127.0.0.1`.
Set `OFBIZ_E2E_NAME` and `OFBIZ_E2E_PORT` to create another isolated instance.
Do not expose the demo environment. Its default account is documented in the
project README. Keep connection variables and test credentials outside Git.

Repeat installation reuses the same image, container and named volumes. Restart
preserves the database, configuration and credentials. Readiness checks the
rendered login form over HTTPS while accepting the development certificate;
browser certificate handling and cloud tunnel connectivity require separate
verification. No automatic container restart is used to hide startup failures.

For a fresh demo dataset, use a new namespace and unused port:

```bash
OFBIZ_E2E_PORT=18443 bash tests/E2E/scripts/install-ofbiz.sh reset ofbiz-e2e-reset-check
```

Reset starts fresh database/configuration volumes from the demo image. It
preserves the old instance, data, credentials, volumes and logs. The new instance
starts with the image's demo credentials. If the selected port is occupied,
startup fails; inspect `status`/`logs` and choose an unused port.

## testRigor

The CLI installed during development is `@testrigor/testrigor-cli` 3.0.0.
Use an explicitly designated suite and load its credential file into
`TESTRIGOR_API_KEY` for that process. Never put token values in arguments or Git.
Cloud execution and remote suite changes require separately approved scope.
Supply `ofbizUsername` and `ofbizPassword` as private run variables. The cases
expect English demo data and Catalog Manager as the starting application.
Primary cases read existing records and log out. Guide cases create unique
records or associations and verify their supported cleanup before logging out.

For an approved branch development run, set `OFBIZ_E2E_SUITE`, `OFBIZ_E2E_URL`,
`OFBIZ_E2E_VARIABLES` (a private JSON file containing the two login variables),
`OFBIZ_E2E_BRANCH`, `OFBIZ_E2E_COMMIT` (the checked-out application revision),
and `OFBIZ_E2E_JUNIT` (a new report path outside the checkout). Load the designated
token into `TESTRIGOR_API_KEY` for this process. With the local app ready:

```bash
testrigor test-suite run "$OFBIZ_E2E_SUITE" \
  --localhost --url "$OFBIZ_E2E_URL" \
  --branch "$OFBIZ_E2E_BRANCH" --commit "$OFBIZ_E2E_COMMIT" \
  --test-cases-path "tests/E2E/test-cases/*.yaml" \
  --rules-path "tests/E2E/rules/*.txt" \
  --variables-path "$OFBIZ_E2E_VARIABLES" \
  --settings-path tests/E2E/settings.yaml \
  --junit-report-save-path "$OFBIZ_E2E_JUNIT"
```

The CLI's `--branch` and `--commit` options select branch execution, which leaves
the saved baseline unchanged. An approved baseline synchronization omits both
options and records application and harness revisions separately. See the
[CLI documentation](https://testrigor.com/command-line/). A subsequent complete
baseline run also passed all 13 cases. Saved case/rule source, login variables
and the sequential default were verified separately. The recorded execution
configurations remain in the operator's private evidence.

Use forward slashes in file globs on Windows as well. File paths select supplied
inputs; saved suite content may add executions. Inspect the designated suite
and explicitly select the approved scope with supported label/UUID filters.
For primary runs that omit the guides, use `--excluded-labels ofbiz-guide` and
verify the actual case identities. To supply a single case, use its exact file
path. Guide inputs are under `tests/E2E/guides/*.yaml`; read their ownership and
cleanup requirements first. The three-run evidence covers the complete
unfiltered 13-case set.
Keep runs serial and check for active runs in the designated suite before
launching. File-bearing runs can persist supplied inputs/settings depending on
server behavior; include that effect in the approved scope. Authoritative
replacement with `--explicit-mutations` requires separate replacement approval
and a scoped backup. Do not add that flag to fix a development failure.

Require CLI exit 0, a fresh JUnit report with the exact expected execution count
and zero failures/errors/skips, and matching final remote case/flow results.
Record warnings and retries. Three consecutive clean runs of the complete,
unchanged selected set are required before claiming reliability.

On 2026-12-02, TC-01 passed five consecutive cloud Chrome desktop runs against
source revision `4d7e363e5efa4985c34ae038c35fd653bf908bd7`, using CLI 3.0.0 and the
local HTTPS tunnel. Each run returned exit code 0, zero JUnit failures, one
browser execution and no step warnings. The suite's exported settings were
unchanged before and after the development loop. Automatic preceding-click
retries were configured with a maximum of two; none occurred in those five runs.
The test case SHA-256 was
`cab017b626f6b52eaf91600980a83c72862f2e0103e7b7d29fb6276140488d04`.

That five-run evidence covers TC-01 on its original source, harness and
environment. The complete-set three-run branch evidence covers the finalized
cases, rules and settings on the same source-built local demo environment, using CLI
3.0.0 and Chrome desktop. Exact run IDs, file hashes and cleanup screenshots
remain in the operator's private evidence. The [CI guide](CI.md) records one
verified hosted run of all 13 cases; a hosted three-run streak is not established.
The final check notes below retain historical compatibility results. The later
focused remediation streak is recorded separately below. Other browsers and
untested revisions remain unverified.
Keep private reports, connection details and run evidence outside this repository.

## Final source and release checks

### Completed follow-up verification

Both separately approved final runs passed all 13 cases on 2026-12-04, using
harness 161394b9687c7b37367d0b973a6350d6e64d26fd. Each had CLI exit 0, fresh JUnit
13/0/0/0, exact remote case/flow identities, no reported step warnings/errors and
inspected guide cleanup.

| Target | Source | Run | Result |
|---|---|---|---|
| release24.09.09 | 71067f24d15fb567b00af4dedba5b6a626d2051b | [GSiAnJ6i6yRf7ZuAg](https://app.testrigor.com/test-suites/9bxjjNeZwawZsWhtY/runs/GSiAnJ6i6yRf7ZuAg) | CLI 0; JUnit 13/0/0/0 |
| newer-trunk | 2951ea3fe6674480383135e62de62e535486f876 | [QE9nognZX4qZ7LZK6](https://app.testrigor.com/test-suites/9bxjjNeZwawZsWhtY/runs/QE9nognZX4qZ7LZK6) | CLI 0; JUnit 13/0/0/0 |

These are individual compatibility passes, not new three-run reliability streaks.
The release check covers a source build of the official tag, not a published
binary. Chrome desktop, English demo data and the documented certificate/retry
settings were used. Other browsers, configurations and later revisions require
separate verification.

Verified saved case IDs/bodies, rule bodies, login variables and exported settings
matched the pre-run snapshot. The local CLI/tunnel worker used manually started,
one-off Windows scheduler tasks with durable completion records.

Earlier evidence remains separate: trunk snapshot c149e3fac7 passed in run
AfGQP2qYkSLsh2qbB. The first release attempt NQq3FsBYMfGcuz9sE was interrupted
when a local runner restart stopped its tunnel; TC-01/TC-02 screenshots show
ERR_TUNNEL_CONNECTION_FAILED. That attempt ended 11 Passed / 2 Failed with
recovered JUnit 13/2/0/0 and unavailable CLI exit status. Its guide cleanup was
reviewed, but it is not counted as a clean pass or combined with the successful
follow-up. Historical reports retain their original targets and outcomes.

## Focused hosted remediation verification

TC-05 and GUIDE-01 passed three consecutive paired executions in
[hosted workflow 47432139432](https://github.com/AntonioVCruz/ofbiz-framework/actions/runs/47432139432),
using source/harness `15a97a5f7988151881a6ed841c2b608b1efff6cf` on upstream base
`2951ea3fe6674480383135e62de62e535486f876`. Every execution had CLI exit 0,
JUnit 2/0/0/0, exact case/flow identities, no reported step diagnostics and
reviewed owned-task cleanup after a fresh Work Effort search.

| Execution | Run |
|---|---|
| 1 | [KYzWNiPH88HYywgZT](https://app.testrigor.com/test-suites/9bxjjNeZwawZsWhtY/runs/KYzWNiPH88HYywgZT) |
| 2 | [YkfiNY7pjdtaPnAst](https://app.testrigor.com/test-suites/9bxjjNeZwawZsWhtY/runs/YkfiNY7pjdtaPnAst) |
| 3 | [fqCDgigASBAz3kHL3](https://app.testrigor.com/test-suites/9bxjjNeZwawZsWhtY/runs/fqCDgigASBAz3kHL3) |

These runs shared one isolated source-built image and configuration. They prove
the selected pair, not a new full-13 streak or latest-upstream compatibility.
All 13 saved case identities and unrelated saved state were preserved; only
the reviewed target body/labels changed under the remediation approval.

The initial full hosted attempt `qwBKucQWKkEDwbTAe` remains 11 Passed / 2 Failed.
A source-build HTTP 429, an explicitly cancelled selector mismatch and an
IPv4-literal tunnel failure remain separate unsuccessful attempts. The final
transport uses localhost with both loopback address families; the exact cause
of the original generic page-load failures is not established.

## Refreshed Phase 6 status

The updated contribution is prepared against upstream
`60ca334481a9a83f94ec9b58eb81b9bae6719068`. Full-13 compatibility checks on that
source and source-built release24.09.09 are pending. Historical passes above
retain their original harness/source pins; they are not relabelled as passes
for this refreshed contribution.
