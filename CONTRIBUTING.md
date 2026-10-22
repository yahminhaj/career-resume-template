# Contributing to Career Resume Template

Thanks for helping. Career Resume Template is intentionally small: Markdown, LaTeX, and agent
instructions. Contributions should keep it that way.

## Good contributions

- **Templates:** career-history sections or résumé variants for other industries (healthcare,
  education, design, research, trades, public sector), or an A4 or two-page variant.
- **Skills:** clearer steps, better checks, or a new workflow (see the roadmap in the README).
  Keep skills as portable Markdown and follow the [Agent Skills specification](https://agentskills.io/specification).
- **Compatibility:** corrections or additions to [docs/agent-compatibility.md](docs/agent-compatibility.md).
  **Please link the official documentation** or describe how you tested it.
- **Documentation:** fixes, clarifications, and troubleshooting entries.

## Ground rules

1. **No real personal data.** Use fictional people and organizations and `example.com`
   addresses. Never contribute from your personal career repository. Use a clean fork of the template.
2. **No new mandatory dependencies.** No required runtimes, services, API keys, or paid tools.
   Optional helpers must degrade gracefully.
3. **Agent-agnostic first.** Anything a skill does must also be described in `AGENTS.md`.
4. **Don't overclaim.** Only document compatibility you can source or have tested.

## Checklist before opening a pull request

- [ ] `resume.tex` still compiles (state which engine you used) and stays one page
- [ ] Skill folders match their `name` field (lowercase letters, digits, hyphens); descriptions ≤ 1024 characters
- [ ] Internal links and image paths resolve
- [ ] If you changed `resume.tex`, you regenerated `examples/resume.example.pdf` and `assets/resume-preview.png`
- [ ] SVGs are self-contained (no external fonts or images) and readable in light and dark mode

## Regenerating the example assets

```sh
latexmk -pdf resume.tex          # or: tectonic resume.tex
cp resume.pdf examples/resume.example.pdf
pdftoppm -png -r 144 -f 1 -l 1 -singlefile examples/resume.example.pdf assets/resume-preview
```

## Renaming the project

The name "Career Resume Template" (repository slug `career-resume-template`) appears in `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `LICENSE`,
the docs, `assets/banner.svg` (as text), and the header comment of `resume.tex`. A
search-and-replace covers all of them.

## Code of conduct

Be kind, assume good intent, and keep discussions focused on making the project useful.
