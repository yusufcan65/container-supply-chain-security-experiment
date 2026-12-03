\# L3 — SLSA Provenance Content Negative Control



\*\*Date:\*\* 2026-12-04  

\*\*Kubernetes:\*\* v1.37.0  

\*\*Kyverno:\*\* v1.20.0  

\*\*Namespace:\*\* `signature-lab`  

\*\*Experiment Repository:\*\* `yusufcan65/container-supply-chain-security-experiment`



\## 1. Experimental Objective



This experiment evaluates whether the Kyverno L3 policy uses the contents of a verified SLSA provenance attestation when making Kubernetes admission decisions.



Specifically, the experiment examines whether changing the expected source branch in the policy causes a previously accepted, trusted container image to be rejected.



This is a controlled policy negative test, not an actual S3 unexpected-build attack.



\## 2. Experimental Artifact



The experiment uses the previously verified trusted release image.



\*\*Signing Workflow:\*\* `.github/workflows/release.yml`  

\*\*Workflow Run ID:\*\* `47167602856`  

\*\*Run Attempt:\*\* `1`



\*\*Image Digest:\*\*



```text

sha256:09178470669cc7e8bf57e542e5f49c4073657f8492f875aaa3cb2bcd2b875dc5

```



The image has a valid Cosign signature associated with the authorized release workflow and a verified SLSA provenance v1 attestation.



The verified provenance contains:



\- \*\*Repository:\*\* `https://github.com/yusufcan65/container-supply-chain-security-experiment`

\- \*\*Workflow path:\*\* `.github/workflows/release.yml`

\- \*\*Workflow ref:\*\* `refs/heads/main`

\- \*\*Builder ID:\*\* `https://github.com/yusufcan65/container-supply-chain-security-experiment/.github/workflows/release.yml@refs/heads/main`

\- \*\*Predicate type:\*\* `https://slsa.dev/provenance/v1`



\## 3. Policy Configuration



Two policies were compared.



\### 3.1. Trusted L3 Policy



\*\*Policy:\*\* `l3-provenance`



\*\*Expected workflow ref:\*\*



```text

refs/heads/main

```



This policy requires a valid Cosign image signature, an authorized signer identity, a verified SLSA provenance attestation, and provenance contents matching the expected repository, branch, workflow, and builder.



\### 3.2. Negative Control Policy



\*\*Policy:\*\* `l3-content-negative-probe`



\*\*Expected workflow ref:\*\*



```text

refs/heads/untrusted-test

```



The negative control policy was copied from the trusted L3 policy.



Only two fields were changed:



1\. The policy name was changed to `l3-content-negative-probe`.

2\. The required `workflow.ref` value in the CEL provenance content expression was changed from `refs/heads/main` to `refs/heads/untrusted-test`.



All other signature verification, attestation verification, and provenance content requirements remained unchanged.



The two policy definitions were compared using `git diff --no-index` before testing.



\## 4. Experimental Method



The tests were conducted using Kubernetes server-side dry-run Pod creation requests.



The same trusted image digest and Pod manifest were used for both policy conditions.



\*\*Test Manifest:\*\*



`experiments/S2-unauthorized-signer/l1-trusted-control.yaml`



\*\*Admission Command:\*\*



```cmd

kubectl --context kind-container-supply-chain-exp create --dry-run=server -f experiments\\S2-unauthorized-signer\\l1-trusted-control.yaml

```



The trusted L3 policy had previously been tested and accepted the image.



For the negative control, the trusted L3 policy was removed from the experimental namespace and replaced with `l3-content-negative-probe`.



The negative control policy reported `READY=true` before the admission test.



The negative control response was saved to an evidence file.



After the test, the negative control policy was removed and the trusted `l3-provenance` policy was restored.



\## 5. Experimental Results



| Test Condition | Actual Workflow Ref | Required Workflow Ref | Expected | Observed | Exit Code |

|---|---|---|---|---|---|

| Trusted L3 policy | `refs/heads/main` | `refs/heads/main` | ACCEPT | ACCEPT | 0 |

| Negative control policy | `refs/heads/main` | `refs/heads/untrusted-test` | REJECT | REJECT | 1 |



\### 5.1. Trusted L3 Policy



The trusted image was accepted by the Kubernetes API server with the original L3 policy.



\*\*Observed Response:\*\*



```text

pod/l1-trusted-control created (server dry run)

```



\*\*Exit Code:\*\* `0`



\### 5.2. Negative Control Policy



The same trusted image was rejected when the policy required a different workflow ref.



\*\*Observed Error:\*\*



```text

Policy l3-content-negative-probe failed:

L3: SLSA provenance content does not match trusted build requirements

```



\*\*Exit Code:\*\* `1`



The rejection was associated with the provenance content validation expression rather than the image signature or attestation signature validation messages.



\## 6. Interpretation



The experiment demonstrates that the tested Kyverno L3 policy is sensitive to the expected `workflow.ref` value in the verified SLSA provenance content.



The trusted image was admitted when its actual branch matched the policy requirement.



The same image was rejected when the expected branch value was changed while preserving the other verification requirements.



These observations support the conclusion that CEL-based provenance content validation can affect Kubernetes admission decisions independently of changes to the container image or its signed attestation.



\## 7. Experimental Limitations



\- The test intentionally changed the policy's expected branch rather than building an image from a different branch.

\- The test used the same legitimate, signed image under both policy conditions.

\- The experiment demonstrates enforcement of the tested `workflow.ref` condition but does not independently test each repository, workflow path, or builder condition.

\- The result does not establish detection of a real compromised build process.

\- No running Pod was created because admission testing used server-side dry-run.

\- A separate S3 experiment is required to evaluate an image produced through an unexpected build process.



\## 8. Evidence



\*\*Policy Definitions:\*\*



\- `policies/l3-provenance.yaml`

\- `policies/l3-content-negative-probe.yaml`



\*\*Policy Snapshot:\*\*



\- `evidence/S2-unauthorized-signer/l3-content-negative-policy-snapshot.yaml`



\*\*Admission Responses:\*\*



\- `evidence/S2-unauthorized-signer/l3-trusted-response.txt`

\- `evidence/S2-unauthorized-signer/l3-content-negative-response.txt`



\*\*Test Manifest:\*\*



\- `experiments/S2-unauthorized-signer/l1-trusted-control.yaml`



\## 9. Conclusion



The L3 provenance content negative control produced the expected rejection.



The experiment supports the conclusion that the verified SLSA provenance `workflow.ref` field is used in the tested Kyverno admission decision.



\*\*Negative Control Status:\*\* Completed  

\*\*Trusted L3 Policy:\*\* Restored and READY  

\*\*Real S3 Unexpected-Build Experiment:\*\* Not yet performed



