# P6: Hybrid Directory with LDAPS, Entra Connect and AD FS

### Run the on-premises services most companies still have next to Entra, break them on purpose, and move an app to Entra single sign-on

![Microsoft Entra](https://img.shields.io/badge/Microsoft%20Entra-Hybrid%20Directory-0078D4) ![Status](https://img.shields.io/badge/status-complete%20(tested%20scope)-107C10) ![Date](https://img.shields.io/badge/built-25%20Dec%202026-5C6B7A)

---

## The project in 60 seconds

**What is this?** Most companies are not cloud-only. Their users live in Active Directory, some apps still sign in through an old federation server (AD FS), and tools read the directory over LDAP. When one certificate or one sync job fails, sign-ins stop for everyone. This project builds that hybrid world in a test environment, checks that each part works, and then moves one app from AD FS to Microsoft Entra.

**An easy way to see it:**

| On-premises only | Hybrid with Entra |
|---|---|
| A **paper phone book** that only the office can read | A **copy of the phone book** in the cloud, kept up to date by a sync job |
| An app asks the **old front desk (AD FS)** to vouch for each visitor | The app asks **Entra**, the new front desk, to vouch |
| If the old desk's stamp (certificate) expires, nobody gets in | The stamp is managed by Entra, and the old desk can be retired |

**What I built:** a certificate authority and LDAPS on a domain controller, Entra Connect syncing one test OU to Entra, an AD FS farm with one trust, and the same test app rebuilt in Entra as a SAML app. Where I could, I broke a part on purpose and recorded what I saw.

### At a glance

| | |
|---|---|
| **Problem** | Hybrid failures come from certificates, sync and federation. They are hard to see and stop sign-ins |
| **Solution** | **LDAPS** with a lab CA, **Entra Connect** with password hash sync and an OU filter, **AD FS** with a SAML trust, then an **Entra SSO** app for the same service |
| **Built with** | Microsoft Entra (Entra Connect, Enterprise apps, SAML SSO), AD CS, AD FS, Active Directory, Windows Server 2025, PowerShell |
| **Result** | LDAPS connects with the lab certificate. Three test users sync to Entra. The same test app signs a synced user in through Entra, using the same Name ID source (the UPN) that the AD FS rule is set to issue |
| **Evidence** | 24 redacted screenshots in `evidence/`, three runbooks in `runbooks/` |

### What was proven

| | Result |
|---|---|
| ✅ | **LDAPS works**: `ldp.exe` connected on port 636 with SSL to the domain controller, using a certificate issued by the lab CA |
| ✅ | **An untrusted root shows up as Schannel event 36882** on the client |
| ✅ | **Entra Connect** (version 2.6.92.0) syncs only the OU `P6-Sync-Test`. The sync log shows 84 runs, all `success`, and password hash sync is enabled |
| ✅ | **Synced users match AD**: P6 User1, 2 and 3 show the right attributes in the connector space, and P6 User3 shows "On-premises sync enabled: Yes" in Entra |
| ✅ | **AD FS trust** `IAMShowcase-TestSP` with two claim rules: `UPN` and `UPN to NameID` |
| ✅ | **Same app through Entra**: a non-gallery SAML app with the same Identifier and Reply URL. P6 User3 signed in and the Name ID was the user's UPN |
| ⚠️ | The wrong-name case of the LDAPS drill and the duplicate `mail` or `proxyAddresses` sync drill have **no screenshot**. The second is listed as not evidenced (section 5.2) |
| ⚠️ | The AD FS certificate rollover drill showed **no failure**, and I did not find out why |
| ⚠️ | An AD FS sign-in to the test app and the real cutover were **not** tested (section 5.2) |

### The big picture

![P6 architecture: LDAPS, Entra Connect, AD FS and Entra SSO](architecture.png)

The numbers on the diagram match the findings listed under the image and the test results in section 5.3. Source file: [`architecture.svg`](architecture.svg).

Environment: dedicated test tenant `iam-lab` and one Windows Server 2025 VM in Azure (`iamlab-dc01`, domain `iamlab.local`). Entra Connect and AD FS both run on that one domain controller, which is a lab shortcut.

Every result in this README is marked **tested** (I did it and saw it) or **proposed for production** (not tested).

### Contents

1. [Issue](#1-issue)
2. [Planning](#2-planning)
3. [Steps](#3-steps-what-i-did)
4. [Troubleshooting](#4-troubleshooting)
5. [Solution](#5-solution)
6. [Limits of this test](#6-limits-of-this-test)
7. [Proposed for production](#7-proposed-for-production-not-tested)
8. [Licensing](#8-licensing)
9. [Evidence](#9-evidence)

---

## 1. Issue

A company runs Active Directory and uses Entra for cloud apps. Three things sit between them.

| Risk | Why it hurts |
|---|---|
| Apps read the directory over plain **LDAP** | Passwords and data cross the network in clear text |
| **LDAPS** fails with a vague error | Two different faults, a wrong name and an untrusted CA, give the same error |
| Users sync to Entra with the wrong scope or stale values | A user is missing or has old data, while the sync log looks fine |
| Apps are stuck on **AD FS** | An expiring signing certificate or a lost claim rule stops sign-in, and the server must be kept alive |

## 2. Planning

### 2.1 Key terms

| Term | Meaning |
|---|---|
| **LDAPS** | LDAP over TLS. The directory proves its identity with a certificate |
| **AD CS** | Active Directory Certificate Services. Here it is the lab certificate authority |
| **Schannel** | The Windows component that does TLS. It writes the events that explain a failed TLS connection |
| **Entra Connect** | The agent that syncs users and groups from Active Directory to Entra |
| **Connector space** | The copy of each directory's objects that Entra Connect holds while it syncs |
| **Password hash sync (PHS)** | A hash of the password hash is synced to Entra, and Entra checks sign-ins itself |
| **AD FS** | Active Directory Federation Services. A server that issues SAML tokens to apps |
| **Relying party trust** | The AD FS record of one app it issues tokens to |
| **Claim rule** | An AD FS rule that decides which values go into the token |
| **Name ID** | The value in a SAML token that names the user to the app |
| **Non-gallery app** | An Entra enterprise app you set up by hand, not from the app gallery |

### 2.2 Design decisions

| Decision | Choice | Reason |
|---|---|---|
| Where it runs | The VM from P5, one domain controller | Cheap stand-in for a small hybrid site. Deallocated when not in use |
| Sync scope | One test OU, `P6-Sync-Test`, three users | Safe: the older lab users are not touched |
| Sign-in method | Password hash sync | Simplest to run and test. Pass-through and federation are compared on paper only (section 7) |
| Test app | The RSA test service provider `sptest.iamshowcase.com` | `samltest.id` was unreachable. This one shows the assertion it receives |
| Proof | A break-it drill where possible | Shows the failure and the fix, not only the happy path |

### 2.3 Plan

| Part | What |
|---|---|
| 1 | AD CS, domain controller certificate, LDAPS test, break-it drill |
| 2 | Entra Connect for a test OU, sync checks, compare sign-in methods |
| 3 | AD FS farm, one trust, claim rules, certificate rollover drill |
| 4 | The same app as an Entra SSO app, three runbooks, README |

## 3. Steps (what I did)

### Part 1: LDAPS

1. Installed AD CS as an Enterprise Root CA named `IAMLAB-Root-CA`.
2. Issued a certificate from the **Domain Controller** template to the DC (`p6-01`). A second certificate from the **Web Server** template was issued for AD FS.
3. Tested with `ldp.exe` on port 636 with SSL ticked. It connected and returned the RootDSE (`p6-02`).
4. Break-it drill: a wrong server name and an untrusted root both gave **Error 81**. Schannel event 36882 on the client named the untrusted CA (`p6-03`).

### Part 2: Entra Connect

1. Installed Entra Connect 2.6.92.0 on the DC with password hash sync (`p6-07`, `p6-08`).
2. Limited the sync to the OU `P6-Sync-Test`. I proved the scope with a read-only PowerShell command (`p6-09`).
3. Checked the sync log: 84 runs, all `success`, every 30 minutes (`p6-04`).
4. Checked the connector space: 14 objects, three users connected, Pending Export 0, attributes match AD (`p6-10` to `p6-14`).
5. Checked Entra: P6 User3 has "On-premises sync enabled: Yes" (`p6-06`). P6 User1, 2 and 3 are unlicensed (`p6-05`).

### Part 3: AD FS

1. Built the farm `adfs.iamlab.local` with the Web Server certificate (`p6-15`, `p6-16`, `p6-19`).
2. Added the relying party trust `IAMShowcase-TestSP` with access control policy "Permit everyone" (`p6-17`).
3. Added two claim rules: `UPN` (issues the UPN) and `UPN to NameID` (issues the Name ID) (`p6-18`).
4. Rollover drill: I rolled the token-signing certificate with `-Urgent` and saw no failure. The AD FS Admin log shows the service running (`p6-20`).

### Part 4: Move to Entra SSO

1. Created the non-gallery enterprise app `P6 Test SP (SAML)` (`p6-21`).
2. Set Identifier `IAMShowcase` and Reply URL `https://sptest.iamshowcase.com/acs`, taken from the test service provider's own metadata (`p6-22`).
3. Kept Entra's default Unique User Identifier `user.userprincipalname`, which matches the AD FS rule `UPN to NameID`.
4. Assigned P6 User3 (`p6-23`).
5. Signed in from My Apps in a clean private window. The app said "Hello P6 User3" and the Name ID was the user's UPN (`p6-24`).
6. Wrote three runbooks in `runbooks/`.

## 4. Troubleshooting

Each problem: what I saw → cause → fix.

### 4.1 LDAPS Error 81 with two possible causes

- **Saw:** `ldp.exe` showed Error 81 for a wrong name and for an untrusted root.
- **Cause:** the error says only that the connection failed.
- **Fix:** read the client's System log. Schannel **36882** means the client does not trust the issuing CA (`p6-03`). Then import the root CA on the client.
- **Lesson:** the tool's error is not the diagnosis. The Schannel event is.

### 4.2 Entra Connect asked for a password I did not have

- **Saw:** the Containers dialog asked for the Entra Connect service account password, which Entra Connect generated.
- **Cause:** that dialog connects to AD as that account.
- **Fix:** I clicked Cancel and read the scope with `Get-ADSyncConnector` instead (`p6-09`). A wrong attempt had already created one failed-authentication entry in the connection log. I did not retry, to avoid locking the account.
- **Lesson:** use the read-only command for scope checks.

### 4.3 A claim rule was lost

- **Saw:** after building the trust, the `UPN to NameID` rule was missing.
- **Cause:** I had not saved it.
- **Fix:** added it again and saved. Both rules show in `p6-18`.
- **Lesson:** read the rule list back after every change.

### 4.4 The test service was unreachable

- **Saw:** `samltest.id` did not load.
- **Fix:** used the RSA test service provider `sptest.iamshowcase.com`. Its page says it accepts assertions from any identity provider and is for testing only.

### 4.5 The test app showed the wrong user

- **Saw:** after I signed in to My Apps as P6 User3, the test app still showed the admin account.
- **Cause (likely, not proven):** the test app kept its own session from an earlier admin test.
- **Fix:** closed the private window, opened a new one and signed in as P6 User3 only. The app then showed P6 User3.
- **Lesson:** test SSO in a clean browser session.

## 5. Solution

### 5.1 What works now (tested)

- LDAPS connects to the domain controller with a certificate from the lab CA.
- Entra Connect syncs only the test OU. Synced users carry the same attributes as in AD.
- AD FS holds a trust for the test app with two claim rules.
- The same app signs a synced user in through Entra. The Name ID is the user's UPN, the same value the AD FS rule `UPN to NameID` is set to issue.

### 5.2 What the tests do not prove

- **LDAPS drill:** Error 81 for both causes is what I saw during the drill. Only the Schannel 36882 screenshot (untrusted root) was kept. There is no screenshot of the wrong-name case.
- **Duplicate attribute drill: not evidenced.** The three test users have no `mail` or `proxyAddresses`, and Pending Export shows 0. I have no screenshot of that drill and make no claim about it.
- **Rollover drill:** I saw no failure and did not find out why. `p6-19` shows one token-signing certificate, Primary, valid to 25 Dec 2027. The Admin log in `p6-20` shows only that AD FS was running, not the rollover.
- **AD FS sign-in to the test app** was not tested. The trust and rules exist (`p6-17`, `p6-18`), but I have no sign-in through AD FS to compare with.
- **The cutover was not done.** The test service provider accepts assertions from any identity provider, so I built the Entra app and signed in. I did not switch an app from AD FS to Entra.
- **The unassigned-user denial was not tested on this app.** An admin session also reached the app. I did not check whether **Assignment required** is on. P5 tested the denial on a different app.
- **Unlicensed users can sign in to this app.** P6 User3 has no licence (`p6-05`) and signed in. I did not test other apps.
- The other five users in the connector space were not identified.

### 5.3 Test results (all tested unless marked)

| # | Test | Observed | Evidence |
|---|---|---|---|
| 1 | Lab CA and certificates | Request ID 2 (Domain Controller template) and Request ID 3 (Web Server template) issued by `IAMLAB-Root-CA` | `p6-01` |
| 2 | LDAPS connect | Port 636 with SSL, cipher strength 256 bits, "Established connection", RootDSE returned | `p6-02` |
| 3 | Untrusted root | Schannel event 36882 (Error) in the System log: certificate issued by an untrusted certificate authority | `p6-03` |
| 4 | Sync health | 84 runs, all `success`, every 30 minutes, on both connectors | `p6-04` |
| 5 | Sync settings | Password hash sync Enabled, source anchor `mS-DS-ConsistencyGuid`, group filtering and write-back features Disabled | `p6-07`, `p6-08` |
| 6 | Sync scope | `ContainerInclusionList` returns only `OU=P6-Sync-Test,DC=iamlab,DC=local` | `p6-09` |
| 7 | Connector space | 14 objects (6 groups, 8 users). Three users connected. Pending Export 0 | `p6-10`, `p6-11` |
| 8 | Attributes | P6 User1, 2, 3: SAM account name, department `IAM-Lab-Test`, OU in the distinguished name. Changes: none | `p6-12` to `p6-14` |
| 9 | Entra user | P6 User3: On-premises sync enabled Yes, last sync 25 Dec 2026 4:46 PM. Users are unlicensed | `p6-05`, `p6-06` |
| 10 | AD FS service | Console, endpoints (`/adfs/ls/` enabled), one trust `IAMShowcase-TestSP`, policy Permit everyone | `p6-15` to `p6-17` |
| 11 | Claim rules | `UPN` and `UPN to NameID` | `p6-18` |
| 12 | AD FS certificates | Service communications from `IAMLAB-Root-CA`. One decrypting and one signing certificate, both Primary | `p6-19` |
| 13 | AD FS log | 128 events. Event 106: authentication provider `AzureMfaAuthentication` loaded. Does not show the rollover | `p6-20` |
| 14 | Entra SAML app | Created as non-gallery. Identifier `IAMShowcase`, Reply URL `https://sptest.iamshowcase.com/acs`, default Unique User Identifier = `user.userprincipalname` | `p6-21`, `p6-22` |
| 15 | Assignment | P6 User3 assigned | `p6-23` |
| 16 | Entra SSO sign-in | Test app: "Hello P6 User3", Name ID is the user's UPN, format `emailAddress` | `p6-24` |

## 6. Limits of this test

- **Entra Connect and AD FS run on the domain controller.** A lab shortcut. Production uses separate servers.
- **Access control policy is "Permit everyone"** on the AD FS trust. A lab shortcut.
- **One test OU, three users.** Group sync, filtering by attribute and write-back are all disabled.
- **Password hash sync only.** Pass-through authentication and federation sign-in were not tested.
- **The cutover is not tested** (section 5.2).
- **The test service provider is a public demo.** It does not check which identity provider issued the assertion.
- **The VM is temporary.** The environment will be deleted after the build, so the drills cannot be repeated without rebuilding.

## 7. Proposed for production (not tested)

- **Separate servers** for AD FS and Entra Connect, not a domain controller. A second Entra Connect server in staging mode for recovery.
- **A service account made for the job** (a group managed service account) for AD FS.
- **A real access control policy** on each trust, with MFA, not "Permit everyone".
- **Set Assignment required to Yes** on the Entra app, then test with an unassigned user.
- **Pilot, then cut over.** Move one group to Entra, keep the AD FS trust until it is proven, then disable it.
- **Certificate expiry alerts** for the DC certificate, the AD FS certificates and the Entra SAML signing certificate.
- **Compare sign-in methods** (from Microsoft documentation, not tested here):

  | Method | Who checks the password | If on-premises is down |
  |---|---|---|
  | Password hash sync | Entra | Cloud sign-in keeps working |
  | Pass-through authentication | An on-premises agent | Sign-in fails if no agent is reachable |
  | Federation (AD FS) | The AD FS server | Sign-in fails |

## 8. Licensing

I did not verify the minimum licence for each feature in this build. The test tenant has Entra ID P2 and an Entra Suite trial (ends about 4 Jan 2027). Check Microsoft's licensing pages for Entra Connect, AD FS and non-gallery SAML single sign-on before relying on them.

## 9. Evidence

Screenshots are cropped and redacted: no tenant IDs, IP addresses, emails, thumbprints, serial numbers or request IDs. Lab server names (`iamlab-dc01`) stay visible. Runbooks are in [`runbooks/`](runbooks/).

| File | Shows |
|---|---|
| `p6-01-adcs-root-ca-issued-certificates.png` | CA Issued Certificates: Domain Controller and Web Server certificates |
| `p6-02-ldaps-ldp-connect-port-636.png` | `ldp.exe` connected on 636 with SSL |
| `p6-03-ldaps-failure-schannel-36882.png` | Schannel 36882: untrusted certificate authority |
| `p6-04-entra-connect-sync-operations-success.png` | 84 sync runs, all success |
| `p6-05-m365-active-users-p6-test-users.png` | The three P6 test users, unlicensed |
| `p6-06-entra-user-on-premises-sync-enabled.png` | P6 User3: On-premises sync enabled |
| `p6-07-entra-connect-synchronized-directory-settings.png` | Entra Connect settings |
| `p6-08-entra-connect-password-hash-sync-enabled.png` | Password hash sync Enabled |
| `p6-09-entra-connect-ou-filter-p6-sync-test.png` | Sync scope: only `P6-Sync-Test` |
| `p6-10-entra-connector-space-3-users-connected.png` | Connector space: three users connected |
| `p6-11-entra-connector-space-pending-export-none.png` | Pending Export: 0 |
| `p6-12-entra-connector-space-user-attributes.png` | P6 User3 attributes |
| `p6-13-entra-connector-space-p6-user1-attributes.png` | P6 User1 attributes |
| `p6-14-entra-connector-space-p6-user2-attributes.png` | P6 User2 attributes |
| `p6-15-adfs-management-console.png` | AD FS Management console |
| `p6-16-adfs-service-endpoints.png` | AD FS endpoints |
| `p6-17-adfs-relying-party-trust-list.png` | Trust `IAMShowcase-TestSP`, Permit everyone |
| `p6-18-adfs-claim-issuance-rules-upn-nameid.png` | Claim rules `UPN` and `UPN to NameID` |
| `p6-19-adfs-service-certificates.png` | AD FS certificates |
| `p6-20-adfs-admin-event-log.png` | AD FS Admin log (service running; not the rollover) |
| `p6-21-entra-non-gallery-saml-app-created.png` | Entra app `P6 Test SP (SAML)` created |
| `p6-22-entra-saml-basic-config-iamshowcase.png` | Identifier, Reply URL and default claims |
| `p6-23-entra-saml-app-user-assigned.png` | P6 User3 assigned |
| `p6-24-entra-sso-test-sp-hello-p6-user3-nameid.png` | Test app: "Hello P6 User3" and the Name ID, which is the user's UPN (domain blurred) |
