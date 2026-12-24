# P5: Private Access and Hybrid App Access

### Secure access to a private app for a remote user: no VPN, no open port, MFA required

![Microsoft Entra](https://img.shields.io/badge/Microsoft%20Entra-Private%20Access-0078D4) ![Status](https://img.shields.io/badge/status-complete%20(tested%20scope)-107C10) ![Date](https://img.shields.io/badge/built-22--24%20Dec%202026-5C6B7A)

---

## The project in 60 seconds

**What is this?** A company has an app inside its office network. Remote staff need it, and today the answer is a VPN. This project replaces the VPN with Microsoft Entra: the user signs in to Entra, passes MFA, and gets access to **that one app only**.

**An easy way to see it:**

| VPN | Entra Private Access |
|---|---|
| Gives the visitor the **master key** to the whole building | Gives the visitor a **key card for one door** |
| Door to the building must be open to the internet | Nothing is opened. The building calls out, the visitor never calls in |
| One stolen laptop can reach everything | One stolen laptop can reach one app, and only after MFA |

**What I built:** a small test network in Azure (a domain controller, a web app, and an Entra connector) and a Mac that plays the remote worker. I published the app two ways, added MFA, and then broke it on purpose to prove I can find and fix the failure.

### At a glance

| | |
|---|---|
| **Problem** | VPNs expose the whole network. Legacy apps that use Kerberos do not work from outside |
| **Solution** | Entra **Private Access** and **Application Proxy**, with Kerberos single sign-on and a **Conditional Access** MFA policy |
| **Built with** | Microsoft Entra (Private Access, Application Proxy, Conditional Access), Intune, Windows Server 2025, Active Directory, IIS, Kerberos, PowerShell |
| **Remote user device** | A Mac with the Global Secure Access client |
| **Result** | The Mac reaches one private app through a tunnel with MFA. The same app signs the user in with Kerberos and no password prompt. A stopped connector breaks it, and one command fixes it |
| **Evidence** | 9 redacted screenshots in `evidence/` |

### What was proven

| | Result |
|---|---|
| ✅ | A remote Mac reaches **one** private app through Entra, with no VPN |
| ✅ | The connector makes **outbound** connections only, so **no inbound port** is opened |
| ✅ | **Kerberos single sign-on**: the web app opens with no second password |
| ✅ | **Conditional Access** requires MFA on the Private Access app (What If shows it is the only enforced policy) |
| ✅ | **Break-it drill**: connector stopped, symptom recorded, fixed, verified |
| ⚠️ | Not isolated: a sign-in log row where the MFA policy itself shows Success (section 5.2) |
| ⚠️ | On-prem user was created manually, because directory sync is not set up yet. P6 fixes this |

### The big picture

```mermaid
flowchart LR
  A["Mac<br/>Global Secure Access client"] --> B["Microsoft Entra<br/>sign-in + MFA<br/>P5-PrivateAccess-RequireMFA"]
  B --> C["P5 Private Access App<br/>segment iamlab-dc01.iamlab.local:8081"]
  C --> D["Connector<br/>service WAPCSvc<br/>on iamlab-dc01"]
  D --> E["IIS site kerbapp<br/>port 8081<br/>Windows authentication"]
```

Environment: dedicated test tenant `iam-lab` (Entra ID P2 and Entra Suite trial), one Windows Server 2025 VM in Azure that stands in for the private network, and one Mac enrolled in Intune.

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

A company has an internal web app. It runs on a server inside the office network and signs users in with a Windows (Kerberos) ticket. People now work from home.

The old answer is a VPN. A VPN has three problems:

| Problem | Why it hurts |
|---|---|
| VPN puts the user **on the whole network** | One stolen laptop can reach everything |
| Publishing the app needs an **open inbound port** | The firewall now accepts connections from the internet |
| The app needs a **Kerberos ticket** | Kerberos does not work from outside, so users sign in twice or cannot sign in |

**Goal of P5:** give a remote user access to **one app only**, with MFA, no VPN, no inbound port, and no second sign-in.

## 2. Planning

### 2.1 Key terms

| Term | Meaning |
|---|---|
| **Private Access** | Entra zero-trust network access. The user reaches specific private apps, not the network |
| **Application Proxy** | Publishes an on-premises **web** app through Entra with a public URL |
| **Connector** | A small agent (service `WAPCSvc`) on a Windows Server. It connects **outbound** to Entra. Both services use it |
| **Global Secure Access (GSA) client** | Software on the user's device. It sends private-app traffic to Entra |
| **Application segment** | The address and port of a private app. Here: `iamlab-dc01.iamlab.local`, TCP 8081 |
| **SPN** | Service Principal Name. The name Kerberos uses to find a service |
| **Kerberos constrained delegation (KCD)** | The connector may ask for a Kerberos ticket on behalf of a user, only for the SPNs you list |
| **Conditional Access (CA)** | Rules that decide who gets in and what they must prove (for example MFA) |
| **Enterprise SSO plug-in** | Apple plug-in that lets Safari and other apps report device identity to Entra |

### 2.2 Design decisions

| Decision | Choice | Reason |
|---|---|---|
| Two ways to reach the app | **Application Proxy** (web, Kerberos SSO) and **Private Access** (any private app, from the client) | Shows both Entra answers to the same problem |
| Where is the private network | One Azure VM with AD, IIS and the connector | A cheap stand-in for an office network. Stopped when not in use |
| Remote user's device | A Mac with the GSA client | The Mac is the real "remote worker" device |
| MFA | One Conditional Access policy on the Private Access app, for one test user | Safe: it cannot lock out the admin accounts |
| Proof | A break-it drill | Shows I can find and fix the failure, not only build the happy path |

### 2.3 Architecture

The Private Access path is the big picture at the top. The second path uses Application Proxy with Kerberos SSO:

```mermaid
flowchart LR
  A["Browser"] --> B["Entra pre-authentication<br/>P5 Kerberos Test App"]
  B --> C["Connector<br/>iamlab-dc01"]
  C --> D["Kerberos ticket<br/>SPN HTTP/iamlab-dc01.iamlab.local"]
  D --> E["IIS kerbapp<br/>shows the signed-in user"]
```

### 2.4 Plan

| Stage | What |
|---|---|
| 1 | VM, domain and connector |
| 2 | IIS test app with Windows authentication |
| 3 | Publish with Application Proxy |
| 4 | Kerberos single sign-on |
| 5 | Private Access from the Mac |
| 6 | Conditional Access (MFA) |
| 7 | Break-it drill |
| 8 | Evidence, README, diagram |

## 3. Steps (what I did)

### Stage 1: VM, domain and connector

1. Created the VM `iamlab-dc01` in Azure: South India, Standard_D2s_v6, Windows Server 2025, private IP `172.16.0.4`.
2. Set it up as a domain controller for the domain `iamlab.local` (NetBIOS name `IAMLAB`).
3. Prepared the connector server. Microsoft lists two prerequisites: **TLS 1.2** enabled, and **HTTP/2 turned off** for WinHTTP (registry value `EnableDefaultHTTP2 = 0`).
4. Installed the private network connector and registered it in the tenant. It lands in the group `Default - Asia`.
5. Checked the portal: connector status **Active**.

*Why the connector must be domain-joined:* Kerberos delegation needs the connector server and the app server in the same domain or in trusting domains.

### Stage 2: IIS test app

1. Created the IIS site `kerbapp` on **port 8081** with **Windows Authentication** on.
2. The page prints the signed-in user and the authentication type.
3. Created the on-prem test user `p5.testuser` by hand. Directory sync is not set up in this tenant, so there is no automatic copy of this user in Entra. (Section 6.)

### Stage 3: Publish with Application Proxy

1. Created the enterprise application `P5 Kerberos Test App` with the internal URL of the IIS site.
2. Pre-authentication: **Microsoft Entra ID**, so users must sign in to Entra before anything reaches the app.
3. Assigned the test user `P5 Test User`.

### Stage 4: Kerberos single sign-on

1. Registered the SPN `HTTP/iamlab-dc01.iamlab.local`.
2. Set delegation on the connector computer account: it may delegate **only** to that SPN, with **any authentication protocol** (protocol transition).
3. In the app's single sign-on settings: Windows Integrated Authentication, internal application SPN set, delegated login identity **Username part of user principal name**.
4. Tested from the browser. Result: the page opened with no password prompt and showed the user. **Tested.** Evidence `p5-01`.

### Stage 5: Private Access from the Mac

Four things must all be true, so I did them in this order:

1. **Enrol the Mac in Intune.** Added the Apple MDM push certificate (status Active, evidence `p5-02`), enrolled the Mac as a personal device, and checked it is compliant (evidence `p5-03`).
2. **Create the private app.** Enterprise app `P5 Private Access App` with the segment `iamlab-dc01.iamlab.local`, TCP 8081 (evidence `p5-05`). Assigned `P5 Test User` (evidence `p5-06`).
3. **Turn on the traffic forwarding profile** called *Private access*, and assign the user.
4. **Install and approve the GSA client on the Mac.** macOS blocks its network extension until you allow it.

Result: the Mac opened `http://iamlab-dc01.iamlab.local:8081` through the tunnel and reached the IIS server (evidence `p5-04`). **Tested.**

### Stage 6: Conditional Access (MFA)

1. Created the policy `P5-PrivateAccess-RequireMFA`: **On**, includes only `P5 Test User`, target resource `P5 Private Access App`, grant **Require multifactor authentication**, no exclusions.
2. Ran **What If** for the user and the app on macOS. It lists 4 policies. Three are Report-only (CA001, CA002, CA201). **P5-PrivateAccess-RequireMFA is the only one enforced** (evidence `p5-07`).
3. Used **Revoke sessions** on the user, then signed in again from the client. The sign-in asked for MFA and the user completed it.

What this proves and what it does not: section 5.2.

### Stage 7: Break-it drill

| Step | Action | Result |
|---|---|---|
| 1 | Checked the service: `Get-Service` showed `WAPCSvc` Running | Baseline |
| 2 | `Stop-Service -Name WAPCSvc` | Service Stopped |
| 3 | Reloaded the app in Safari | Error: "the server unexpectedly dropped the connection" (evidence `p5-08`) |
| 4 | `Start-Service -Name WAPCSvc` | Service Running |
| 5 | Reloaded the app | Page opened again, user `IAMLAB\p5.testuser` (evidence `p5-09`) |

Note: the portal kept showing the connector as **Active** for a few minutes after the service stopped. The portal status lags, so the service itself is the check.

## 4. Troubleshooting

Each problem: what I saw → what I checked → cause → fix.

### 4.1 Client could not sign in: error 501271 "Help us keep your device secure"

- **Saw:** after **Revoke sessions**, the GSA client's sign-in failed with 501271.
- **Checked:**
  - Sign-in log: app "ZTNA Policy Service Client", platform macOS, **Device state: Unregistered**, device identifier **Not available**.
  - Conditional Access tab on the log row: the MFA policy was **Not applied**. So the MFA policy was **not** the cause.
  - Entra device record for the Mac: Microsoft Entra registered, owner `P5 Test User`, MDM Microsoft Intune. Intune: Personal, Compliant.
  - Microsoft Learn: a managed Apple device must have the Enterprise SSO (or Platform SSO) plug-in provisioned to report device identity to Entra.
- **Cause:** the Mac was registered and compliant, but a **fresh sign-in did not carry the device identity**, because the tenant had no Enterprise SSO profile.
- **Fix:** created an Intune profile `macOS-Enterprise-SSO` (Device features → Single sign-on app extension, type **Microsoft Entra ID**) with these settings:

  | Key | Type | Value |
  |---|---|---|
  | `AppPrefixAllowList` | String | `com.microsoft.,com.apple.` |
  | `browser_sso_interaction_enabled` | Integer | `1` |
  | `disable_explicit_app_prompt` | Integer | `1` |

  After the profile installed, System Settings → Device Management showed "Extensible Single Sign On Profile" and the client showed **Connected**.
- **Lesson:** compliant and registered is not enough on a Mac. The sign-in has to *present* the device identity.

### 4.2 "It worked before MFA and stopped after Revoke sessions" (why?)

- **Cause:** the earlier access ran on a token issued at about 13:27, **before** the MFA policy existed. Nothing had checked the policy yet. **Revoke sessions** forced a new sign-in, and that new sign-in hit problem 4.1.
- **Lesson:** a policy applies to **new** sign-ins. To test it, revoke sessions first. Existing tokens keep working until they expire.

### 4.3 Sign-in log error 50173

- **Saw:** a Failure row for the app, "ZTNA Network Access Client -- Private".
- **Cause:** the previous grant had been revoked by **Revoke sessions**.
- **Fix:** sign in again. This error is expected after a revoke.

### 4.4 Client stuck on "Partially Connected"

- **Cause:** the **Private access** traffic forwarding profile was not enabled and no user was assigned to it.
- **Fix:** enabled the profile and assigned the user. The client then showed Connected.

### 4.5 Client could not start the tunnel

- **Cause:** macOS blocks the GSA network extension until you approve it.
- **Fix:** System Settings → General → Login Items & Extensions → Extensions → Global Secure Access Client Extensions → turn on the **Network Extension**. Check: `systemextensionsctl list | grep -i globalsecure` shows `[activated enabled]`.

### 4.6 Repeating password prompt from IIS after MFA

- **Saw:** Safari showed "Sign in to iamlab-dc01.iamlab.local:8081" again and again.
- **Meaning:** the tunnel worked (the prompt comes from IIS itself). The on-prem password is **separate** from the cloud password, and the one I typed was wrong.
- **Fix:** reset the on-prem password with a generated one (below), then signed in as `iamlab\p5.testuser`. The page opened.

### 4.7 Active Directory rejected the passwords I typed

- **Saw:** `Set-ADAccountPassword` failed again and again.
- **Cause:** the domain policy requires complexity (minimum length 7, complexity on, 24 passwords remembered).
- **Fix:** let PowerShell generate the password:
  ```powershell
  Add-Type -AssemblyName System.Web
  $pw = [System.Web.Security.Membership]::GeneratePassword(20,3)
  Set-ADAccountPassword -Identity p5.testuser -Reset -NewPassword (ConvertTo-SecureString $pw -AsPlainText -Force)
  $pw
  ```
  `GeneratePassword(20,3)` makes 20 characters with at least 3 symbols. The last line prints it so I can read it from the run output. It is never written to this repo.

### 4.8 Company Portal said "Unable to confirm settings"

- **Cause:** not confirmed. It may be the same device-identity gap as 4.1.
- **Workaround:** I did not rely on it. I checked the profile directly in System Settings → Device Management instead.

### 4.9 Connector down (the planned failure)

See Stage 7. Symptom: "server unexpectedly dropped the connection". Cause: `WAPCSvc` stopped. Fix: `Start-Service WAPCSvc`.

## 5. Solution

### 5.1 What works now (tested)

- A Mac outside the network, with the GSA client, signs in to Entra and reaches **one** app through a tunnel. It cannot reach the rest of the network (the only segment is `iamlab-dc01.iamlab.local:8081`).
- The same app, published through Application Proxy, signs the user in with **Kerberos SSO and no password prompt**.
- The connector only makes **outbound** connections. No inbound port was opened.
- Conditional Access requires MFA on the Private Access app. What If shows it is the only enforced policy for this user and app.
- When the connector stops, the app fails with a clear symptom, and one command brings it back.

### 5.2 What the tests do not prove

- **Not isolated:** a sign-in log row where `P5-PrivateAccess-RequireMFA` itself shows Success. The rows I found show "MFA requirement satisfied by claim in the token" with Conditional Access "Not applicable". The user did get an MFA prompt and completed it, but I cannot prove from the logs that this policy caused it, and not device registration after the SSO profile.
- Kerberos SSO was proven through **Application Proxy** (`p5-01`). From the Mac the page shows "Auth type" blank, because the Mac is not domain-joined.

## 6. Limits of this test

- **Directory sync is not set up.** The on-prem user `p5.testuser` was **created manually**, because directory sync was not yet configured. Entra Connect (P6) replaces this.
- **One VM does everything:** domain controller, IIS and connector. Fine for a test, not for production.
- The Intune profile is assigned to **All users and All devices**. That is a lab shortcut: only one device is enrolled and the user is in no group.
- The Mac is enrolled as a **personal device**.
- No screenshots of: the connector showing Active, the GSA client showing Connected, the Intune `macOS-Enterprise-SSO` profile.
- **Trials end:** Entra Suite about 4 Jan 2027, Intune Plan 1 on 24 Jan 2027. The Private Access tests cannot be repeated after that without a licence.

## 7. Proposed for production (not tested)

- **Sign-in every time** (preview) for Private Access. It works only on the **Windows** client. Microsoft says non-Windows platforms are blocked if targeted, so do **not** target macOS with it.
- **Two or more connectors** in a connector group for availability.
- A **dedicated connector server**, not a domain controller.
- A **group** for the Enterprise SSO profile instead of All users and All devices.
- **Monitor the service** (`WAPCSvc`), not only the portal status. The portal lagged during the drill.

## 8. Licensing

| Feature | Licence |
|---|---|
| Application Proxy | Entra ID P1 or higher |
| Private Access | Entra Private Access (standalone or in the Entra Suite) |
| Conditional Access | Entra ID P1 or higher |
| Intune enrolment | Intune Plan 1 |

## 9. Evidence

Screenshots are cropped and redacted: no tenant IDs, IP addresses, emails or device names.

| File | Shows |
|---|---|
| `p5-01-kerberos-sso-success.png` | Kerberos SSO through Application Proxy |
| `p5-02-apple-mdm-push-certificate-active.png` | Apple MDM push certificate Active |
| `p5-03-mac-enrolled-in-compliance.png` | Mac enrolled and compliant |
| `p5-04-private-access-tunnel-app-reached.png` | App reached through the Private Access tunnel |
| `p5-05-private-access-app-segment.png` | Application segment |
| `p5-06-private-access-app-user-assigned.png` | Test user assigned |
| `p5-07-conditional-access-what-if-policy-applies.png` | What If: the MFA policy is the only enforced one |
| `p5-08-connector-stopped-app-unreachable.png` | Break: connector stopped, app unreachable |
| `p5-09-connector-restored-app-reachable.png` | Fix: connector restarted, app reachable |
