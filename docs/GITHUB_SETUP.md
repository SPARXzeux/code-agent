# GitHub setup

1. Extract the archive. The `Architecture_Code_Agent` folder is the repository root.
2. Create a **private** GitHub repository (recommended while developing). Do not initialize it with a README if you intend to push the existing files via Git.
3. Upload the contents of the extracted folder, including hidden directories `.github` and `.gitignore`. Make sure the root of the repository contains `desktop.py`, `web.py` and `.github/workflows/windows-build.yml`, not a second nested project folder.

## Push from a terminal (recommended)

Run these from inside the extracted folder. Replace the placeholder with your own repository URL.

```bash
git init
git add .
git commit -m "Initial architecture code agent"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

The first push to main starts the **Test and build Windows desktop** GitHub Actions workflow. If necessary, enable Actions in repository settings, then select **Actions → Test and build Windows desktop → Run workflow**.

After a successful run, open it, scroll to its Artifacts section, download **ArchitectureCodeAgent-Windows-x64**, and extract the executable. Verify the SHA-256 checksum if desired. Double-click on a Windows x64 machine without installing Python.

No DeepSeek API key is required in GitHub Actions. Enter your key only into the running application or use the environment variable on a trusted local machine. Do not commit your API key or generated projects containing confidential data.

GitHub-hosted runners were not used in the preparation environment; the workflow must be run and validated after upload.
