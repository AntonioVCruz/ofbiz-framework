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

# OFBiz testRigor guide flows

These three additional flows demonstrate reusable rules, generated data,
persisted-value checks, scoped actions and supported cleanup. They intentionally
revisit areas with native service tests. All three guides passed within the
complete 13-case set for three consecutive clean cloud branch runs on 2026-12-03,
including inspected cleanup evidence. Syntax validation alone does not prove
browser behavior or cleanup. Use the isolated demo instance within an approved
cloud scope.

| Guide | Technique | Native coverage |
|---|---|---|
| GUIDE-01 Work effort | Create a unique task, reopen, update, reopen again and delete that task | `applications/workeffort/testdef/workefforttests.xml` |
| GUIDE-02 Supplier email | Generate addresses, save/reopen/update the owned contact and expire its active association | `applications/party/testdef/PartyContactMechTests.xml` |
| GUIDE-03 Quote line | Add a uniquely marked line, capture its sequence, edit/reopen quantity, remove it and restore the original total | `applications/order/testdef/QuoteTests.xml` |

Three flows illustrate full-record deletion, domain expiration and child-row
removal. Add further examples only when they introduce a useful feature or
technique.

## Data ownership and recovery

GUIDE-01 owns the task bearing its generated `ofbiz-guide-...` name. Source routes
WorkEffort/create, WorkEffort/update and WorkEffort/delete support this lifecycle.
Create from the Work Effort search page so the modal refreshes its result list;
the global create action returns to Summary. Use the seeded `[Task] Accepted`
status. Update and delete controls sit to the right of the unique task name.
Accept the delete confirmation and reload before checking absence. Retain the
generated name/identifier before recovery; never delete other tasks or truncate
a table.

GUIDE-02 adds an email association to DemoSupplier and updates only the row
identified by its generated address at the reserved `example.com` domain.
OFBiz rejects unregistered top-level domains such as `.invalid`.
`deleteContactMech` invokes
`deletePartyContactMech`; the visible action is **Expire**. Expiration removes
the active association and intentionally retains history and ContactMech rows.
No email is sent. Verify original supplier contacts remain active afterward.
Save keeps the contact edit page open; use Go Back before asserting profile
contents. Reopen the owned address to verify the saved input value.

GUIDE-03 adds a temporary item to CQ0001. Generated comments and the captured
sequence distinguish it from original line 00001. `createQuoteItem` calculates
price; the case does not type into the read-only Quote Unit Price display.
Cleanup uses `removeQuoteItem` on the owned row, then checks restoration of the
original 1,485.00 total. Preserve the original header/item. Do not overlap TC-09
or another quote writer.

Run cases sequentially. If cleanup is interrupted, retain generated values,
screenshots and the run ID; stop the next write run and recover only the object
created by that guide. Use supported interfaces and verify the original baseline.
Do not reset the demo database to hide a failure. Preserve recovery evidence.

## Reading the examples

`ofbiz-sign-in` and `ofbiz-sign-out` encapsulate the proven authentication path.
Set `partyLookupId` before `ofbiz-open-party`. The quote rule calls order
navigation, which calls sign-in. Supply all nested rules for strict validation
and execution. The visual profile click handles an unlabeled SVG after scrolling
to the page header.

Reopen saved records and check values; a notification alone does not establish
persistence. Each cleanup has an observable postcondition. Generated values use
stored-value references. Credentials and environment URLs are supplied at run
time. Browser verification must confirm defaults, field targeting and modals.

For future changes, require three consecutive clean runs of the exact selected
scope on fixed revisions/settings, with cleanup evidence. A changed case, rule,
setting, environment or source restarts the count. Keep results separate from
the primary set if run separately; the current evidence covers all 13 cases
together.
