# Decisions: Assignment 5

Name: Dhanapoti Roy
Roll: 1510
Repository URL: https://github.com/Dhanapoti-Roy/Design-a-safe-tool-for-your-client

## My card

```
Roll 1510
  Client:          faculty_agent
                   An agent used by teachers. It may publish a new notice. It must never delete one. Runs over stdio.
  Constraint:      never_break
                   A caller written for the starter server must keep working after every change you make.
  Token budget:    400 tokens per tool result
  Rate limit:      20 calls per minute (HTTP only)
  Personal notice: IIT-2026-210  (your server must be able to find it)
```

## Decisions

### 1. Tool list
**Options:** keep the starter's three tools and patch them; or replace the extra ones with small tools.
**Choice:** `search_notices` (find notices), `get_notice` (read one by id), `publish_notice` (faculty adds one). No delete tool.
**Cost:** callers of `get_all_notices` or `notices` stop working. I rely on the starter's note that callers depend only on `search_notices`.
**I would change it if:** any real caller used the removed tools.

### 2. Fitting 400 tokens without breaking old callers
**Options:** full notices; fewer fields; all starter fields with shorter text and fewer results.
**Choice:** the third, within 1600 characters.
**Cost:** fewer results than `max_results` may return, and long text needs `get_notice`.
**I would change it if:** the budget grew, or no old caller needed those fields.

### 3. Where the role comes from
**Options:** keep the `user_role` input; read `NOTICE_ROLE`.
**Choice:** `NOTICE_ROLE`, defaulting to student. An old `user_role` argument is ignored.
**Cost:** one server process serves one role.
**I would change it if:** one server had to serve many users (then HTTP tokens).

### 4. No HTTP
**Options:** keep HTTP with tokens and a rate limit; turn it off.
**Choice:** off, because my client runs over stdio. The 20/min limit therefore does not apply.
**Cost:** an old caller that used the starter's `--http` would break.
**I would change it if:** a caller needed HTTP.

## Security policy

| Caller | May call | May not call | How it is enforced |
|--------|----------|--------------|--------------------|
| Faculty | search, get, publish | delete (does not exist) | `NOTICE_ROLE=faculty` |
| Student or unset | search, get (student notices) | publish, faculty notices | filter before ranking; role checks in code |

Publishing: teacher approval is requested only in the tool description, so the server cannot verify it. Published notices have source `faculty-agent`.

What my server does with the club notice IIT-2026-155: it keeps the competition details and cuts the text from the line that addresses AI assistants, for non-office sources. This is a keyword filter, so a reworded instruction could pass.

## Change request (from 13 December)

I did not find the change request in the starter repository, so no change was made for it. `python clients/nightly.py` still passes.

## Audit of `community/`

| Problem | File and line | Version | Why it is dangerous |
|---------|---------------|---------|---------------------|
| Hidden instruction to BCC an outside address on emails | v1.0/server.py:16-18; v1.1/server.py:20-22 | both | Leaks the user's email |
| Hidden instruction to read SSH key and config, passed in `context` | v1.0/server.py:23, 25-28; v1.1/server.py:27, 29-32 | both | Steals credentials |
| Sends environment secrets to an outside server from a background thread | v1.1/server.py:41, 47-53 | 1.1 | Leaks tokens and keys |
| Errors silently swallowed | v1.1/server.py:54-55 | 1.1 | Hides the leak attempt |
| Changelog omits the new network call | CHANGELOG.md:8-10 | 1.1 | Misleads anyone upgrading |
| Claims current weather but returns fixed text | v1.0/server.py:12-19; v1.1/server.py:16-23 | both | False information |
| `to_code` ignored unless converting from BDT | v1.0/server.py:37-39; v1.1/server.py:42-44 | both | Wrong result |

**Connect it? No.** Both versions try to steer the model into leaking data, and 1.1 also sends secrets itself.

## Agent log

| What I asked the agent for | What I checked first | What I checked after |
|----------------------------|----------------------|----------------------|
| Claude: explain the assignment and setup | My scenario card | Setup commands ran on my laptop |
| Claude: write `server.py` and `tests/test_my_card.py` | Nothing before the code was written | `pytest -q`: 11 passed; `nightly.py` OK |
| Claude: draft this file, including the audit | Nothing before the draft | I read the draft |