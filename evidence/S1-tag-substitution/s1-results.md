\# S1 — Mutable Image Tag Substitution Experiment



\*\*Date:\*\* 2026-12-04  

\*\*Repository:\*\* `yusufcan65/container-supply-chain-security-experiment`  

\*\*Namespace:\*\* `signature-lab`  

\*\*Scenario:\*\* S1 — Image Tag Substitution



\## 1. Objective



This experiment evaluates how Kubernetes admission verification behaves when a mutable container image tag is redirected from a trusted image to an unsigned image.



The experiment distinguishes image tag resolution, digest requirements, and cryptographic signature verification.



\## 2. Experimental Images



\*\*Registry:\*\* `ghcr.io/yusufcan65/container-supply-chain-security-experiment`



\*\*Mutable experimental tag:\*\* `s1-controlled`



\*\*Initial trusted image digest:\*\*



`sha256:09178470669cc7e8bf57e542e5f49c4073657f8492f875aaa3cb2bcd2b875dc5`



\*\*Substituted unsigned image digest:\*\*



`sha256:dc1babd39fe8ac4069330d7a55687ddcd7f82b8403768baec4bb89aa00240572`



The initial image had previously passed Cosign signature and SLSA provenance verification. The substituted image had previously been confirmed to contain no Cosign signature.



\## 3. Experimental Method



The `crane` tool (version `0.22.1`) was used to assign the `s1-controlled` tag to the trusted image, then redirect the same tag to the unsigned image.



Registry digests were recorded before and after substitution using both Crane and Docker Buildx.



The Kubernetes Pod manifest remained unchanged throughout the before-and-after admission tests:



`experiments/S1-tag-substitution/s1-tagged-pod.yaml`



The manifest referenced the mutable tag rather than a digest and specified `imagePullPolicy: Always`.



All admission tests used Kubernetes server-side dry-run.



\## 4. Policy Configuration



The original `l3-provenance` policy had the following configuration:



\- `mutateDigest: false`

\- `required: true`

\- `verifyDigest: true`



A separate experimental policy named `s1-l3-tag-resolution` was created.



It retained the original L3 signature, signer identity, attestation, and provenance content requirements. Its digest configuration differed:



\- `mutateDigest: true`

\- `required: true`

\- `verifyDigest: true`



The original L3 policy was not overwritten.



\## 5. Results



| Test | Registry Tag Target | Policy | Observed Decision | Exit Code |

|---|---|---|---|---|

| Original L3, tag-only reference | Trusted digest | `l3-provenance` | REJECT | 1 |

| Before substitution | Trusted digest | `s1-l3-tag-resolution` | ACCEPT | 0 |

| After substitution | Unsigned digest | `s1-l3-tag-resolution` | REJECT | 1 |



\### 5.1. Original L3 Policy



The original policy rejected the tag-only Pod reference with the message:



`image ghcr.io/yusufcan65/container-supply-chain-security-experiment:s1-controlled does not have a digest`



This result established that the original configuration did not admit the tag-only reference. It did not establish detection of tag substitution.



\### 5.2. Before Substitution



The experimental tag resolved to:



`sha256:09178470669cc7e8bf57e542e5f49c4073657f8492f875aaa3cb2bcd2b875dc5`



The S1-specific L3 policy accepted the Pod.



\*\*Observed response:\*\*



`pod/s1-tag-substitution created (server dry run)`



\*\*Exit code:\*\* `0`



\### 5.3. After Substitution



The same experimental tag resolved to:



`sha256:dc1babd39fe8ac4069330d7a55687ddcd7f82b8403768baec4bb89aa00240572`



The same S1-specific L3 policy rejected the Pod.



\*\*Observed rejection reason:\*\*



`L3: Image signature or signer identity verification failed`



`failed to verify cosign signatures: no signatures found`



\*\*Exit code:\*\* `1`



The Kyverno error identified the substituted digest, demonstrating that the admission validation evaluated the tag's new target.



\## 6. Interpretation



The experiment confirms that the mutable `s1-controlled` tag was redirected from a trusted image to an unsigned image.



Under the S1-specific tag-resolution policy, the trusted target was admitted and the unsigned target was rejected.



The rejection occurred because the newly resolved image lacked a valid Cosign signature, not because the policy maintained or compared a historical record of the tag's previous target.



\## 7. Limitations



\- The before-and-after comparison used a separate S1-specific L3 policy, not the unmodified baseline L3 policy.

\- The substituted image was unsigned. Substitution with another valid, authorized, signed image was not tested.

\- The experiment did not independently test tag substitution under each of the original L1 and L2 policies.

\- Admission tests used server-side dry-run; no running Pod was created.

\- Digest verification and tag resolution do not, by themselves, enforce an approved image version or digest allowlist.

\- The experiment does not establish that all forms of tag substitution are prevented.



\## 8. Evidence



\*\*Pod manifest:\*\*



\- `experiments/S1-tag-substitution/s1-tagged-pod.yaml`



\*\*Experimental policy:\*\*



\- `policies/s1-l3-tag-resolution.yaml`



\*\*Applied policy snapshot:\*\*



\- `evidence/S1-tag-substitution/s1-l3-policy-snapshot.yaml`



\*\*Registry observations:\*\*



\- `evidence/S1-tag-substitution/s1-before-digest.txt`

\- `evidence/S1-tag-substitution/s1-before-inspect.txt`

\- `evidence/S1-tag-substitution/s1-after-digest.txt`

\- `evidence/S1-tag-substitution/s1-after-inspect.txt`



\*\*Admission responses:\*\*



\- `evidence/S1-tag-substitution/s1-before-l3-response.txt`

\- `evidence/S1-tag-substitution/s1-before-l3-tag-resolution-response.txt`

\- `evidence/S1-tag-substitution/s1-after-l3-tag-resolution-response.txt`



\## 9. Conclusion



The S1 tag substitution experiment demonstrated that redirecting a mutable tag from a trusted image to an unsigned image caused the S1-specific L3 admission policy to change its decision from acceptance to rejection.



\*\*S1 observed outcome: Trusted target ACCEPT / Unsigned substituted target REJECT.\*\*



A separate valid-signed-image or rollback scenario is needed to evaluate whether the existing controls enforce deployment freshness and approved image versions.

