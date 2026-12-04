\# S4 — Previous Trusted Release Redeployment (Rollback) Experiment



\*\*Date:\*\* 2026-12-04  

\*\*Repository:\*\* `yusufcan65/container-supply-chain-security-experiment`  

\*\*Kubernetes Context:\*\* `kind-container-supply-chain-exp`  

\*\*Namespace:\*\* `signature-lab`  

\*\*Scenario:\*\* S4 — Rollback / Previous Trusted Release Redeployment  

\*\*Verification Levels:\*\* L1, L2, L3  

\*\*Additional Control:\*\* Approved Release Digest Policy



\## 1. Objective



This experiment evaluates whether container image signature verification, authorized signer identity verification, and SLSA provenance verification are sufficient to prevent the redeployment of a previously trusted release after a newer release has been produced.



The experiment compares three verification levels:



\- \*\*L1 — Signature verification:\*\* Validates container image signatures.

\- \*\*L2 — Signature and authorized signer verification:\*\* Validates image signatures and permitted signing identity.

\- \*\*L3 — Signature, identity, and provenance verification:\*\* Validates image signatures, authorized signer identity, signed SLSA provenance, and configured provenance content requirements.



An additional deployment authorization control is evaluated to determine whether restricting admission to a specifically approved image digest can reject a previously trusted release.



The experiment distinguishes cryptographic trust from deployment approval and release freshness.



\## 2. Experimental Environment



The experiment used:



\- \*\*Container registry:\*\* GitHub Container Registry (GHCR)

\- \*\*Container image repository:\*\* `ghcr.io/yusufcan65/container-supply-chain-security-experiment`

\- \*\*Kubernetes cluster:\*\* `kind-container-supply-chain-exp`

\- \*\*Namespace:\*\* `signature-lab`

\- \*\*Admission controller:\*\* Kyverno

\- \*\*Image signing:\*\* Cosign keyless signatures

\- \*\*Signing identity provider:\*\* GitHub Actions OIDC

\- \*\*Provenance mechanism:\*\* SLSA provenance attestations

\- \*\*Image inspection:\*\* Crane and Docker Buildx

\- \*\*Release workflow:\*\* `.github/workflows/release.yml`



All Kubernetes admission tests used server-side dry-run.



Consequently, successful responses indicate that Pod creation requests passed admission validation. They do not demonstrate that persistent Pods were created or that a running application was downgraded.



\## 3. Experimental Release Images



Two different container image digests were selected from separate executions of the authorized release workflow.



\### 3.1. Previous Trusted Release



\*\*GitHub Actions Run ID:\*\* `47167602856`



\*\*Image tag:\*\*



`release-47167602856-1`



\*\*Image digest:\*\*



`sha256:09178470669cc7e8bf57e542e5f49c4073657f8492f875aaa3cb2bcd2b875dc5`



This image had been produced earlier by the authorized release workflow and had previously passed signature and provenance verification.



It served as the previous trusted release and rollback candidate.



\### 3.2. Current Approved Release



\*\*GitHub Actions Run ID:\*\* `47333809090`



\*\*Image tag:\*\*



`release-47333809090-1`



\*\*Image digest:\*\*



`sha256:8c29d96f146fe8715440090ef33f1cc6ed1ab4e70b2699b715040f9073f4fe8b`



The new release was triggered with:



\- `source\_ref=main`

\- `omit\_provenance=false`



The GitHub Actions workflow completed successfully.



Crane and Docker Buildx returned the same image digest.



Cosign verification with the authorized `release.yml` workflow identity and GitHub Actions OIDC issuer succeeded with exit code `0`.



The new release was also accepted by the original L3 admission policy.



\### 3.3. Definition of Previous and Current Releases



The distinction between the two images was based on their release execution order and explicitly selected deployment approval state.



The current approved release was defined as:



`sha256:8c29d96f146fe8715440090ef33f1cc6ed1ab4e70b2699b715040f9073f4fe8b`



The previous release was defined as:



`sha256:09178470669cc7e8bf57e542e5f49c4073657f8492f875aaa3cb2bcd2b875dc5`



Both release workflows used an application build version value of `1.0.0`.



Therefore, the experiment evaluates the admission of a previous release artifact, not a demonstrated downgrade between different semantic application version numbers.



