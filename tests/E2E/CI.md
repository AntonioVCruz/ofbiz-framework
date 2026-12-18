<!--
Licensed to the Apache Software Foundation (ASF) under one
or more contributor license agreements. See the NOTICE file
distributed with this work for additional information
regarding copyright ownership. The ASF licenses this file
to you under the Apache License, Version 2.0 (the
"License"); you may not use this file except in compliance
with the License. You may obtain a copy of the License at

https://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing,
software distributed under the License is distributed on an
"AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
KIND, either express or implied. See the License for the
specific language governing permissions and limitations
under the License.
-->

# Optional browser E2E in GitHub Actions

The workflow in `.github/workflows/e2e-tests.yml` is manual-only, advisory and
disabled by default. OFBiz already has native Gradle checks; this optional job
adds the complete ten-case browser contribution and three guide lifecycles.
No push, pull-request or scheduled trigger is added, conserving ASF runners.

## Execution and connection

The job checks out the default branch and uses the existing installer to build
that exact committed source with the Dockerfile's digest-pinned JDK 25 base.
The Docker `demo` target supplies isolated synthetic demo data. Port 8443 binds
only to loopback. CLI 3.0.0 on Node 22.15.0 opens the localhost tunnel, using the
same fixed tunnel port as the local/cloud development loop. CI starts at
`/catalog/control/login`, which returns the login form with HTTP 200; the
authenticated `/catalog/control/main` route can return HTTP 401 before login,
which Chrome may display as an error page.
The container name is unique per run/attempt; each hosted runner starts fresh.
The source and harness SHAs, harness file hashes and actual image ID are saved.

