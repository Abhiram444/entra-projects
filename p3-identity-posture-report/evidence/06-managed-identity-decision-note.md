# 06 - Managed identity vs federated credential vs secret

**Type:** decision note. Nothing here was built. My Azure subscription is deleted on 3 Jan, so I could not create a managed identity, and I am not claiming to have tested one.

## The question

An app, script or pipeline needs to call Microsoft Graph or an Azure resource. How should it prove who it is?

## The three options

| | Client secret | Federated credential | Managed identity |
|---|---|---|---|
| What the app holds | A password-like value | Nothing. It presents a token from its own platform | Nothing. Azure gives it a token |
| Can it leak? | Yes. It sits in a file, a pipeline variable or a chat | No secret exists to leak | No secret exists to leak |
| Expires? | Yes, so someone must rotate it | No | No |
| Runs where? | Anywhere | Anywhere that can issue a trusted token (GitHub Actions, Kubernetes, other clouds) | Only on Azure resources (VM, App Service, Function) |
| Who looks after it? | A person, forever | Set once | Azure |

## How I would choose

1. **Running on Azure?** Use a managed identity.
2. **Running somewhere else that can issue its own token, such as GitHub Actions?** Use a federated credential.
3. **Neither works?** Use a certificate, which is stronger than a secret. Use a secret only as a last resort, with a short life, one owner, and a calendar date to rotate it.

## Why it matters

My own sign-in review showed two of the three active apps using secrets. Both failed once because someone copied the wrong value. A secret creates a human step, and humans make that mistake. A federated credential or managed identity removes the step.

The same review found a certificate that expired with no one noticing. Anything with an expiry date needs an owner and a reminder. A managed identity or federated credential has no date to miss.

## What I did in the lab

- Configured a federated credential for GitHub Actions (see note 05). Not tested end to end.
- Did not build a managed identity. Decision only.

## Interview answer, in my own words

"I prefer no secrets at all. On Azure I use a managed identity. For GitHub Actions or other platforms I use a federated credential tied to the exact repository and branch. Where a secret is unavoidable I give it an owner, a short life and a rotation date, and I watch the sign-in logs for failures."
