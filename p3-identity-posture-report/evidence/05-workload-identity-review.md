# 05 - Workload identity review

**Scope:** apps that sign in on their own, with no person involved.
**Date:** 20 Dec 2026
**Tenant:** lab tenant, 1 month of service principal sign-in logs.

## What was built and tested

I created an app registration, `P3-Workload-Test`, with no permissions. Then I added a federated credential to it, so a GitHub Actions workflow could sign in without any secret.

| Field | Value |
|---|---|
| Scenario | GitHub Actions deploying Azure resources |
| Issuer | `https://token.actions.githubusercontent.com` (filled in by the portal) |
| Subject | `repo:<org>@<org id>/<repo>@<repo id>:ref:refs/heads/main` |
| Audience | `api://AzureADTokenExchange` (filled in by the portal) |
| Credential name | `p3-github-main` |

Three things worth knowing:

1. **The portal now asks for numeric IDs.** Names can be renamed, or taken over by someone else after you rename. The numeric IDs never change, so the trust stays tied to the real repository.
2. **The subject must match exactly.** Only workflow runs from the `main` branch of that one repository will be trusted. No wildcards.
3. **A wrong subject saves without any error.** I added a second credential for a branch called `dev1` on purpose, and the portal accepted it. The mistake only shows up later, when the token exchange is refused. I deleted it after taking the screenshot.

Evidence: the form with the generated subject, the saved credential, the list with two credentials, and the list after the delete (all in this folder).

## What was not tested

I did not run a real GitHub Actions workflow, so I have not seen a token exchange succeed from `main` or get refused from another branch. This part is **configured, not tested**.

## Sign-in review (service principals, last 1 month)

Only three apps signed in as themselves during the month: `P1-OIDC-Test`, `FrappeHR-Uploader` and `iam-lab-automation`. The first two use client secrets, and the third uses a certificate. Every other app in the tenant was silent, including the one with an expired certificate and the one with no owner.

Two sign-ins failed, both with error 7000215 (invalid client secret):

- **6 Dec, `FrappeHR-Uploader`.** The script retried three times over about five minutes and then got through. Someone had sent a wrong secret value, most likely the secret ID instead of the Value.
- **17 Dec, `P1-OIDC-Test`.** A command-line test failed eight seconds after a successful one. Same error, same likely cause.

Both were developer mistakes, not attacks. The pattern still matters: two of the three active apps rely on a secret that someone has to copy by hand, and that is how the wrong value got used. A certificate or a federated credential removes that step.

## What I would alert on (proposed, not tested)

- Several 7000215 failures from the same app in a short time. That is either a broken app or someone guessing.
- An app that has been silent for weeks and then signs in. An unused credential is being used.
- A sign-in from an IP address the app has never used.

In a real company these logs go to Log Analytics or Sentinel and the rules run there. My lab has no Azure subscription after 3 Jan, so this stays a proposal. Sign-in logs in the portal also only keep about a month.

## Limits of this review

- Only app-as-itself sign-ins appear in this view.
- Credential type shows as "None" on a failed sign-in, because Entra never got far enough to identify it. To find the type, read a success row.