Local source-build, login-form probes and cloud Chrome execution through this
tunnel were verified during development. GitHub-hosted execution was verified
once in [fork run 47231145848](https://github.com/AntonioVCruz/ofbiz-framework/actions/runs/47231145848),
against source/harness `aeca80fecca7e08b180d5b91159f3dcf45ba957e`.
All 13 cases passed with CLI exit 0, JUnit 13/0/0/0, matching remote case/flow
identities, no reported step warnings/errors, and reviewed guide cleanup.
This establishes one hosted pass, not a three-run hosted reliability streak.
Other runners and environments remain unverified.

The workflow runs in testRigor branch mode with `--branch` and `--commit`.
These options select branch execution; they are not metadata-only annotations.
It never passes `--explicit-mutations`. Source files and runtime settings are
supplied, and activation approval must cover their potential persistence for
the selected suite/server version. This workflow does not synchronize or delete
saved baseline content.

## Activation and ownership

Before activation, obtain approval for publication, configuration and the actual
cloud-run scope. Configure:

| Repository setting | Purpose |
|---|---|
| Variable `OFBIZ_E2E_ENABLED=true` | Explicit opt-in, following the existing Docker workflow pattern. |
| Variable `TESTRIGOR_SUITE_ID` | An approved OFBiz suite containing only this contribution. |
| Secret `TESTRIGOR_CI_TOKEN` | A suitable suite CI token, mapped to `TESTRIGOR_API_KEY` only for execution. |

The trusted configuration job checks credential presence in its step environment
and emits only a boolean. Missing configuration skips E2E successfully. Only
manual dispatch on the repository default branch is accepted. Fork PRs have no
trigger and no path to this job's secrets; no privileged PR/artifact handoff is
used. Checkout does not persist Git credentials. Restrict access to changing
trusted workflows and repository secrets before enabling this job.

The development suite is not selected automatically. It may be explicitly reused
if CI and local/manual runs are coordinated so they never overlap. A separate CI
suite provides stronger isolation. An upstream installation should use a
maintainer-owned suite and token rather than a contributor PAT.
Before enabling any repository, record the suite administrator, token holder,
rotation responsibility, incident contact and approval to send its synthetic
steps/screenshots to the service. These ownership decisions remain open until
the operator or maintainers assign them. A suite CI token does not authorize MCP.

Provision the CI suite as Web Desktop / Chrome with one execution per case and
no unrelated saved cases. Configure and verify its execution profile before
activation: the self-signed demo certificate requires certificate validation
`IGNORE`; the reviewed preceding-click retry limit is two, interval 500 ms,
with automatic alert handling off and rule/command auto-healing disabled.
The local `settings.yaml` supplies only the sequential override; it does not
configure every saved suite preference. Record the CI suite's actual defaults,
including retry/AI-generation behavior, rather than assuming a newly created
suite inherits the development profile. Initialize suite access/status through
an approved setup operation before dispatch; unknown suite statuses fail closed.

## Concurrency, results and limits

Manual dispatch runs all supplied cases by default. For a focused investigation,
the optional `cases` input accepts a JSON object mapping the TC-05 and GUIDE-01
case filenames (without `.yaml`) to their UUIDs in the configured suite. Include
both cases. Use the current suite's
UUIDs; they are not portable between suites. Unknown names, invalid or repeated
UUIDs, missing executions and mismatched JUnit identities fail closed. The CLI
uses the pair's `ofbiz-page-load-recovery` label; no saved case is disabled or
deleted. UUID arguments alone did not restrict an observed file-bearing branch
run. Label-filtered JUnit may use `Test Case UUID=...` names: the runner accepts
that format only when its UUID matches the explicit selection. Missing UUIDs
still fail closed. Review the matching remote case/flow results as well as JUnit.

The `runs` input defaults to one execution. Selecting three runs the same scope
three times against the same job-owned container and image, with separate
`run-1`, `run-2` and `run-3` artifacts. The loop stops on the first failed
execution. The cloud step's existing 20-minute limit still applies; use a focused
scope when repeating longer journeys. Three successful CLI/JUnit results still
require remote diagnostic and cleanup review before a clean-streak claim.

The CI start URL uses `localhost`, matching the documented tunnel setup. The
installer publishes both IPv4 and IPv6 loopback addresses, so either localhost
address family reaches the same isolated container. An IPv4-literal start URL
produced tunnel failures in the inspected cloud run and is not used. Neither
binding exposes the demo on a non-loopback interface. A three-run claim applies
only to the exact selected scope, source,
harness and configuration; a focused pass is not a full-suite pass.

The repository concurrency group is stable for the suite ID, with active-run
cancellation disabled. GitHub may still replace an older pending job with a
newer pending one; dispatch is not a guaranteed FIFO queue. The group cannot
coordinate other repositories, manual runs or local clients. Reserve exclusive
access for each run and coordinate ownership globally, especially when sharing
the development suite.

The runner checks baseline and CI-branch status immediately before invoking the
CLI. Busy/unknown responses stop execution; a missing new branch is allowed only
after suite access succeeds. Status reads are not an atomic global lock or a
complete inventory of other branches. The CLI itself can cancel active work,
so exclusive access for each run is required even with these checks.

The job limit is 70 minutes: source build/probe is capped at 40 minutes and the
cloud step at 20 minutes, leaving time for installation and artifacts. On a
timeout or cancellation, the remote run may outlive the local tunnel. Inspect
its status before dispatching again; do not automatically cancel an unknown run.

The runner preserves a nonzero CLI exit. A successful exit additionally requires
a fresh JUnit report, exact case names/multiplicity, case UUIDs, a run ID, zero
failures/errors/skips and a matching final remote run/status. The report and
metadata remain available even though the job is advisory. It is not a required
branch-protection check. Failures go to the assigned suite owner for triage.

JUnit/status checks do not establish absence of step warnings or hidden retries.
Review the matching testRigor run before counting it toward a clean reliability
streak. The CI script does not use MCP or claim an automated clean-streak audit.

Artifacts use run/attempt-specific names and seven-day retention. They contain
JUnit, sanitized CLI output, run metadata and failure container logs. The token
is redacted; temporary demo-variable inputs stay outside the artifact directory
and are removed when execution exits normally. Job runner disposal removes its
container/volumes; the cleanup step stops only the container carrying this job's
ownership label. No shared development instance or suite is reset.

To disable, set `OFBIZ_E2E_ENABLED=false`. Revoke/rotate the token through its
holder when removing access; remove the optional workflow/configuration through
the normal reviewed contribution process. No secret or automation was activated
as part of preparing these files. The linked fork validation used separately
approved publication, configuration and manual execution.
