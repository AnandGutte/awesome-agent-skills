# How the directory is curated

The directory starts with publisher-maintained packages and established community skills, then includes focused skills that solve a clear task in an underrepresented category. The same evidence and ranking rules apply to directory maintainers. Each entry is an editorial description with links to its publisher, manifest, and license evidence.

## Research behind the design

| Source | What it offers | How we applied the research |
| --- | --- | --- |
| [VoltAgent Awesome Agent Skills](https://github.com/VoltAgent/awesome-agent-skills) | Broad discovery across official teams, platforms, and the community. | Keep the scope cross-agent and use direct, per-skill source links. |
| [Agent Skill Index by heilcheng](https://github.com/heilcheng/awesome-agent-skills) | An introductory guide, categorized links, and a community browsing site. | Use familiar category language and present the submission entry point prominently. |
| [thirtysix Awesome Agent Skills](https://github.com/thirtysix/awesome-agent-skills) | Security-focused inspection guidance and published scanner results. | Highlight permission and dependency review. Require attributable evidence for claims about security or runtime behavior. |
| [skills.sh](https://www.skills.sh/docs) | Search, install tooling, first-party collections, popularity telemetry, and partner audits. | Cite the individual skill’s public installs, show the observation date, and keep popularity independent from inclusion, review, licensing, and agent support. |
| [Agent Skills specification](https://agentskills.io/specification) | Defines `SKILL.md`, required metadata, and optional companion resources. | Require a real upstream package, preserve the manifest name, and review portability separately from agent-specific dependencies. |

## Evidence and ranking

- A metadata review checks a pinned upstream commit, actual `SKILL.md`, author or publisher attribution, license disclosure, and recorded support evidence. If upstream and package names differ, use the manifest name in the installer selector. Some upstream repository structures are historical or agent-specific.
- The product publisher or an upstream project can publish an official skill. Original independent projects and community submissions are welcome under the same rules. A package hosted by a first-party organization may still be community-authored.
- Installation test evidence names an agent and version. A package’s placement by the Skills CLI alone does not establish that the agent can discover or run it. Evidence from a publisher is labeled as such.
- The Popular view orders this catalog’s measured skills by individual skills.sh all-time installs. Ties use the title and stable ID. When the public skill page only displays a rounded value, the directory keeps the displayed precision. Empty metrics are omitted. This ranking uses neither repository stars nor payment.
- GitHub stars describe a repository and cannot be assigned to individual skills. The directory does not display a repository-star leaderboard. Recently Added uses the directory inclusion date, independent of upstream launch dates. Entries from the same date are ordered by title.
- Custom terms and unpublished license information are visible. Directory links and original summaries do not give permission to copy or execute third-party material outside its upstream terms.
- Historical OpenAI listings carry a legacy marker, with the newer [OpenAI Plugins repository](https://github.com/openai/plugins) called out for current examples. Context7 and Playwright listings point to concrete `SKILL.md` packages.

The directory accepts pinned GitHub-hosted packages for its initial release. Dates reflect spot checks or snapshots and can age as upstream projects change. Report changes through the [correction form](https://github.com/AnandGutte/awesome-agent-skills/issues/new?template=correction.yml).
