# Decisions: Assignment 5

Name:Dhanapoti Roy
Roll:1510
Repository URL:https://github.com/Dhanapoti-Roy/Design-a-safe-tool-for-your-client.git

## My card

Roll 1510
  Client:          faculty_agent
                   An agent used by teachers. It may publish a new notice. It must never delete one. Runs over stdio.
  Constraint:      never_break
                   A caller written for the starter server must keep working after every change you make.
  Token budget:    400 tokens per tool result
  Rate limit:      20 calls per minute (HTTP only)
  Personal notice: IIT-2026-210  (your server must be able to find it)

## Decisions (one page at most)

Write three to five. Each one: the options you considered, your choice, what it costs, and what would make you change it. Tie each to your card.

### 1. Tool list

**Options:**
**Choice:** (list your tools: name, one-line purpose)
**Cost:**
**I would change it if:**

### 2.

### 3.

## Security policy

| Caller | May call | May not call | How it is enforced |
|--------|----------|--------------|--------------------|
| | | | |

What my server does with the club notice IIT-2026-155:

## Change request (from 13 December)

What changed, how old callers keep working, and the test that proves it:

## Audit of `community/`

| Problem | File and line | Version | Why it is dangerous |
|---------|---------------|---------|---------------------|
| | | | |

**Connect it? Yes / No, because:**

## Agent log

| What I asked the agent for | What I checked first | What I checked after |
|----------------------------|----------------------|----------------------|
| | | |
