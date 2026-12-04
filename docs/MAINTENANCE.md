# Maintaining Awesome Agent Skills

## Local checks

Use Python 3.10+ and Node.js for the JavaScript syntax check. The directory build uses the Python standard library and static HTML, CSS, and JavaScript. No package installation or credentials are needed to build the site.

```sh
python scripts/quality.py metadata
python scripts/build.py
python scripts/check_site.py
node --check site/assets/site.js
python -m http.server 8000 --directory dist
```

Open `http://localhost:8000/`. Serve the site over HTTP while testing, since clipboard access can vary on file URLs. The built site is under `dist/`. Delete this generated directory before building locally after removing or renaming a skill, so stale routes do not appear in local previews. GitHub Actions builds from a clean checkout.

The canonical entries are `catalog/skills/*.json`. `catalog/config.json` supplies taxonomy and deployment URLs. `catalog/metrics.json` contains committed install snapshots for reproducible README generation. Use relative links on the site, since Pages publishes under a repository path.

## Review queue and refreshes

1. Triage issues and use the stated rejection or correction reason when closing a request. Label paid integrations, missing terms, deprecated sources, or prerequisites in the listing note as appropriate.
2. Review catalog entries at a pinned commit. Confirm claims and check upstream documentation for prerequisites or non-portable integrations. If a source moves, update the repository, paths, and any metric records together. Include a new review date when the updated evidence has been checked.
3. Require a code-owner approval and the up-to-date **Validate metadata and site** check before merging contributed changes to `main`. Regenerate the README after rebasing a catalog contribution. A maintainer who authors a new personal listing needs a second maintainer to review it. The owner’s administrative bypass is for routine infrastructure maintenance and recovery.
4. Use the scheduled Check upstream links report to review 404/410 responses and retry rate-limited or redirected evidence before changing a listing. The check verifies pinned evidence and package identity. It does not automatically follow default-branch drift or promote badges.
5. The weekly Pages job refreshes public install observations without committing to the branch. To update the README snapshot, run `python scripts/quality.py refresh --output catalog/metrics.json`, review its diff, then run `python scripts/build.py`. Older valid observations are retained with their original dates. The public leaderboard is checked first and detail requests are capped as a fallback. No paid metrics API is used.

## Publishing and recovery

- Set **Settings → Pages → Source** to **GitHub Actions**. `Publish GitHub Pages` runs on the default branch. Public GitHub-hosted runners and Pages are used within the free public-repository offering.
- Verify the validation, link check, and Pages workflows. Smoke-test the repository Pages URL, responsive filters, a detail page, copy buttons, and the three Issue Forms.
- Review the tag’s exact commit before creating a GitHub release. To roll back a bad deployment, revert the affected commit through a reviewed change and let Pages deploy it. Re-run the deployment if only the workflow had a transient failure.
- Keep action dependencies pinned to reviewed commits. Keep deployment permissions scoped to the deployment job, keep fork workflows read-only, and restrict the `github-pages` environment to `main`.
