# Learning Agents and Policy Councils

## Development Roadmap (WIP)

### Version 0.2.0

- Agents like Jefferson are now known as Learning Agents
- Learning Agents have two modes:
  - **Build** - the agent is used to assist the operator with work. In doing the work and keeping a
    full transcript, the Learning Agent is building software that can be reasoned about and
    (potentially) trusted.
  - **Advise** - the agent leverages the experience it has acquired with its operator(s) and
    provides opinions and advice as to how the operator would respond to an issue and reason from
    experience
- Learning Agents have (at least) two repos:
  - **Public** - the "source code" of the agent. It synthesizes values, perspective, expertise and
    can be cloned and used freely. If the "public" repo of a Learning Agent is publicly available to
    clone, it is considered a Community Agent.
  - **Private** - activity transcripts are copied here from all projects the agent does for owner
  - **Private-project** - per-client (per-project) repos to isolate project/client experience from
    other experience
- A **Policy Council** is a repo-specific configuration of agents, which can be any combination of:
  - **Owned Agents** - agents whose original private training data the repo admin has access to
  - **Community Agents** - third-party agents you clone and then train in your domain, creating
    experience you own
  - **Hired Agents** - Community Agents offering decisions based on their methodology and
    (potentially) owner's expertise
  - **Supervised Agents** - Community Agents that come with SLAs and contracts
- Target Outcomes:
  - Design and create public and private repos for `dylrei/jefferson`
  - Continue development of policy-council, but as a Jefferson project, not a project for defining
    Jefferson (except to the extent the work creates experience)
  - Agents operate with awareness of their mode and role in the repo
  - Community Agents add transcripts to their project repo
  - Owned Agents add transcripts to their private repo
  -  Hired and Supervised Agents may configure different repos for different clients / projects
  - To install policy-council in any project repo, simply add a `.policy-coucil.md` file to the
    directory you want the agent to operate on and reference it in `AGENTS.md` or similar. Ask
    Jefferson to help you build your `.policy-council.yaml` configuring your advisors, roles and
    experience storage.