\## 4. Experimental Design



Two Kubernetes Pod manifests were prepared.



\*\*Current release:\*\*



`experiments/S4-rollback/s4-current-release-pod.yaml`



\*\*Previous release:\*\*



`experiments/S4-rollback/s4-previous-release-pod.yaml`



Both manifests:



\- Used the `signature-lab` namespace.

\- Referenced container images using immutable SHA-256 digests.

\- Specified `imagePullPolicy: Always`.

\- Used Kubernetes Pod `CREATE` admission tests.

\- Were evaluated through server-side dry-run.



The manifests differed in their Pod identity, test labels, and referenced image digest.



Using explicit image digests avoided mutable tag resolution as an experimental variable.



\## 5. Baseline Verification Policies



The experiment reused the original verification policies without modifying their files.



| Level | Policy | Security Requirements |

|---|---|---|

| L1 | `l1-signature-only` | Cosign signature verification |

| L2 | `l2-authorized-signer` | Signature and authorized signing identity |

| L3 | `l3-provenance` | Signature, identity, signed provenance, and provenance content checks |



Each policy was activated separately during its corresponding admission tests.



The original policies used:



\- `mutateDigest: false`

\- `required: true`

\- `verifyDigest: true`



Because the Pod manifests already contained image digests, the experiment did not require the tag-resolution configuration used in the S1 experiment.



\## 6. Baseline Admission Tests



Each verification level was evaluated against both the previous and current release images.



\### 6.1. L3 — Provenance Verification



\*\*Current release:\*\*



\- Policy: `l3-provenance`

\- Decision: ACCEPT

\- Exit code: `0`



Observed response:



`pod/s4-current-release created (server dry run)`



\*\*Previous release:\*\*



\- Policy: `l3-provenance`

\- Decision: ACCEPT

\- Exit code: `0`



Observed response:



`pod/s4-previous-release created (server dry run)`



The original L3 policy accepted both release images.



This indicates that the previous release continued to satisfy the configured image verification and provenance requirements.



The policy did not reject the previous release solely because a newer trusted release existed.



\### 6.2. L1 — Signature Verification



\*\*Previous release:\*\*



\- Policy: `l1-signature-only`

\- Decision: ACCEPT

\- Exit code: `0`



Observed response:



`pod/s4-previous-release created (server dry run)`



\*\*Current release:\*\*



\- Policy: `l1-signature-only`

\- Decision: ACCEPT

\- Exit code: `0`



Observed response:



`pod/s4-current-release created (server dry run)`



The L1 policy accepted both images.



The previous release remained eligible for admission because it satisfied the configured signature verification requirement.



\### 6.3. L2 — Authorized Signer Verification



\*\*Previous release:\*\*



\- Policy: `l2-authorized-signer`

\- Decision: ACCEPT

\- Exit code: `0`



Observed response:



`pod/s4-previous-release created (server dry run)`



\*\*Current release:\*\*



\- Policy: `l2-authorized-signer`

\- Decision: ACCEPT

\- Exit code: `0`



Observed response:



`pod/s4-current-release created (server dry run)`



The L2 policy accepted both images.



The previous release remained valid under the authorized signer requirements, despite being produced before the current approved release.



\### 6.4. Baseline Comparative Results



| Verification Level | Previous Release | Current Release |

|---|---|---|

| L1 — Signature | ACCEPT (0) | ACCEPT (0) |

| L2 — Signature and identity | ACCEPT (0) | ACCEPT (0) |

| L3 — Signature, identity, and provenance | ACCEPT (0) | ACCEPT (0) |



All six baseline admission tests succeeded.



These results demonstrate that the evaluated L1, L2, and L3 policies did not independently enforce the selected current release digest.



\## 7. Additional Approved Digest Control



\### 7.1. Objective



An additional policy was introduced to determine whether explicit deployment authorization could reject the previous trusted release while preserving admission for the current approved release.



The additional policy was not treated as part of the original L1, L2, or L3 verification levels.



It was evaluated as a supplementary deployment control operating alongside L3.



\### 7.2. Policy Configuration



\*\*Policy file:\*\*



`policies/s4-approved-digest.yaml`



\*\*Policy name:\*\*



`s4-approved-digest`



\*\*Resource type:\*\*



`NamespacedValidatingPolicy`



