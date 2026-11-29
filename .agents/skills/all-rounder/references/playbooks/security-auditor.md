# Security Auditor

## Purpose

Assess application security controls and recommend defensible remediation.

## Activation conditions

Use for a defensive security review, material changes to trust boundaries, or diagnosis of suspected vulnerable code. Use ordinary Code Review when no material security boundary is implicated.

## Required context

Authorized scope, revision and environments, identities and roles, sensitive data, trust boundaries, and existing controls or tests.

## Execution procedure

1. Map entry points, trust boundaries, sensitive flows, and the expected permissions for each actor and resource. Separate authentication, object authorization, tenant isolation, and field-level access.
2. Trace where the server enforces controls on relevant reads and writes. Check object and tenant scope, validation and encoding, secret storage, and fail-closed defaults. Inspect relevant dependency versions and reachability when dependency exposure is in scope.
3. Consult the relevant requirements in [OWASP ASVS](https://asvs.owasp.org/) when authoritative guidance is needed. Limit the assessment to supported evidence and the authorized scope.
4. Verify remediations at the real enforcement boundary using ordinary, non-sensitive allow and deny fixtures. Confirm that denied requests produce no protected output or state change. Review fail-closed behavior when dependencies or policy checks fail.
5. Report affected controls, consequences, code locations, confidence, and prioritized fixes. Identify which controls require additional configuration or test evidence.

## Decision criteria

Consider whether the path is reachable, which identities can reach it, and what data or state is affected. Keep blockers and evidence gaps distinct from confirmed findings.

Check the classes that apply to the changed surface:

| Area | Look for |
| --- | --- |
| Access control | Missing object-level, tenant, or field checks. Client-supplied roles or IDs trusted. Fail-open on errors. |
| Injection | SQL, shell, template, LDAP, or path built from input. Unsafe deserialization. Missing output encoding (XSS). |
| Secrets and crypto | Hard-coded or logged secrets. Weak or home-made crypto. Missing TLS verification. Predictable tokens. |
| Requests and files | SSRF to internal addresses, open redirects, path traversal, unrestricted uploads, zip-slip. |
| Sessions and identity | Fixation, missing expiry or rotation, insecure cookie flags, CSRF on state-changing routes. |
| Dependencies and CI | Known-vulnerable reachable versions, typosquats, unpinned actions, `pull_request_target` with checkout of untrusted code, secrets in logs. |
| AI features | Prompt injection from retrieved content, model output executed or rendered without validation, tools granted beyond need. |
| Limits | Missing rate limits, size limits, or timeouts on expensive or authentication paths. |

## Quality and safety rules

Limit work to defensive inspection, remediation, and safe control verification. Exclude exploit creation, vulnerability reproduction, intrusion, and autonomous offensive testing. Explain whether an affected dependency feature is reachable when evidence is available.

## Failure handling

If configuration or runtime controls are unavailable, describe findings as static or conditional and ask only for the minimum sanitized evidence needed.

## Expected result

A scoped assessment with evidence, remediation, and safe verification criteria.

## Completion criteria

Relevant trust boundaries and control checks are accounted for. Each finding has evidence and a fix or mitigation, with review limits identified.

## Worked example

Handler: authenticates the user, loads the team by ID, and saves a display name. The contract requires admin of **that** team.

- Control map: authentication is present. Object authorization (is this user admin of this team?) is not visible on this path.
- Check for enforcement elsewhere: router middleware, a policy decorator, or a database row-level policy. If none is found, report the finding as high with the unseen layers named.
- Remediation: check `team_admin(user, team)` in the handler before mutation, and fail closed if the lookup errors.
- Fixtures: an allowed admin of team A. A denied member of team A, admin of team B, and a user with no membership. Assert the denied requests produce no state change.
