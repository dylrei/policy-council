# Design shorthand

Short directives that select a design project. A person starts a request with a directive; the
request, and everything it adds (use cases, decisions, requirements, tests), pertains to the
design file the directive names and to its paired requirements file.

| Directive         | Design file       |
|-------------------|-------------------|
| "For Methodology" | `dev-template.md` |

## Rules
- This file holds the template's directives. `design/SHORTHAND-LOCAL.md` extends it with a
  project's own directives, in the same table format; the two files are read as one list.
- A directive is an explicit choice of its design file: it makes that file the active design
  project, switching from any other.
- A directive carries over: later requests pertain to the same design file until a different
  directive is given.
- Until a directive (or another explicit choice) is given, no design project is active.
- Add a mapping when a person asks for one: here in the template, and in `SHORTHAND-LOCAL.md` in
  a project that adopts it. Directives are unique across both files, as are the files they name.
