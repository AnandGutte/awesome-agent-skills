# Contributing

[Submit Your Skill](https://github.com/AnandGutte/awesome-agent-skills/issues/new?template=submit-skill.yml) · [Suggest a correction](https://github.com/AnandGutte/awesome-agent-skills/issues/new?template=correction.yml) · [Request removal](https://github.com/AnandGutte/awesome-agent-skills/issues/new?template=removal.yml)

Anyone may submit a skill, including individual developers, maintainers, and organizations. Submissions are free. Authors who work on this directory follow the same review and ranking criteria.

## What qualifies

- A public, useful Agent Skill with a real `SKILL.md` and enough instructions or documentation to understand the task it helps accomplish. Provide a link to the original package, ideally pinned to a commit.
- A clear author or publisher, a concise original description, and enough information to locate the skill and install it or follow the upstream setup instructions.
- License evidence at the skill, package, or repository level. If no license is published, disclose that explicitly. A public installation guide and a traceable first-party source can qualify for a source-only listing. Custom terms are labeled and linked. Source-only listings that explicitly declare `UNLICENSED` use “Proprietary (UNLICENSED)” and link to that declaration; listing does not grant redistribution rights.
- Documentation for any compatibility claim. Include agent versions, scope, prerequisites, service or API requirements, and links to reproducible evidence where available.
- A useful scope and distinct upstream identity. Prefer the original package over mirrors or forks with superficial changes. A plugin or MCP repository can qualify through an actual packaged skill.
- Safe purpose and disclosed side effects, including credentials, tool permissions, service charges, or scripts. Opaque downloads, undisclosed data transfers, malicious instructions, exploit workflows, and misleading claims are grounds for removal or rejection.

## Your first pull request

[Create your fork](https://github.com/AnandGutte/awesome-agent-skills/fork) and clone it. Start a branch from the latest main. You can fix a broken source, clarify a permission or add a missing skill. Please explain the change and link evidence. No star, payment or promotion is required.

For a new entry, copy [the example](catalog/example.json) into catalog/skills/ with a unique lowercase filename. Open the upstream SKILL.md on GitHub and press Y to pin it. Copy the 40-character revision and file path into your JSON. Use the name from the manifest and the current listing date. Include setup costs and any data sent off-device. A [real example](catalog/skills/bulkpublish-schedule-post.json) shows how to link an installation guide.

Run the checks below with Python 3.10 or later. Commit the catalog file and generated README on your branch, push it, then [open a pull request](https://github.com/AnandGutte/awesome-agent-skills/compare) using “compare across forks”. Link any existing issue with “Closes #123”, replacing 123 with its number. If you want help, use the issue form instead.

## Submit through an issue

Open the submission form and provide the `SKILL.md` permalink, a description, and whatever evidence you have. An optional field can be left blank. A maintainer will check the source and help prepare the listing. A pending proposal stays in its issue or pull request until a maintainer accepts it.

## Submit through a pull request

1. Fork the repository and add one JSON file under `catalog/skills/`. Copy `catalog/example.json` and use a short, descriptive filename. The filename becomes the public URL. Use a stable suffix for a distinct skill with a similar name.
2. Fill the reviewed commit SHA, relative `SKILL.md` path, and original summary. Use `community-submitted` when review is pending. Add agent or benchmark evidence only when you can cite it.
3. Run the commands below. Commit the JSON and regenerated `README.md`. Generated site files are deployed by GitHub Actions.
4. Open a PR with the source and license evidence. Link a related issue if you have one.

```sh
python scripts/build.py --no-site
python scripts/quality.py metadata
python scripts/quality.py links --ids your-skill-id
```

Use `repo` when the Skills CLI discovers the named skill from the repository. Use `folder` for a specific, commit-pinned skill folder and `upstream` when installation requires documented commands or native plugin setup. Commands are built from validated fields. The catalog accepts GitHub upstream evidence in this version.

## Review and verification

Maintainers inspect the upstream manifest, attribution, license scope, installation guide, duplicate risk, and relevant scripts or permissions. Each contribution requires review before merge. Automated checks cover structure and reachability. They execute no submitted skill packages.

| Label | Evidence |
| --- | --- |
| Community submitted | Accepted listing with provenance available and metadata review pending in whole or in part. |
| Metadata verified | Source, manifest identity, attribution, license disclosure, and any documented claims were checked on the stated date. Entries without published terms use “No license found.” |
| Installation tested | Linked evidence records a specific agent, version, date, and whether the publisher or an independent tester ran it. Applies only to the tested agent and revision. |
| Benchmark available | A linked evaluation states its scope and provenance. This label does not imply a passing result or independent replication. |

“Upstream documented” links to publisher documentation. “Skills CLI targets” records where the installer can place the skill package. Runtime behavior can depend on APIs, shell tools, hooks, and permissions. An “Official” badge identifies the publisher’s relationship to the tool described by the skill. Directory adoption or publisher affiliation is not inferred from this badge.

When a submission is declined, the maintainer posts a concrete reason when safe to do so. Typical outcomes are an invalid skill or a broken source, a duplicate, unclear rights, insufficient documentation, unsupported compatibility, quality concerns, scope mismatch, or security concerns. Corrections and new evidence can be submitted after closure. Reports containing credentials or sensitive security details belong in the private reporting channel.
