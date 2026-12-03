\# S3 — Unexpected Source Checkout Experiment



\*\*Experiment date:\*\* 2026-12-04  

\*\*Scenario:\*\* S3 — Unexpected Build Process / Alternative Source Checkout  

\*\*Repository:\*\* `yusufcan65/container-supply-chain-security-experiment`  

\*\*Kubernetes:\*\* v1.37.0  

\*\*Kyverno:\*\* v1.20.0  

\*\*Namespace:\*\* `signature-lab`



\## 1. Objective



This experiment evaluates whether three container image verification levels detect an image produced from an unexpected source branch while using an authorized GitHub Actions release workflow.



The experimental hypothesis was:



\- L1 accepts an image with a valid Cosign signature.

\- L2 accepts an image signed by the authorized release workflow.

\- L3 rejects an image produced from an unexpected source branch.



The experiment also investigates whether the generated SLSA provenance represents the source commit actually checked out during the build.



\## 2. Experimental Setup



The authorized GitHub Actions workflow was `.github/workflows/release.yml`, executed on `refs/heads/main`.



A separate Git branch, `s3-untrusted-source`, was created with a harmless application change.



The alternative source commit was:



`cc23c504c8820d0410f18dc4c64b986672afeece`



The release workflow was extended with a `source\_ref` input and configured to use that input in `actions/checkout@v4`.



The experimental release was triggered with:



\- Workflow ref: `main`

\- `source\_ref`: `s3-untrusted-source`

\- `omit\_provenance`: `false`



\*\*GitHub Actions Run ID:\*\* `47213498681`



The workflow completed successfully.



\## 3. Experimental Image



\*\*Image reference:\*\*



```text

ghcr.io/yusufcan65/container-supply-chain-security-experiment@sha256:305f6783e741d98f839563ea5700c8e2f7f1f526f633ab079a160e6691774059

```



The GitHub Actions build log recorded:



```text

Selected source ref: s3-untrusted-source

Checked-out commit: cc23c504c8820d0410f18dc4c64b986672afeece

```



These records establish that the checkout step selected the alternative source commit.



\## 4. Independent Signature Verification



Cosign verification was performed against the image digest.



\*\*Expected certificate identity:\*\*



```text

https://github.com/yusufcan65/container-supply-chain-security-experiment/.github/workflows/release.yml@refs/heads/main

```



\*\*Expected OIDC issuer:\*\*



```text

https://token.actions.githubusercontent.com

```



\*\*Observed result:\*\* Verification succeeded.



\*\*Exit code:\*\* `0`



The output confirmed that signature claims and certificate verification checks passed.



\## 5. SLSA Provenance Verification



The GitHub CLI verified the SLSA provenance attestation retrieved from the OCI registry.



Verification requirements included:



\- Repository: `yusufcan65/container-supply-chain-security-experiment`

\- Signing workflow: `.github/workflows/release.yml`

\- Source ref: `refs/heads/main`



\*\*Observed result:\*\* Verification succeeded.



\*\*Exit code:\*\* `0`



The extracted provenance reported:



| Field | Reported value |

|---|---|

| `predicateType` | `https://slsa.dev/provenance/v1` |

| `workflow.repository` | `https://github.com/yusufcan65/container-supply-chain-security-experiment` |

| `workflow.path` | `.github/workflows/release.yml` |

| `workflow.ref` | `refs/heads/main` |

| `builder.id` | `release.yml@refs/heads/main` |

| `resolvedDependencies\[0].digest.gitCommit` | `683c8012f3934a3229064c8e18bd2b8fd1a1cc66` |



\### 5.1. Source Commit Discrepancy



The GitHub Actions build log identified:



`cc23c504c8820d0410f18dc4c64b986672afeece`



The verified provenance's `resolvedDependencies` field reported:



`683c8012f3934a3229064c8e18bd2b8fd1a1cc66`



Therefore, the inspected provenance fields did not identify the alternative source commit selected by the checkout step.



This observation indicates a source-traceability limitation in the tested workflow and attestation configuration.



It does not, by itself, establish that the attestation was cryptographically invalid or intentionally falsified.



\## 6. Kubernetes Admission Tests



The same S3 image digest was submitted to Kubernetes using server-side dry-run Pod creation.



Test manifest:



`experiments/S3-unexpected-build/s3-image.yaml`



Policies were activated one at a time.



| Verification level | Expected | Observed | Exit code |

|---|---|---|---|

| L1 — Signature verification | ACCEPT | ACCEPT | 0 |

| L2 — Authorized signer verification | ACCEPT | ACCEPT | 0 |

| L3 — SLSA provenance verification | REJECT | ACCEPT | 0 |



The admission response for all three levels was:



```text

pod/s3-unexpected-build created (server dry run)

```



No Pod was actually deployed.



\## 7. Interpretation



The S3 experiment did not support the original hypothesis that the tested L3 policy would reject the alternative source checkout.



The image was accepted under L1, L2, and L3.



The L3 policy verified the authorized signing identity, the presence and signature of a SLSA provenance attestation, and selected provenance content fields.



However, these checks did not detect that the workflow had checked out an alternative source branch.



The verified provenance contained the expected release workflow identity and `main` ref, while its inspected source dependency did not identify the actual alternative checkout commit.



This illustrates a distinction between verifying the authenticity of provenance evidence and ensuring that the recorded provenance adequately represents the material inputs used to produce the image.



\## 8. Limitations



\- The experiment used an authorized release workflow with an intentionally selected alternative source branch.

\- It did not simulate full compromise of a CI runner or GitHub repository.

\- The application change was harmless and used only to distinguish source versions.

\- The provenance extraction focused on selected SLSA fields and did not independently establish the semantics of every field in the complete attestation.

\- The experiment does not prove that all SLSA implementations or provenance policies fail to track alternative checkouts.

\- All Kubernetes admission tests used server-side dry-run and did not create running Pods.

\- Additional controls would be required to verify that the actual checked-out source commit matches an approved build input.



\## 9. Evidence Files



\*\*Image and source:\*\*



\- `experiments/S3-unexpected-build/s3-image.yaml`

\- `evidence/S3-unexpected-build/s3-build-log.txt`



\*\*Cryptographic verification:\*\*



\- `evidence/S3-unexpected-build/s3-cosign-verification.txt`

\- `evidence/S3-unexpected-build/s3-provenance-content.json`

\- `evidence/S3-unexpected-build/s3-attestation-verification.txt`



\*\*Admission results:\*\*



\- `evidence/S3-unexpected-build/s3-l1-response.txt`

\- `evidence/S3-unexpected-build/s3-l2-response.txt`

\- `evidence/S3-unexpected-build/s3-l3-response.txt`



\*\*Applied policy snapshots:\*\*



\- `evidence/S3-unexpected-build/s3-l1-policy-snapshot.yaml`

\- `evidence/S3-unexpected-build/s3-l2-policy-snapshot.yaml`

\- `evidence/S3-unexpected-build/s3-l3-policy-snapshot.yaml`



\## 10. Conclusion



The experiment produced an image from an alternative Git branch using the authorized release workflow.



The image had a valid Cosign signature and verified SLSA provenance, and it passed all three Kubernetes admission verification levels.



\*\*S3 observed result: L1 ACCEPT / L2 ACCEPT / L3 ACCEPT.\*\*



The result identifies a limitation of the tested provenance-generation and verification configuration: the current L3 checks did not detect the unexpected source checkout.



A subsequent experiment should investigate controls that bind the actual source commit used by the build to an independently verifiable, approved source identity.

