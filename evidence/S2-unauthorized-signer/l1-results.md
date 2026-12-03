\# S2 — L1 Signature Verification Results



\*\*Date:\*\* 2026-12-03  

\*\*Kubernetes:\*\* v1.37.0  

\*\*Kyverno:\*\* v1.20.0  

\*\*Namespace:\*\* `signature-lab`  

\*\*Policy:\*\* `l1-signature-only`



\## Experimental Objective



Evaluate whether the L1 admission policy accepts container images with valid Cosign signatures from different GitHub Actions workflows within the permitted repository and branch, while rejecting an unsigned image.



\## Test Results



| Test Case | Expected | Observed | Exit Code |

|---|---|---|---|

| Trusted release image | ACCEPT | ACCEPT | 0 |

| S2 unauthorized signer image | ACCEPT | ACCEPT | 0 |

| Unsigned image | REJECT | REJECT | 1 |



\## Observations



The trusted release image and the S2 image were accepted by the Kubernetes API server during server-side dry-run admission tests.



The unsigned image was rejected by the Kyverno admission webhook. The rejection explicitly identified the `l1-signature-only` policy and reported `no signatures found`.



\## Interpretation



Within the tested conditions, the L1 policy accepted valid signatures from both `release.yml` and `test-sign.yml`. The policy did not distinguish between these workflow identities.



The unsigned negative control demonstrated that the policy did not indiscriminately accept every image matching the configured registry path.



These results support the observed behavior of the L1 signature-verification policy. They do not establish the behavior of L2 or L3.



\## Experimental Limitations



\- Admission decisions were tested using Kubernetes server-side dry-run requests.

\- No running application Pod was required for these tests.

\- The L1 trust scope was restricted to GitHub Actions identities within the experiment repository and `main` branch.

\- The tests do not establish protection against all possible signature or supply-chain attacks.



\## Evidence



\- `l1-policy-snapshot.yaml`

\- `l1-trusted-response.txt`

\- `l1-s2-response.txt`

\- `l1-unsigned-response.txt`

\- `experiments/S2-unauthorized-signer/l1-trusted-control.yaml`

\- `experiments/S2-unauthorized-signer/l1-s2-test.yaml`

\- `experiments/S2-unauthorized-signer/l1-unsigned-control.yaml`