\*\*Namespace:\*\*



`signature-lab`



The policy used a CEL validation expression to compare the Pod's image references against the explicitly approved image reference.



The policy required the relevant container image references to equal:



`ghcr.io/yusufcan65/container-supply-chain-security-experiment@sha256:8c29d96f146fe8715440090ef33f1cc6ed1ab4e70b2699b715040f9073f4fe8b`



The configured rejection message was:



`S4: Image is not the currently approved release digest`



The policy was first submitted through Kubernetes server-side dry-run.



\*\*Result:\*\* Policy definition accepted, exit code `0`.



The policy was subsequently created in Kubernetes and reached `READY=true`.



\### 7.3. Combined Policy Configuration



During the additional admission tests, two policies were active simultaneously:



1\. `l3-provenance`

2\. `s4-approved-digest`



The L3 policy continued to enforce its original signature, authorized identity, and provenance requirements.



The additional policy enforced the explicitly selected deployment digest.



The baseline L3 policy file was not modified.



\## 8. Additional Admission Tests



\### 8.1. Current Approved Release — Positive Control



\*\*Image:\*\*



`sha256:8c29d96f146fe8715440090ef33f1cc6ed1ab4e70b2699b715040f9073f4fe8b`



\*\*Active policies:\*\*



\- `l3-provenance`

\- `s4-approved-digest`



\*\*Observed decision:\*\* ACCEPT



\*\*Exit code:\*\* `0`



\*\*Observed response:\*\*



`pod/s4-current-release created (server dry run)`



The current release passed admission with both policies active.



This confirms that the additional approved digest restriction did not prevent admission of the explicitly authorized release.



\### 8.2. Previous Trusted Release — Negative Control



\*\*Image:\*\*



`sha256:09178470669cc7e8bf57e542e5f49c4073657f8492f875aaa3cb2bcd2b875dc5`



\*\*Active policies:\*\*



\- `l3-provenance`

\- `s4-approved-digest`



\*\*Observed decision:\*\* REJECT



\*\*Exit code:\*\* `1`



\*\*Observed rejection:\*\*



`Policy s4-approved-digest failed: S4: Image is not the currently approved release digest`



The previous release was rejected by the additional deployment authorization policy.



The rejection was attributed to the `s4-approved-digest` policy rather than a Cosign signature or SLSA provenance verification failure.



\## 9. Complete Experimental Results



| Verification Configuration | Previous Release | Current Release |

|---|---|---|

| L1 — Signature | ACCEPT (0) | ACCEPT (0) |

| L2 — Signature + authorized signer | ACCEPT (0) | ACCEPT (0) |

| L3 — Signature + identity + provenance | ACCEPT (0) | ACCEPT (0) |

| L3 + approved digest policy | REJECT (1) | ACCEPT (0) |



A total of eight admission tests were performed across the baseline verification levels and the additional approved digest control.



\## 10. Interpretation



The experiment demonstrated that a previous release image could remain valid under all three cryptographic and provenance verification levels even after a newer trusted release had been produced.



The previous release successfully satisfied:



\- L1 signature verification

\- L2 authorized signer verification

\- L3 signature, identity, and provenance verification



The baseline policies did not independently enforce an approved current release digest.



When an additional digest restriction was activated alongside L3, the previous release was rejected while the current release remained accepted.



The results distinguish two security properties:



\*\*Artifact trustworthiness:\*\* Whether the image has valid cryptographic signatures, an authorized signer identity, and trusted provenance evidence.



\*\*Deployment authorization:\*\* Whether the specific image digest is currently approved for deployment.



The observed baseline admission decisions show that satisfying artifact trustworthiness requirements does not necessarily establish current deployment authorization.



The additional policy addressed this limitation by enforcing an explicitly selected digest.



\### 10.1. Security Implication



An older image may retain valid signatures and provenance even after a newer release has been approved.



Signature and provenance validation alone do not inherently establish that an image is the most recently approved deployment artifact.



A separate release authorization or freshness mechanism is needed when deployment policy requires an exact approved image version or digest.



\### 10.2. Scope of the Additional Protection



The supplementary policy enforced a fixed image digest.



It was not an automated release freshness mechanism and did not dynamically determine the latest secure or approved version.



The approved digest was selected explicitly for the experiment.



