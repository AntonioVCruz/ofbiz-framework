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

# Browser coverage and verification status

The primary set targets rendered business behavior. The three additional guide
flows teach testRigor authoring on core OFBiz features and intentionally overlap
some native service coverage. Guides do not count toward the ten-case target.

TC-01 has five consecutive clean cloud runs on application revision
`4d7e363e5efa4985c34ae038c35fd653bf908bd7`. On 2026-12-03, the finalized ten
primary cases and three guides passed three consecutive complete cloud branch
runs on that source-built local demo environment. Each run accounted for 13 executions,
with CLI exit 0, fresh JUnit 13/0/0/0, matching Passed case/flow outcomes, no
reported warnings and inspected guide cleanup. Seven local rules supply
navigation and authentication. Syntax validation establishes parsing only;
the browser results provide the outcome evidence. A subsequent complete
authoritative baseline run also passed all 13 cases. Saved case/rule source and
required suite data/defaults were verified separately from branch execution.

Future reliability checks require **three consecutive clean runs** of the exact
selected scope with fixed source, harness, rules, variables, settings and
environment. A behavioral change or failure restarts the count. Keep failures
and enabled retry settings. Do not rerun only a failed case to finish a
full-suite streak.

## Primary cases

| ID | Business assertion | Relevant native coverage / added browser evidence |
|---|---|---|
| TC-01 | Find GZ-1000 and verify saved names | ProductTest / ProductTests; login, lookup, linked edit widgets and logout |
| TC-02 | Reject an unknown ID, then succeed through the same lookup | Product services; empty-state rendering and recovery |
| TC-03 | Resolve an alternate GoodIdentification value to GZ-2644 | Product identifier model; alternate identifier lookup and destination binding |
| TC-04 | Show the customer's correct shipping identity/address | PartyTests / PartyContactMechTests; search-to-profile rendering |
| TC-05 | Show order promotion, subtotal, shipping, tax and total | OrderTest / SalesOrderTest; persisted header, item and computed display integration |
| TC-06 | Show invoice customer, service/product/tax lines and total | AutoInvoiceTests / InvoicePerShipmentTests; header-to-item rendering |
| TC-07 | Show inventory product, warehouse and stock totals | InventoryTests / stock-move tests; warehouse-to-item display path |
| TC-08 | Show payment direction and unapplied amount | PaymentTests / payment application tests; search/list/detail consistency |
| TC-09 | Show quote quantity, price and calculated total | QuoteTests; customer quote header/item rendering |
| TC-10 | Show request customer, priority, name and description | CustRequestTests; list-to-request information rendering |

These native references identify relevant existing areas, not exact duplicate
assertions. Their registration files are under
`applications/{product,party,order,accounting}/testdef`. No native tests are removed.
Merge or drop a candidate if rendered evidence shows it adds no useful coverage.

## Pinned demo fixtures

| Fixture | Expected relationship |
|---|---|
| GZ-1000 | Tiny Gizmo names |
| GZ-2644-replaced | GoodIdentification maps to GZ-2644 / Round Gizmo |
| DemoCustomer / contact 9015 | 2004 Factory Blvd, Orem, UT 84057 |
| DEMO10090 | 2 × 38.40 − 38.40 promotion = 38.40 subtotal; 12.45 shipping; 0 tax; 50.85 due |
| invoice demo10000 | 20.00 service + 269.99 product + 33.55 tax = 323.54; customer AcctBuyer |
| inventory 9000 | GZ-2644 in WebStoreWarehouse; sole detail adds 500 ATP / 500 QOH |
| payment demo10000 | AcctBuyer → Company, 190.97 USD; no seeded application |
| quote CQ0001 | DemoCustomer; 150 × 9.90 = 1,485.00; no quote adjustment |
| request 9000 | DemoCustomer, priority 9, Customer Request Usage |

Sources are active entities in `applications/datamodel/data/demo/OrderDemoData.xml`
and `AccountingDemoData.xml`, excluding comments. These expectations are fixture
evidence, not proof of current UI values. Check rendered behavior separately.
Investigate changed data rather than overwriting it to make a case pass.

## Browser development sequence

1. Preserve TC-01 as the known baseline. Run new read cases separately and inspect
   actual controls before refining descriptors. Text-find widgets can place an
   operator dropdown between a label and its text input.
2. Prove each guide separately, including required defaults, modal controls,
   row scoping, supported cleanup and restored state.
3. Run reviewed cases serially with every local rule supplied. `settings.yaml`
   requests `useParallelCombinator: false`. Compare stored settings before/after
   first use; the CLI neither merges existing settings nor validates keys.
   Pause if a runtime override unexpectedly persists.
4. Freeze the scope and collect three complete clean runs. Report primary and
   guide scopes separately if validated separately.

The start URL remains Catalog Manager. Cases navigate through application links
and contain no environment URL. The quote rule enables the Product type because
the native finder defaults to Other and Proposal. English labels, demo data and
an administrative test account are prerequisites. Keep runtime credentials out
of this repository.

Supply all seven rules, including nested dependencies. Select the primary set
by `test-cases/*.yaml`: TC-01 retains `ofbiz-smoke`, while added cases use
`ofbiz-core`. Guides live under `guides/` and use `ofbiz-guide`. Do not glob every
YAML file indiscriminately, which would include the settings file.

The evidence above applies to the recorded application revision and environment.
One later hosted run passed all 13 cases; see [the CI evidence](CI.md).
Later upstream revisions and release deployments require separate browser
verification. Historical passes do not establish their compatibility.
See [the final check notes](README.md#final-source-and-release-checks) for the
later trunk-snapshot pass and interrupted release attempt, recorded separately
from the original reliability evidence.

The [completed follow-up checks](README.md#completed-follow-up-verification)
record clean full-scope passes on pinned upstream 2951ea3fe6 and source-built
release24.09.09, separately from the earlier interrupted attempt and original
three-run reliability evidence.

The [focused hosted remediation streak](README.md#focused-hosted-remediation-verification)
verifies TC-05 and GUIDE-01 together three times on its recorded source/image.
The [refreshed Phase 6 checks](README.md#refreshed-phase-6-status) record two clean full-13 compatibility passes separately from that two-case
reliability evidence.
