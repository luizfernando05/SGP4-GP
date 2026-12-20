# Getting started: Windows, Codex, GitHub, Drive, and Colab

## 1. Prepare the local folder

Extract the ZIP into a working folder, for example `C:\Projects\sgp4-thesis`. Open the extracted folder containing `README.md` as a project in Codex in the ChatGPT app. Provide the three PDFs to Codex in the project or specify their locations, without publishing them to Git without authorization. Research and experiments will start from scratch; previous notebooks and results are not needed.

## 2. GitHub

Create an empty repository, preferably private. In PowerShell in the project folder, with Git installed:

```powershell
git init
git branch -M main
git add .
git status
git commit -m "Initial research project scaffold"
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Review `git status` and staged content before committing; do not add data or secrets. Configure GitHub authentication for your environment. A private repository does not replace a review of data rights.

## 3. Google Drive

Create `My Drive/SGP4_Thesis/` with `data/raw`, `data/interim`, `data/processed`, `outputs`, and `models` subfolders. The repository holds code and configurations without secrets; Drive holds data and results. Creating these folders is a manual step or a separate task for an authorized connector; this package does not create them automatically. Back up files and record provenance. Drive files do not automatically sync to Git.

## 4. Run in Colab

Open `notebooks/00_environment_check.ipynb` in Colab from GitHub or upload it. Run the cells in order. The notebook mounts Drive, clones the repository into `/content/sgp4-thesis`, and installs dependencies when requested. Set `REPO_URL` to your repository. The example clone works directly for a public repository. For a private repository, use secure authentication available in Colab or upload the code manually; never place a token in a URL, cell, or output.

The Colab runtime is temporary: changes under `/content` can be lost. Save outputs under `/content/drive/MyDrive/SGP4_Thesis/outputs` and bring code changes back to the local repository before committing. Drive and GitHub do not sync automatically. Free-tier availability and capacity vary; do not assume a GPU.

## 5. Working routine

In Codex, apply one prompt at a time; inspect changes and tests, then commit after each approved stage. Run experiments in Colab, save outputs and metadata to Drive, and record only authorized configurations, code, and summaries in the repository.