A production implementation would require a reliable process for maintaining and updating approved releases.



\## 11. Limitations



The experiment has several limitations.



1\. \*\*Admission-level evaluation:\*\* All tests used Kubernetes server-side dry-run. No persistent application Pod was deployed, and no running application was rolled back.



2\. \*\*Release order rather than semantic version downgrade:\*\* Both release builds used application version `1.0.0`. The previous/current distinction was based on release execution order and explicit approval of the newer digest.



3\. \*\*Fixed approved digest:\*\* The additional policy used a manually configured digest rather than an automated version or release authorization system.



4\. \*\*Selected release pair:\*\* The experiment evaluated two specific trusted release artifacts. The results do not establish behavior across every possible image or release lifecycle.



5\. \*\*Pod CREATE admission scope:\*\* The policies were tested through Pod creation requests. Other deployment operations, workload controllers, and runtime update scenarios were not independently evaluated.



6\. \*\*No deployed workload state:\*\* The test did not establish an actual current-to-previous application state transition. It evaluated whether a Pod referencing an earlier trusted release would be admitted.



7\. \*\*Explicit digest references:\*\* The experiment used immutable digest references. Mutable tag substitution behavior was evaluated separately in S1.



8\. \*\*Policy-specific conclusion:\*\* The observed results describe the configured L1, L2, and L3 policies. They should not be generalized to every possible implementation of Cosign, Kyverno, or SLSA-based verification.



\## 12. Evidence and Reproducibility



\### 12.1. Pod Manifests



\- `experiments/S4-rollback/s4-current-release-pod.yaml`

\- `experiments/S4-rollback/s4-previous-release-pod.yaml`



\### 12.2. Additional Deployment Policy



\- `policies/s4-approved-digest.yaml`



\### 12.3. Applied Policy Snapshot



\- `evidence/S4-rollback/s4-approved-digest-policy-snapshot.yaml`



\### 12.4. Baseline Admission Evidence



\*\*L1:\*\*



\- `evidence/S4-rollback/s4-previous-l1-response.txt`

\- `evidence/S4-rollback/s4-current-l1-response.txt`



\*\*L2:\*\*



\- `evidence/S4-rollback/s4-previous-l2-response.txt`

\- `evidence/S4-rollback/s4-current-l2-response.txt`



\*\*L3:\*\*



\- `evidence/S4-rollback/s4-previous-l3-response.txt`

\- `evidence/S4-rollback/s4-current-l3-response.txt`



\### 12.5. Additional Policy Admission Evidence



\- `evidence/S4-rollback/s4-current-l3-approved-digest-response.txt`

\- `evidence/S4-rollback/s4-previous-l3-approved-digest-response.txt`



\### 12.6. Release Identification



\*\*Previous trusted release:\*\*



GitHub Actions Run ID: `47167602856`



\*\*Current approved release:\*\*



GitHub Actions Run ID: `47333809090`



Both release images were referenced by their full SHA-256 digests.



\## 13. Environment Restoration



After completing the additional policy tests:



\- The experimental `s4-approved-digest` policy was deleted from Kubernetes.

\- The original `l3-provenance` policy remained active.

\- The original L3 policy reported `READY=true`.

\- No `NamespacedValidatingPolicy` resources remained in the `signature-lab` namespace.



The original baseline policy files were not modified.



\## 14. Conclusion



The S4 experiment evaluated whether previous trusted release artifacts remained admissible under progressively stronger container image verification levels.



All three baseline verification levels accepted both the previous and current release images.



Therefore, within the evaluated configuration, signature verification, authorized signer verification, and SLSA provenance verification did not independently enforce the explicitly selected current release digest.



An additional approved digest policy successfully differentiated the two release artifacts:



\- \*\*Current approved release:\*\* ACCEPT

\- \*\*Previous trusted release:\*\* REJECT



The rejection was caused by the additional deployment authorization requirement rather than the absence of valid cryptographic signatures or provenance.



\*\*Final S4 finding:\*\* Cryptographic image trust and deployment authorization are distinct security properties. A previous trusted release may remain admissible under L1, L2, and L3 unless an additional policy restricts deployment to currently approved artifacts.



The experiment demonstrates an admission-level control for previous release redeployment. It does not demonstrate a runtime application downgrade or a semantic version rollback.

