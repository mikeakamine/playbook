# Security and privacy
Access rules, secrets and what agents may read. 11 lessons, strongest first. The core lessons are in [README.md](README.md).

### Check the backend directly when reviewing access controls

**What happened:** Reviewing only the screens can miss what a client role is able to read or write directly at the backend. Access rules can also stay broad after the stored data becomes more sensitive.

**Do this:**
- Check the backend with the actual publishable client role.
- Route sensitive reads through server authorization and return only the fields needed.
- Move and verify legitimate readers and writers before revoking the old grants.

**When it does not apply:** The backing data is deliberately public.

*How sure: seen several times.*

### Allowlist the contents of a public build

**What happened:** Reviews of a checker for private material in a public build found two new gaps in each of three rounds. After switching to an explicit list of allowed names, the first review found no unlisted file or folder that passed, and a fresh public build passed the check.

**Do this:**
- List the files and directories the public artifact is allowed to contain.
- Reject unlisted contents by default.
- Check allowed files for private data when their contents can vary.
- Run the check against the artifact built with the public configuration.

**When it does not apply:** Expected contents are open-ended and there is no trusted manifest to check against.

*How sure: tested against an alternative.*

### Keep untrusted database writes out of agent prompts

**What happened:** When an unattended agent reads database text, the permissions governing who can edit that text become part of the agent's input boundary.

**Do this:**
- Inventory who can write to every source included in an unattended prompt.
- Remove anonymous writes from internal input sources and require authentication, authorization, and input validation for necessary updates.
- Treat retrieved text as untrusted data and revisit permissions when a passive source becomes an agent input.

*How sure: seen once.*

### Restrict what agents can read before screening replies

**What happened:** Reply screening happens after an agent reads its inputs, so it cannot enforce read permissions. A task that requires a snapshot also needs a clear rule for what happens when the snapshot is missing.

**Do this:**
- Allow only the roots required for the task.
- Resolve reads against the supplied snapshot when a snapshot is required.
- Test that an excluded root and a missing snapshot both prevent the read.

*How sure: seen once.*

### Test database permissions as the actual caller

**What happened:** Revoking a PostgreSQL function's permissions from PUBLIC left direct grants in place for application roles. Because the function ran with its owner's privileges, those roles could still write through it. The fix switched the function to invoker privileges and addressed the grants to the actual roles.

**Do this:**
- Inspect default privileges and direct grants for each application role, and explicitly revoke unintended grants.
- Run allow and deny tests using those roles.
- Use invoker privileges when the intended caller already has the required table access.

**When it does not apply:** The invoker recommendation has an exception for functions that deliberately grant a narrowly scoped capability. The caller-role permission tests still apply.

*How sure: seen once.*

### Test production access on the deployed revision

**What happened:** A hosting protection setting covered preview deployments while the production endpoint remained open. The first attempted fix deployed before its environment setting was saved, and production still returned 200 without authorization. After redeployment, missing and incorrect authorization returned 401.

**Do this:**
- Check unauthenticated access on the deployed production routes using requests that cannot change live data even if access is allowed.
- Check which environments the host's protection covers.
- Deploy after saving required settings and verify allowed and denied requests with the same care.

*How sure: seen once.*

### Calibrate secret scanners on realistic non-secret data

**What happened:** A base64 rule treated ordinary links as credentials and went from 5,480 false alarms to 11 after repair. A separate hex rule produced 356 matches, most likely attachment identifiers in links and filenames.

**Do this:**
- Review false positives on a representative corpus and identify their source formats.
- Narrow exceptions to the context that identifies the benign value.
- Rerun all detection rules on the corpus after each fix and keep checks for real matches.

**When it does not apply:** A familiar-looking value would be exempted without evidence about where it came from.

*How sure: seen once.*

### Derive public summaries from controlled fields

**What happened:** Removing the obvious generated text still left a metadata field that could carry the same private prose. A separate publication workflow found private context in generated free-text fields and removed those fields from its outward-facing source.

**Do this:**
- Build the outward-facing payload from constants, validated enums, and derived metadata.
- Treat display labels and metric hints as untrusted free text when the model supplies them.
- Plant sensitive sample text in every input field and assert that none reaches the restricted response.

**When it does not apply:** The recipient is authorized to receive the full prose.

*How sure: seen several times.*

### Require explicit enablement for real side effects

**What happened:** A development server held live send credentials, and its missing authentication secret disabled the old gate. The route began rejecting requests without a configured secret and required a separate setting before it could send real notifications.

**Do this:**
- Reject requests when required authentication configuration is missing.
- Require explicit, environment-specific enablement for live sends or writes.
- Test unset configuration and dry-run mode separately.

*How sure: seen several times.*

### Validate identifiers before printing pasteable shell commands

**What happened:** A diagnostic tool placed malformed identifier text into a pasteable shell command. The fix stopped emitting commands for invalid UUIDs while keeping the diagnostic visible.

**Do this:**
- Validate the identifier against its expected type before command generation.
- Emit commands only for normalized valid identifiers.
- Show an ordinary diagnostic when the input is invalid.

**When it does not apply:** The tool directly invokes a program with structured arguments and never generates shell syntax.

*How sure: seen once.*

### Inspect committed content before declaring a secret exposed

**What happened:** An agent found a tracked file containing a local secret and told the operator to rotate it. Inspection later showed the committed content was a blank template. The earlier check had established only that the file was tracked.

**Do this:**
- Inspect the relevant committed versions and published history for the value.
- Separate local presence from committed or published exposure.
- Report the evidence without repeating the secret.

**When it does not apply:** Exposure has already been independently confirmed.

*How sure: seen once.*
