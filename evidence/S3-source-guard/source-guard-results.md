\# S3 — Source Commit Integrity Guard Experiment



\*\*Date:\*\* 2026-12-04  

\*\*Repository:\*\* `yusufcan65/container-supply-chain-security-experiment`  

\*\*Workflow:\*\* `.github/workflows/release-source-guard.yml`



\## 1. Objective



This experiment evaluates whether a GitHub Actions source commit integrity check can prevent an unexpected source checkout before container image construction.



It is a CI/CD security improvement experiment conducted separately from the original S3 Kubernetes admission tests.



\## 2. Security Control



The source guard compares:



\- `GITHUB\_SHA`: The commit associated with the workflow execution.

\- `git rev-parse HEAD`: The commit actually checked out in the working directory.



If these values differ, the workflow terminates with exit code 1 before building, signing, or attesting the container image.



The original `release.yml` workflow remains unchanged.



\## 3. Experimental Method



Two executions of the source-guarded workflow were performed.



| Parameter | Positive control | Negative control |

|---|---|---|

| Workflow branch | `main` | `main` |

| Selected source | `main` | `s3-untrusted-source` |

| Provenance generation | Enabled | Enabled |

| Run ID | `47324456994` | `47324803393` |



\## 4. Positive Control



\*\*GitHub Actions Run ID:\*\* `47324456994`



\*\*Observed workflow result:\*\* SUCCESS



\*\*Exit code:\*\* `0`



The workflow completed successfully with the authorized `main` source.



The successful execution demonstrates that the source guard did not prevent the tested legitimate release workflow from completing.



\## 5. Negative Control



\*\*GitHub Actions Run ID:\*\* `47324803393`



\*\*Observed workflow result:\*\* FAILURE



\*\*Exit code:\*\* `1`



Expected workflow commit:



`d4ed9617eb86af2a588590ce3204646065b7cebd`



Actual checked-out source commit:



`cc23c504c8820d0410f18dc4c64b986672afeece`



\*\*Observed error:\*\*



```text

Source integrity verification failed

Checked-out source does not match the workflow commit

```



The `Verify source commit integrity` step failed.



The following stages were skipped:



\- Docker Buildx setup

\- GHCR login

\- Container image build and push

\- Cosign installation

\- Image signing

\- SLSA provenance attestation generation



Thus, the tested unexpected source checkout was rejected before container image construction.



\## 6. Results



| Test | Expected | Observed |

|---|---|---|

| Authorized `main` checkout | ACCEPT | ACCEPT |

| Alternative source checkout | REJECT | REJECT |



\## 7. Interpretation



The experiment demonstrates that the implemented CI/CD source guard detects the tested mismatch between the workflow commit and the actual checked-out source commit.



In the earlier S3 experiment, the unguarded release workflow successfully built and signed an image from the alternative source, and the L1, L2, and L3 admission policies accepted that image.



In this additional experiment, the source guard prevented the same alternative source selection before image construction.



The results illustrate the value of combining admission-stage verification with build-stage source integrity controls.



\## 8. Limitations



\- This is a CI/CD control, not a Kubernetes admission policy.

\- The check assumes that `GITHUB\_SHA` is the intended authorized source commit.

\- The control does not independently establish the integrity of every dependency or build input.

\- A compromised workflow or runner could potentially bypass or modify the check.

\- The result applies to the tested unexpected checkout method, not all possible software supply-chain attacks.

\- The source-guarded workflow has a different signing identity from the original release workflow. Its results are not directly equivalent to L2/L3 admission tests.



\## 9. Evidence



\*\*Workflow:\*\*



`.github/workflows/release-source-guard.yml`



\*\*Positive control:\*\*



\- `evidence/S3-source-guard/positive-run-log.txt`

\- `evidence/S3-source-guard/positive-run-summary.txt`



\*\*Negative control:\*\*



\- `evidence/S3-source-guard/negative-run-log.txt`

\- `evidence/S3-source-guard/negative-run-summary.txt`



\## 10. Conclusion



The source integrity guard passed the positive control and rejected the alternative source checkout in the negative control.



The negative test failed specifically at the source commit verification step, before image build, signing, and attestation.



\*\*Source Guard Experiment Status: Completed.\*\*



The result provides evidence that a build-stage source integrity check can address the specific alternative checkout behavior that was not rejected by the tested L3 admission policy.

