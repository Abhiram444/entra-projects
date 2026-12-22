# P5: Private Access and Hybrid App Access (Microsoft Entra)

Give remote users secure access to **apps inside a private network** without a VPN: web apps published with **Application Proxy** (with Kerberos single sign-on) and private resources reached with **Entra Private Access**, both protected by **Conditional Access**.

> **Status: planned. Started 22 Dec 2026, nothing tested yet.** This README is filled in as each stage is done. Everything will be marked **tested** (I did it and have a screenshot) or **proposed for production** (not tested).

Environment: dedicated test tenant `iam-lab` (Entra ID P2 and ID Governance trial) and one Windows Server VM that stands in for the private network.

---

## 1. The problem

Many companies still reach internal apps through a VPN. A VPN puts the user on the whole network, and legacy web apps often sign users in with Kerberos, which does not work from outside.

| Risk | What this project will do about it |
|---|---|
| VPN gives access to the whole network | **Private Access**: per-app access, checked by Conditional Access |
| Internal web app needs an open inbound port | **Application Proxy**: the connector only makes an **outbound** connection |
| Legacy app needs a Windows ticket, so users must sign in twice | **Kerberos single sign-on** with constrained delegation |
| Nobody knows why single sign-on fails | A **break-it drill**: wrong SPN, stopped connector, missing delegation, unassigned user |

## 2. Key terms

| Term | Meaning |
|---|---|
| **Entra Private Access** | Zero-trust network access that replaces a VPN. The user reaches specific private apps, not the whole network |
| **Application Proxy** | Publishes an on-premises **web app** through Entra with a public URL. The user signs in to Entra first |
| **Connector** | A small agent on a Windows Server. It connects **outbound** to Entra. Both services use it |
| **Global Secure Access client** | The client on the user's device that sends private-app traffic to Entra Private Access |
| **SPN (Service Principal Name)** | The name of a service in Active Directory, for example `http/app1.domain.local`. Kerberos tickets are issued per SPN |
| **Integrated Windows Authentication** | The app signs the user in with a Kerberos ticket, with no password prompt |
| **Kerberos constrained delegation** | The connector's computer account may request a ticket for a user, only for the SPNs you list |

## 3. Architecture (planned, not yet built)

```mermaid
flowchart LR
  A["1. Connector<br/>Windows Server VM"] --> B["2. Test app<br/>IIS, Windows<br/>authentication, SPN"]
  B --> C["3. Application Proxy<br/>publish the app,<br/>Entra pre-authentication"]
  C --> D["4. Kerberos SSO<br/>constrained delegation<br/>to the SPN"]
  D --> E["5. Private Access<br/>private app segment,<br/>Mac client"]
  E --> F["6. Conditional Access<br/>MFA on both apps"]
  F --> G["7. Break it<br/>on purpose, fix it"]

  classDef planned fill:#f3f6fb,stroke:#8a8886,stroke-dasharray:4 3,color:#3b4a5c;
  class A,B,C,D,E,F,G planned;
```

Dashed boxes are **planned**. They turn solid green here when tested.

## 4. Plan and progress

| Stage | What | Status | Evidence |
|---|---|---|---|
| 0 | Check the VM: Windows Server version, domain role, IIS, outbound 443 | Not started | |
| 1 | Install the connector and check it is Active | Not started | |
| 2 | IIS test app with Windows authentication and an SPN | Not started | |
| 3 | Publish with Application Proxy, assign a test user | Not started | |
| 4 | Kerberos single sign-on and delegation | Not started | |
| 5 | Private Access with the Global Secure Access client on a Mac | Not started | |
| 6 | Conditional Access (MFA) on both apps | Not started | |
| 7 | Break-it drill with the exact errors and fixes | Not started | |
| 8 | Evidence, redaction, this README and the diagram | Not started | |

## 5. What was tested

Nothing yet.

## 6. Prerequisites to check

- Kerberos single sign-on needs the connector server and the app server to be **domain-joined**, in the same domain or in trusting domains.
- The macOS Global Secure Access client needs the Mac to be **registered to the tenant through Company Portal**.

## 7. Needs licensing

| Feature | Licence |
|---|---|
| Application Proxy | Entra ID P1 or higher |
| Private Access | Entra Private Access (standalone or in the Entra Suite). The trial ends about 4 Jan 2027 |

## 8. Proposed for production (not tested)

To be written after the build. Expected: connector groups with two or more connectors for availability, a dedicated connector server instead of a domain controller, and a service account for the app instead of a computer account.

## 9. Evidence

See `evidence/`. Screenshots are redacted: no tenant IDs, IP addresses, emails or tokens.
