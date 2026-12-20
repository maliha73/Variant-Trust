# When Should VariantTrust Say “Unsure”? A Study of Conflicting Lab Reports in ClinVar

CSE526, Bioinformatics Algorithms, Fall 2026. East West University. Project 07.

VariantTrust compares lab reports about a DNA change. It gives a label or says “unsure.” Each explanation points to the reports behind it. This tool is for research only. Do not use it for patient care.

# Group Members (Name – Student IDs)

Group 01

| Name | Student ID | EWU email |
| --- | --- | --- |
| A N M Maliha Akhter | 2026-1-96-010 | 2026-1-96-010@std.ewubd.edu |
| Md Ferdows | 2026-1-96-007 | 2026-1-96-007@std.ewubd.edu |
| Pranobesh Barua | 2026-1-96-017 | 2026-1-96-017@std.ewubd.edu |
| Safayet Khan | 2026-1-96-024 | 2026-1-96-024@std.ewubd.edu |

**Supervisor**  
Dr Hasan Mahmud  
Department of Computer Science and Engineering  
East West University, Aftabnagar, Dhaka  
hasan.mahmud@ewubd.edu

# Project Resources

- **Overleaf Project Link** — https://www.overleaf.com/project/6b2830eb41e3e0eaac4a4495/share#699fab76aeb1e35c5a1d3dc62686d0039577a2d93a8c837d
- **GitHub Repository Link** — https://github.com/maliha73/Variant-Trust
- **Dataset Name and Link** — [NCBI ClinVar summary files](https://ftp.ncbi.nlm.nih.gov/pub/clinvar/tab_delimited/). The study used the 9 December 2026 snapshot.
- **Google Drive Project Folder Link** — https://drive.google.com/drive/folders/13YjQ8SPq15yj5bgJDsLroLWbTK0MvUu9?usp=drive_link
- **Related Research Papers Folder Link** — https://drive.google.com/drive/folders/1pJCPEttON0evadmPEQtjllXDT3N5qcdX?usp=drive_link
- **Additional Documents/Resources** — [ClinVar downloads](https://www.ncbi.nlm.nih.gov/clinvar/docs/downloads/), [review status](https://www.ncbi.nlm.nih.gov/clinvar/docs/review_status/) and [data use guidance](https://www.ncbi.nlm.nih.gov/clinvar/docs/maintenance_use/).

# Individual Contributions

- **Maliha** worked on conceptualization, data collection, experimentation and project coordination.
- **Ferdows** reviewed the literature, wrote the first draft, and reviewed and edited the report.
- **Pranobesh** coordinated the project, reviewed the literature, and reviewed and edited the report.
- **Safayet** worked on methodology, implementation and validation.

# Reproducibility

## Check the saved results

The report uses the original executed `VariantTrust.ipynb`. The copy in the code folder has no saved output. Keep the original file with the results.

The checker needs Python 3 and no extra packages. From the project folder, run

```sh
python3 submission/check_saved_run.py VariantTrust.ipynb
```

If you put the code directly in a GitHub repository, run the script from the repository root. Give it the path to the original notebook with results.

```sh
python3 check_saved_run.py ../VariantTrust.ipynb
```

The script reads the stored tables. It does not run the notebook or contact a model. It checks the row totals, case split, answer count and main comparison. It also checks the size of the separate model sample.

| What to check | Saved result | Notebook section |
| --- | --- | --- |
| Cases for setting the rule | 2,619 | 6 |
| Cases for testing the rule | 2,620 | 6 |
| VariantTrust answers | 2,289 of 2,620 (87.4%) | 10.1 and 14 |
| Expert matches among those answers | 97.5% | 10.1 |
| Accuracy at equal coverage | VariantTrust 96.9%, ClinVar rule 97.9% | 11 |
| Cases the ClinVar rule left open | 78 correct, 42 wrong, 13 skipped | 11 and 18 |
| Separate language model sample | 164 cases | 15 |
| Explanation checks | 4.1% of draft claims failed. The same checker flagged 0% after screening. | 17 |

## Required software and libraries

The original run used Google Colab and Python 3. The notebook imports pandas, NumPy, Matplotlib, NetworkX, IPython and the local packages `lib/common` and `lib/varianttrust`. The optional app imports `app.py`.

**Full rerun limit.** The local packages, the original `requirements.txt`, the data pack and the model cache are missing from this copy. The saved results can be checked. A full run needs the original project library. Installing public packages alone will not supply it.

## Installation and execution

With the complete project files, place the clean notebook next to the original `lib/` and `requirements.txt`. In that folder, run

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install jupyterlab
jupyter lab VariantTrust.ipynb
```

1. Run the notebook in order. Select the `core` genes BRCA1, BRCA2, MLH1 and MSH2. Keep seed 42.
2. For the recorded release, use the original pack named `pack_2026-12-09` or the exact two files below. A new download can give different results. The sample spreadsheet cannot replace those files.
3. For local files, choose `DATA_MODE = "local"` and `RELEASE_LABEL = "2026-12-09"`. Set `VT_LOCAL_VS` and `VT_LOCAL_SS` to the paths of the two files before starting Jupyter. Use a fresh working folder if you need to avoid a cached pack.
4. Check the file hashes in section 3. Run through section 14 for the main comparison. Section 19 exports the results.
5. The clean notebook turns model calls off by default. The saved run used `gpt-5.6-terra` with a limit of 200 cases. Sampling gave 164 cases. To repeat the model test, use the original replies if available. Fresh calls need the provider package, model access, `VT_LLM_BACKEND=openai` and a private `OPENAI_API_KEY`. Calls may cost money and can give different answers. Keep keys out of GitHub.
6. Read the main results in sections 10 and 11. Compare the language model only with the same sample in sections 15 to 17. Skip the optional web app for this test. Never use demo scores as study results.

## Source file checks

The notebook recorded both files on 14 December 2026. Check them with `shasum -a 256 variant_summary.txt.gz submission_summary.txt.gz`.

| File | SHA-256 from the saved run |
| --- | --- |
| [variant_summary.txt.gz](https://ftp.ncbi.nlm.nih.gov/pub/clinvar/tab_delimited/variant_summary.txt.gz) | `317873b4521a42fe77aa8114ee0af0f7c508d013f4c4352b32162730bf858065` |
| [submission_summary.txt.gz](https://ftp.ncbi.nlm.nih.gov/pub/clinvar/tab_delimited/submission_summary.txt.gz) | `ae9edc43fd7848015ad968a4c4a6057aeeb8b5e241439f51d66b13ac7cce8716` |

The links point to the current files. The dates and checksums identify the study copies.
