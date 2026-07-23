# GRC Suite — Section 1: Policy Management, Section 2: Risk Register

A Frappe app that adds GRC capability to ERPNext, one complete section at a
time. Two sections are built and working so far; later ones (Audit
Management, Vendor/Third-Party Risk, Control Library, etc.) will be added the
same way as this app grows.

## Section 1 — Policy Management

**DocTypes**
- `GRC Policy Category` — simple lookup (e.g. HR, IT, Finance, Security)
- `GRC Policy` — the policy record itself, with a built-in workflow
- `GRC Policy Acknowledgment` — one row per employee per policy, tracking sign-off

**Workflow** (`GRC Policy Workflow`, auto-created on install)

```
Draft --Submit for Review--> Under Review --Approve--> Approved --Publish--> Published
Under Review --Reject--> Draft
Published --Send for Periodic Review--> Under Periodic Review --Re-publish--> Published
Under Periodic Review --Retire--> Retired
Published --Retire--> Retired
```

**ERPNext integration:** `GRC Policy` optionally links to ERPNext's
`Department`. The moment a policy's state changes to **Published**, the app
automatically creates a `GRC Policy Acknowledgment` record for every
**Active** ERPNext `Employee` who doesn't already have one — a built-in,
trackable "who has acknowledged this policy" list for free.

## Section 2 — Risk Register

**DocTypes**
- `GRC Risk Category` — simple lookup (e.g. Strategic, Financial, Operational, Technology)
- `GRC Risk` — the risk register entry: likelihood × impact → auto-computed score & level
- `GRC Risk Treatment Action` — child table of mitigation actions inside each risk

**Risk scoring:** Likelihood (1–5) × Impact (1–5) = Risk Score (1–25), auto-banded into:
- 1–4 → **Low**
- 5–9 → **Medium**
- 10–14 → **High**
- 15–25 → **Critical**

This is computed automatically on save — nothing to configure.

**Workflow** (`GRC Risk Workflow`, auto-created on install)

```
Identified --Begin Assessment--> Under Assessment --Approve Treatment Plan--> Treatment Planned
Under Assessment --Send Back--> Identified
Treatment Planned --Start Monitoring--> Monitoring --Close Risk--> Closed
Closed --Reopen--> Monitoring
```

**ERPNext integration:** `GRC Risk` optionally links to ERPNext's
`Department` and `Cost Center` (useful for scoping financial risk). The
moment a risk's state changes to **Treatment Planned**, the app automatically
assigns the record to the **Risk Owner** using Frappe's native "Assign To"
system (the same mechanism ERPNext uses everywhere) — so the owner sees it
show up in their own "Assigned to Me" list with no separate notification
system to build.

## Roles (shared across both sections, auto-created on install)
- `GRC Manager` — full control: create/approve/publish/close records
- `GRC User` — can create draft records and submit them into the workflow

Both sections deliberately avoid touching ERPNext's own doctypes directly
(no injected custom fields) — per your "start simple" call. Deeper touches
(e.g. a Risk widget on the Department form) are easy to layer on later.

## Install on your existing bench

```bash
# 1. Copy this folder into your bench's apps directory
cp -r grc_suite ~/frappe-bench/apps/grc_suite

# 2. Install python dependencies for the app
cd ~/frappe-bench
bench pip install -e apps/grc_suite

# 3. Install the app on your site (replace with your actual site name)
bench --site your-site-name install-app grc_suite

# 4. Run migrations to sync the doctypes
bench --site your-site-name migrate

# 5. Restart
bench restart
```

`bench install-app` will run the `after_install` hook automatically, which
creates the two roles, the default "General" category, and the workflow —
nothing manual to configure.

## Try it out

**Policy Management**
1. As a user with the `GRC Manager` role, go to **GRC Policy Category** and
   add a category (or use "General").
2. Create a **GRC Policy**, fill in Title, Category, Policy Owner, Effective
   Date, Next Review Date, and Content.
3. Use the workflow buttons in the top-right of the form to move it through
   Draft → Under Review → Approved → **Published**.
4. Check the **GRC Policy Acknowledgment** list — you should see one row per
   Active Employee in your ERPNext instance, ready for them to check
   "Acknowledged".

**Risk Register**
1. Go to **GRC Risk Category** and add a category (or use "General").
2. Create a **GRC Risk**, fill in Title, Category, Risk Owner, Likelihood,
   and Impact — Risk Score and Risk Level fill in automatically on save.
3. Add one or more rows to **Treatment Actions**, then move the workflow
   state through Identified → Under Assessment → **Treatment Planned**.
4. Log in as (or check) the Risk Owner — the risk should now appear in their
   **Assigned to Me** list on the desk.

## Assigning roles

Go to **User** → pick a user → **Roles** tab → add `GRC Manager` or
`GRC User`.

## A note on employee self-service visibility

The `GRC Policy Acknowledgment` doctype grants the `Employee` role read/write
access. For an employee to see only *their own* acknowledgment rows (not
everyone's), your site needs a **User Permission** restricting that user to
their own `Employee` record — the same mechanism ERPNext HR already uses for
Expense Claims and Leave Applications. If you already use ERPNext HR
self-service, this is likely already in place. If not, and you want that
locked down before rolling this out, say the word and we'll add a proper
permission query condition in the next pass instead of relying on User
Permissions.

## What's next (future sections — not built yet)

With Policy Management and Risk Register both in place, the natural next
section is a **Control Library** — controls that implement policies and
mitigate risks, each with a testing/effectiveness workflow (feeds directly
into ISO 27001 and SOX later). After that: Vendor/Third-Party Risk
Assessment (linking to ERPNext's `Supplier`), then Audit Management.

Each new section gets the same treatment: doctypes, a real workflow, roles,
and at least one working ERPNext integration point — installed the same way
as this one.
