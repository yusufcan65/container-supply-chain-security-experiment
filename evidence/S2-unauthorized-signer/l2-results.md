\# S2 — L2 Authorized Signer Verification Results



\*\*Date:\*\* 2026-12-03  

\*\*Kubernetes:\*\* v1.37.0  

\*\*Kyverno:\*\* v1.20.0  

\*\*Namespace:\*\* `signature-lab`  

\*\*Policy:\*\* `l2-authorized-signer`  

\*\*Policy API:\*\* `policies.kyverno.io/v1`  

\*\*Policy Kind:\*\* `NamespacedImageValidatingPolicy`  

\*\*Experiment Repository:\*\* `yusufcan65/container-supply-chain-security-experiment`



\## 1. Experimental Objective



This experiment evaluates whether the L2 verification policy distinguishes between container images signed by an explicitly authorized GitHub Actions workflow and images signed by another workflow from the same repository.



The L2 policy restricts acceptable signing identities to the trusted `release.yml` workflow on the `main` branch.



Three test cases were evaluated:



1\. A trusted release image signed by the authorized workflow.

2\. An S2 image signed by a different workflow.

3\. An unsigned image used as a negative control.



The experiment compares the observed L2 admission decisions with the previously recorded L1 results.



\## 2. Verification Policy



The L2 policy is defined in:



`policies/l2-authorized-signer.yaml`



It uses the same Kubernetes resource matching rules, registry scope, signature verification mechanism, and enforcement settings as L1.



The policy configuration includes:



\- `validationActions: Deny`

\- `failurePolicy: Fail`

\- `mutateDigest: false`

\- `required: true`

\- `verifyDigest: true`

\- `background.enabled: false`

\- Kubernetes operation: `CREATE`

\- Kubernetes resource: `pods`



The keyless Cosign attestor uses the OIDC issuer:



`https://token.actions.githubusercontent.com`



The permitted certificate identity is defined by:



```text

^https://github\\.com/yusufcan65/container-supply-chain-security-experiment/\\.github/workflows/release\\.yml@refs/heads/main$

```



Unlike L1, this expression allows only the `release.yml` workflow identity.



The policy retains the same `verifyImageSignatures` validation expression as L1.



The L2 policy passed Kubernetes server-side dry-run validation before activation.



During the transition, the L1 policy was removed from the experimental namespace, and L2 was applied.



The active L2 policy subsequently reported `READY=true`.



\## 3. Experimental Images



\### 3.1. Trusted Release Image



\*\*Signing Workflow:\*\* `.github/workflows/release.yml`  

\*\*Workflow Run ID:\*\* `47167602856`  

\*\*Run Attempt:\*\* `1`



Image digest:



```text

sha256:09178470669cc7e8bf57e542e5f49c4073657f8492f875aaa3cb2bcd2b875dc5

```



The image has a valid Cosign signature associated with the authorized release workflow.



\### 3.2. S2 Unauthorized Signer Image



\*\*Signing Workflow:\*\* `.github/workflows/test-sign.yml`  

\*\*Workflow Run ID:\*\* `47171579592`  

\*\*Run Attempt:\*\* `1`



Image digest:



```text

sha256:619096b9dd4937abbbc79189cecd2b76086b005185833aad5502b5b5fdc23ffa

```



The S2 image was signed using a valid GitHub Actions OIDC identity, but that identity belongs to `test-sign.yml` rather than the authorized `release.yml` workflow.



Independent Cosign verification previously established that the signature was accepted when the `test-sign.yml` identity was expected and rejected when the `release.yml` identity was required.



\### 3.3. Unsigned Negative Control



\*\*Build Workflow:\*\* `.github/workflows/unsigned-image.yml`  

\*\*Workflow Run ID:\*\* `47181134044`  

\*\*Run Attempt:\*\* `1`



Image digest:



```text

sha256:dc1babd39fe8ac4069330d7a55687ddcd7f82b8403768baec4bb89aa00240572

```



Independent Cosign verification reported `no signatures found`, with exit code `10`.



\## 4. Experimental Method



All tests were performed against the Kubernetes cluster:



`kind-container-supply-chain-exp`



The active verification policy was:



`l2-authorized-signer`



The tests used Kubernetes server-side dry-run Pod creation requests:



```text

kubectl --context kind-container-supply-chain-exp create --dry-run=server -f <manifest>

```



The same Pod manifests and immutable image digests used in the L1 controls were reused for the L2 tests.



The admission responses were redirected into separate evidence files, and command exit codes were observed in the terminal.



No test Pods were persisted by these requests.



\## 5. Results



| Test Case | Expected | Observed | Exit Code |

|---|---|---|---|

| Trusted release image | ACCEPT | ACCEPT | 0 |

| S2 unauthorized signer image | REJECT | REJECT | 1 |

| Unsigned negative control | REJECT | REJECT | 1 |



\### 5.1. Trusted Release Image — Positive Control



