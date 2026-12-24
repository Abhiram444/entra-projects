# P5: Private Access and Hybrid App Access (Microsoft Entra)

Give a remote user access to an **app inside a private network** without a VPN. The user signs in to Entra, passes MFA, and reaches only the one app. A connector inside the network makes an **outbound** connection, so no inbound port is opened.

> **Status: complete for the tested scope (24 Dec 2026).** Everything below is marked **tested** (I did it and have a screenshot or a note on what I saw) or **proposed for production** (not tested). Gaps are listed in section 6.

Environment: dedicated test tenant `iam-lab` (Entra ID P2 and Entra Suite trial), one Windows Server 2025 VM in Azure (a domain controller, IIS and the connector on the same machine), and one Mac enrolled in Intune.

---

## 1. The problem

| Risk | What this project does about it |
|---|---|
| A VPN puts the user on the whole network | **Private Access**: per-app access, checked by Conditional Access |
| An internal web app needs an open inbound port | **Application Proxy**: the connector only connects outbound |
| A legacy app needs a Windows ticket, so users sign in twice | **Kerberos single sign-on** with constrained delegation |
| Nobody can say why access fails | **Break-it drill**: stop the connector, record the error, fix it |

## 2. Key terms

| Term | Meaning |
|---|---|
| **Private Access** | Entra zero-trust network access. The user reaches specific private apps, not the network |
| **Application Proxy** | Publishes an on-premises web app through Entra with a public URL |
| **Connector** | An agent on a Windows Server that connects outbound to Entra. Both services use it |
| **Global Secure Access client** | Client on the device that sends private-app traffic to Entra |
| **Application segment** | The address and port of a private app (here `iamlab-dc01.iamlab.local`, TCP 8081) |
| **SPN** | Service Principal Name. Kerberos tickets are issued per SPN |
| **Kerberos constrained delegation** | The connector may request a ticket for a user, only for the SPNs you list |
| **Enterprise SSO plug-in** | Apple plug-in that lets Safari and other apps report device identity to Entra |

## 3. Architecture

```mermaid
flowchart LR
  A["Mac<br/>Global Secure Access client"] --> B["Microsoft Entra<br/>sign-in + MFA<br/>P5-PrivateAccess-RequireMFA"]
  B --> C["P5 Private Access App<br/>segment: iamlab-dc01.iamlab.local:8081"]
  C --> D["Connector<br/>service WAPCSvc<br/>on iamlab-dc01"]
  D --> E["IIS site kerbapp<br/>port 8081<br/>Windows authentication"]
```

The second path, **Application Proxy with Kerberos single sign-on**, goes: browser → Entra → `P5 Kerberos Test App` → connector → IIS `kerbapp`, using the SPN `HTTP/iamlab-dc01.iamlab.local` and delegation.

## 4. What was tested

| Stage | What | Result | Evidence |
|---|---|---|---|
| 1 | Install the connector on `iamlab-dc01` | Active in the portal | No screenshot saved |
| 2 | IIS site `kerbapp` on port 8081 with Windows authentication | Works | |
| 3 | Publish with Application Proxy, assign a test user | Works | |
| 4 | Kerberos single sign-on (SPN, delegation, HTTP/2 off) | Signed in with no password prompt | `p5-01` |
| 5 | Private Access from the Mac with the client | App reached through the tunnel | `p5-04`, `p5-05`, `p5-06` |
| 5 | Mac enrolled in Intune (Apple MDM push certificate active, device compliant) | Done | `p5-02`, `p5-03` |
| 6 | Conditional Access: require MFA on `P5 Private Access App` | See below | `p5-07` |
| 7 | Break-it drill: stop the connector | Page fails; fixed by restarting the service | `p5-08`, `p5-09` |

### Stage 6: what is proven and what is not

- **Tested:** the **What If** tool shows `P5-PrivateAccess-RequireMFA` (On) as the only enforced policy for `P5 Test User` on the app (`p5-07`). After **Revoke sessions**, a fresh client sign-in asked for MFA and the user completed it. The prompt is my own observation, not a screenshot.
- **Not isolated:** a sign-in log row where this policy itself shows Success. The rows I found show "MFA satisfied by claim in the token" and Conditional Access "Not applicable", so I cannot prove from the logs that the prompt came from this policy and not from device registration.
- **Report-only:** the other three policies that matched (CA001, CA002, CA201) only record results.

### Stage 7: break-it drill

1. Stopped the connector service `WAPCSvc` (`Stop-Service`).
2. Safari: "the server unexpectedly dropped the connection" (`p5-08`).
3. Restarted it (`Start-Service`). The app loaded again (`p5-09`).

## 5. Problems found and fixes

| Symptom | Cause | Fix |
|---|---|---|
| Client could not connect, **error 501271** "Help us keep your device secure", Device state Unregistered | The Mac did not report device identity to Entra from a fresh sign-in | Deployed the **Enterprise SSO plug-in** with an Intune profile (`macOS-Enterprise-SSO`). The client then connected |
| Client stuck on "Partially Connected" | Private access traffic forwarding profile was off | Enabled the profile and assigned the user |
| Client could not start the tunnel | macOS blocks the network extension until approved | Approved it in System Settings → Login Items & Extensions → Extensions |
| Sign-in log error **50173** | The old grant was revoked by **Revoke sessions** | Signed in again |
| Repeating password prompt from IIS | On-prem password did not match | Reset the on-prem password with a generated value |
| AD rejected typed passwords | Password complexity policy | Used a script-generated password |
| Connector stopped | Service `WAPCSvc` not running | `Start-Service WAPCSvc` |

## 6. Limits of this test

- **Directory sync is not set up.** The on-prem user `p5.testuser` was **created manually**, because directory sync was not yet configured. Entra Connect (P6) will replace this.
- The Mac is **not domain-joined**, so the app page shows "Auth type" blank. Kerberos single sign-on was proven through Application Proxy (`p5-01`), not from the Mac.
- No screenshot of the connector Active status, the GSA client **Connected**, or the Intune `macOS-Enterprise-SSO` profile.
- The Intune profile is assigned to **All users and All devices**. That is a lab shortcut because only one device is enrolled. Production would use a group.
- The Mac is enrolled as a **personal device**. The Intune trial ends 24 Jan 2027 and the Entra Suite trial about 4 Jan 2027, so the Private Access tests cannot be repeated after that without a licence.

## 7. Proposed for production (not tested)

- **Sign-in every time** (preview) for Private Access. It works only on the **Windows** client, and Microsoft says non-Windows platforms are blocked if targeted. Do not target macOS with it.
- Connector groups with **two or more connectors** for availability.
- A **dedicated connector server**, not a domain controller.
- A **group** for the Enterprise SSO profile assignment instead of All users and All devices.
- Alert on the connector status going Inactive. The portal showed Active for several minutes after the service stopped, so do not rely on the portal alone.

## 8. Needs licensing

| Feature | Licence |
|---|---|
| Application Proxy | Entra ID P1 or higher |
| Private Access | Entra Private Access (standalone or in the Entra Suite) |
| Conditional Access | Entra ID P1 or higher |
| Intune enrolment | Intune Plan 1 |

## 9. Evidence

See `evidence/`. Screenshots are cropped and redacted: no tenant IDs, IP addresses, emails or device names.
