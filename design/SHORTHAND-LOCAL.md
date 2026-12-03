# Local design shorthand

This project's own shorthand directives. They extend the template's directives in
`design/SHORTHAND.md`, follow the same rules, and use the same table format. Agents read both
files as one list.

This file belongs to the project: it's listed as excluded in `TEMPLATE-MANIFEST.md`, so it's
replaced downstream and never exported to the template. Add a project's directives here, not to
`SHORTHAND.md`. A directive, and the design file it names, must be unique across both files, and
every named design file must exist in `design/`; `make design-check` checks this.

For example, a row with the directive "For Billing" and the design file `billing.md` would make
"For Billing" select `design/billing.md`.

| Directive             | Design file            |
|-----------------------|------------------------|
| "For Council"         | `policy-council.md`    |
| "For Learning Agents" | `learning-agents.md`   |
| "For Bootstrap"       | `devroot-bootstrap.md` |
