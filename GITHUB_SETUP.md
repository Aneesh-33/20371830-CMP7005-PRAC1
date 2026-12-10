# Push to GitHub (Task 5)

1. Create a **private** repository on GitHub, e.g. `YOUR_ID-CMP7005-PRAC1`.
2. From this folder:

```powershell
git remote add origin https://github.com/YOUR_GITHUB/YOUR_ID-CMP7005-PRAC1.git
git push -u origin main
```

3. Invite your module marker as collaborator (Settings → Collaborators).
4. Paste the repository URL into the first cell of the notebook.
5. Before final submission, make any personal edits in separate commits with clear messages (see `SUBMISSION_CHECKLIST.md`).

To regenerate notebook outputs after editing analysis code:

```powershell
python scripts/build_notebook.py
```