# DevRoot Bootstrapping Process

## Assumptions

- Directories are considered eligible for use as a DevRoot if they are empty, with the exception 
  that they MAY only contain any, all, or none of:
  - `.env`
  - `.env.local`
  - `.DS_Store` and similar
- Directories containing files and folders other than those listed above are not empty and 
  therefore not elibible for use as a DevRoot
- In future iterations, we will provide a mechanism (such as `uvx`) for running 
  `bootstrap_devroot.py` in a target directory, for our first attempt, we'll run that script 
  directly out of the repo we're developing it in
- When values are read from the environment, it is assumed they are being read by a python 
  script using `doetenv` (or similar), not read directly by an agent
- `POLICY_FRAMEWORK_URL` should be obtained from `.env` or `.env.local` (if they exist). If 
  no value is set, default to `https://github.com/dylrei/policy-council`
- `POLICY_FRAMEWORK_BRANCH` should be obtained from `.env` or `.env.local` (if they exist). If 
  no value is set, default to "main"
- `POLICY_AGENT_JEFFERSON_URL` should be obtained from `.env` or `.env.local` (if they exist). If 
  no value is set, default to `https://github.com/dylrei/jefferson`
- Alternate framework repositories are out of scope for now, apart from leaving an obvious 
  mechanism for incorporating them
- Setting up a DevRoot will require (at least) two phases:
   - Bootstrapping Jefferson
   - Using Jefferson to configure the DevRoot
- Where "Jefferson" is used to indicate an agent, it means the instance/copy/version of 
  Jefferson being used to set up the DevRoot
- Where "Primary Agent" is used, it indicates the agent configured as the Primary Agent of the 
  DevRoot being set up. The term "Primary Agent" will be used, even if that Primary Agent is 
  an instance of Jefferson
- DevRoot layout/organization (at minimum, other files & folders may exist):
  - `DEV_ROOT/`:
    - `AGENTS.md`
    - `Makefile`
    - `policy-council.md`
    - `minutes/jefferson/` - target directory for transcripts related to DevRoot setup, before a 
      Primary Agent `private` repo is established
    - `repos/`
      - `community/` - directory used to store local copies of Community Agent public repos
      - `framework/`  - directory used to store local copy of framework repo
      - `primary/`
        - `public/` - directory used to store local copy of Primary Agent public repo
        - `private/` - directory used to store local copy of Primary Agent private repo

## Bootstrapping Jefferson
 - If current directory is a working copy of `policy-council` (as determined by repo name of 
   "policy-council"), ask for the path to the directory that should be established as a DevRoot
 - Verify that the provided directory is eligible to become a DevRoot, return error if not
 - If current directory is not a working copy of `policy-council`, return error saying only use 
   from a `policy-council` working copy is currently supported. We will revisit this path in 
   future work.
 - Assuming an eligible directory is identified, do the following:
   - Make a local copy of framework from `POLICY_FRAMEWORK_URL` (using branch `POLICY_FRAMEWORK_BRANCH`) into 
     `DEV_ROOT/repos/framework`
   - Verify local copy of framework contains, at minimum:
     - `devroot-template/`
       - `Makefile`
       - `AGENTS.md`
       - `policy-council.md`
   - If above files are not found, return a useful error.
   - Make a local "community" copy of jefferson (read-only, no github app), from 
     `POLICY_AGENT_JEFFERSON_URL` into 
     `DEV_ROOT/repos/community/jefferson`
   - Ask the user whether they prefer to use Mistral Vibe or Claude Code for the setup process; 
   - Copy `DEV_ROOT/repos/framework/devroot-template/*` to `DEV_ROOT/`
   - Start a session with Jefferson on the user's preferred platform

## Configuring the DevRoot
 - Finer-grained configuration is guided/assisted by a Community Jefferson. This 
   Jefferson does not have a "private" repo to start, so transcripts of the 
   setup process are stored in `DEV_ROOT/minutes
 - Jefferson assists with the selection and configuration of the Primary Agent. The Primary 
   Agent MAY be an "Owned" instance of Jefferson, or it might be a different agent.
 - User is prompted to open a session in DEV_ROOT using their Primary Agent and given a prompt 
   to run a DevRoot Diagnostic process (needs development)
 - Jefferson's task is done when the diagnostic returns success
 - If the diagnostic returns failure, Jefferson will assist in troubleshooting and fixing the issue
 - Primary Agent env vars should not be named for the agent used as a Primary Agent and 
   should instead follow the naming convention: `POLICY_AGENT_PRIMARY_<type` (e.g. , 
   `POLICY_AGENT_PRIMARY_PUBLIC_URL`)

## Planning / Implementation Notes
 - To the extent that this document conflicts with prior work in the DevRoot project, assume 
   that this document prevails - when it comes time to generate plans or implementation, ask 
   questions about how to resolve differences if intent in unclear or if existing design 
   decisions or requirements need to be rescinded / updated
 - We will be starting with empty repos for the Primary Agent. This is a totally predictable use 
   case and will provide us with opportunities to learn. Don't look ahead and attempt to solve 
   problems 

## Future
 - We will want a process for adding non-primary agents. This will be run by the Primary Agent, 
   after one is successfully established. That need is out of scope, but may be relevant to keep 
   in mind since it will probably require many of the capabilities and features required to 
   establish a Primary Agent