\*\*Manifest:\*\* `experiments/S2-unauthorized-signer/l1-trusted-control.yaml`



Observed response:



```text

pod/l1-trusted-control created (server dry run)

```



\*\*Exit Code:\*\* `0`



The Kubernetes API server accepted the trusted release image under L2.



This result shows that the L2 policy allowed the tested image signed by the authorized release workflow.



\### 5.2. S2 Unauthorized Signer Image



\*\*Manifest:\*\* `experiments/S2-unauthorized-signer/l1-s2-test.yaml`



The request was rejected by the Kyverno admission webhook.



\*\*Exit Code:\*\* `1`



The error identified the policy:



```text

Policy l2-authorized-signer failed

```



The verification details included:



```text

no matching CertificateIdentity found

```



The expected identity was:



```text

https://github.com/yusufcan65/container-supply-chain-security-experiment/.github/workflows/release.yml@refs/heads/main

```



The certificate identity found in the image signature was:



```text

https://github.com/yusufcan65/container-supply-chain-security-experiment/.github/workflows/test-sign.yml@refs/heads/main

```



This establishes that the observed admission rejection was associated with signer identity mismatch.



The same image digest was previously accepted under L1.



\### 5.3. Unsigned Negative Control



\*\*Manifest:\*\* `experiments/S2-unauthorized-signer/l1-unsigned-control.yaml`



The request was rejected by the Kyverno admission webhook.



\*\*Exit Code:\*\* `1`



The error identified the L2 policy and reported:



```text

failed to verify cosign signatures: no signatures found

```



The unsigned image was therefore rejected because no Cosign signature was found for the image digest.



\## 6. Comparison Between L1 and L2



| Test Case | L1 Observed | L2 Observed |

|---|---|---|

| Trusted release image | ACCEPT | ACCEPT |

| S2 unauthorized signer image | ACCEPT | REJECT |

| Unsigned negative control | REJECT | REJECT |



The trusted release image was accepted under both policies.



The S2 image was accepted under L1 but rejected under L2.



The unsigned image was rejected under both policies.



The L1 and L2 policy definitions differed in the policy name, error message, and certificate identity regular expression. Their other verification settings remained unchanged.



The distinguishing security requirement was the restriction of the allowed signing workflow identity to `release.yml`.



\## 7. Interpretation



The L2 experiment demonstrated that the tested image signed by `test-sign.yml` was rejected when the policy required a signature associated with `release.yml`.



The rejection was not caused by the absence of a signature. The S2 image had previously passed independent Cosign verification using its actual signing identity.



Instead, the Kyverno admission response explicitly identified a mismatch between the expected and observed certificate identities.



These results support the conclusion that restricting accepted signer identities can prevent admission of images signed by workflows that are outside the configured authorization policy.



Within the tested conditions, L2 provided a stricter authorization decision than L1 for the S2 image.



\## 8. Experimental Limitations



\- The experiments used Kubernetes server-side dry-run admission requests.

\- The tests evaluated admission decisions rather than application execution.

\- The results apply to the specific policies, image digests, signing identities, and environment tested.

\- The L2 policy authorizes a particular workflow identity but does not independently establish that every build step or dependency was trustworthy.

\- The experiment does not yet establish L3 provenance verification behavior.

\- The tests do not demonstrate general protection against every possible unauthorized signing or software supply-chain attack.



\## 9. Evidence and Reproducibility



\### Policy Definition and Snapshot



\- `policies/l2-authorized-signer.yaml`

\- `evidence/S2-unauthorized-signer/l2-policy-snapshot.yaml`



\### Kubernetes Admission Responses



\- `evidence/S2-unauthorized-signer/l2-trusted-response.txt`

\- `evidence/S2-unauthorized-signer/l2-s2-response.txt`

\- `evidence/S2-unauthorized-signer/l2-unsigned-response.txt`



\### Test Manifests



\- `experiments/S2-unauthorized-signer/l1-trusted-control.yaml`

\- `experiments/S2-unauthorized-signer/l1-s2-test.yaml`

\- `experiments/S2-unauthorized-signer/l1-unsigned-control.yaml`



\### Independent Signature Verification



\- `evidence/S2-unauthorized-signer/allowed-identity-verification.txt`

\- `evidence/S2-unauthorized-signer/rejected-identity-verification.txt`



\### GitHub Actions Workflows



\- `.github/workflows/release.yml`

\- `.github/workflows/test-sign.yml`

\- `.github/workflows/unsigned-image.yml`



\## 10. Conclusion



The L2 policy produced the expected admission decisions in all three controlled tests.



The trusted release image was accepted, while the S2 image and the unsigned negative control were rejected.



The comparison with L1 demonstrates the observed effect of restricting acceptable signer identities to a specifically authorized release workflow.



\*\*L1 Status:\*\* Completed  

\*\*L2 Status:\*\* Completed for the S2 scenario  

\*\*L3 Status:\*\* Not yet evaluated



