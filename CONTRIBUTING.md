# Contributing to Career Resume Template

Thanks for helping. Career Resume Template is intentionally small: Markdown, LaTeX, and agent
instructions. Contributions should keep it that way.

## Good contributions

- **Templates:** career-history sections or résumé variants for other industries (healthcare,
  education, design, research, trades, public sector), or an A4 or two-page variant.
- **Skills:** clearer steps, better checks, or a new workflow (see "Maybe later" in the README).
  Keep skills as portable Markdown and follow the [Agent Skills specification](https://agentskills.io/specification).
- **Compatibility:** corrections or additions to [docs/setup/agent-compatibility.md](docs/setup/agent-compatibility.md).
  **Please link the official documentation** or describe how you tested it.
- **Documentation:** fixes, clarifications, and troubleshooting entries.

## Ground rules

1. **No real personal data.** Use fictional people and organizations and `example.com`
   addresses. Never contribute from your personal career repository. Use a clean fork of the template.
2. **No new mandatory dependencies.** No required runtimes, services, API keys, or paid tools.
   Optional helpers must degrade gracefully. The optional job search uses Google Chrome (and
   optionally Node.js for MCP browser mode); the résumé workflows may not require them.
3. **Agent-agnostic first.** Anything a skill does must also be described in `AGENTS.md`.
   Scripts are conveniences: Python 3.9+, standard library only, and every workflow must also
   work by hand.
4. **The agent never submits an application.** Don't add an option to. Changes to
   `scripts/job_search/browser/submit_guard.py` or `scripts/job_search/browser/browser_fill.py`
   need tests, and any error must still block the action.
5. **Don't overclaim.** Only document compatibility you can source or have tested.

## Checklist before opening a pull request

- [ ] `python3 -m unittest discover -s tests` passes
- [ ] `resume.tex` still builds with `python3 scripts/build_resume.py resume.tex` (state which engine) and stays one page
- [ ] `framework.json`'s shared and review lists match the files you added, moved, or removed
- [ ] If adopters should pull your change, you bumped the version in `framework.json`
- [ ] Skill folders match their `name` field (lowercase letters, digits, hyphens); descriptions ≤ 1024 characters
- [ ] Internal links and image paths resolve
- [ ] If you changed `resume.tex`, you regenerated `examples/resume.example.pdf` and `assets/resume-preview.png`
- [ ] SVGs are self-contained (no external fonts or images) and readable in light and dark mode

## Regenerating the example assets

```sh
python3 scripts/build_resume.py resume.tex --engine latexmk
cp build/resume.pdf examples/resume.example.pdf
pdftoppm -png -r 144 -f 1 -l 1 -singlefile examples/resume.example.pdf assets/resume-preview
```

Without Poppler, any tool that renders page 1 at 144 dpi works. Check that the PDF's title and
author contain only the example name. The root `resume.pdf` is git-ignored in the template.

## Renaming the project

The name "Career Resume Template" (repository slug `career-resume-template`) appears in `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `LICENSE`,
`framework.json` (the upstream URL), the docs, `assets/banner.svg` (as text), and the header comment of `resume.tex`. A
search-and-replace covers all of them.

## Code of conduct

Be kind, assume good intent, and keep discussions focused on making the project useful.
