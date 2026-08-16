# AI Agent Layer

Eight modular agents implementing the workflow from the SIP report:

```
Google Form -> Google Drive -> Resume Collection -> Resume Parsing ->
Candidate Database -> Candidate Matching -> Freelancer Assignment ->
Interview Coordination -> Follow-up -> Placement -> Analytics -> Power BI
```

**Every agent here runs deterministic, rule-based "demo" logic** (keyword
matching, workload counting, `difflib` fuzzy matching, date arithmetic) —
**not** a trained ML model or an external AI API call. This is intentional:
it makes the workflow fully runnable and demonstrable offline, while the
`BaseAgent` contract (`agents/base.py`) makes it a drop-in exercise to
swap in a real model later — only `process()` in a given agent file
needs to change.

Every agent run is logged to `AgentExecutionLog` (apps/agents/models.py)
with input, output, and status. Any action that would touch a candidate's
client/freelancer assignment or create a real interview slot is marked
`requires_human_approval=True` and is **not** written to the database
until an Admin or Recruiter approves it from the AI Agent Command Center
(`/agents/`). Routine, reversible actions (CV status bump, notifications)
apply immediately.

See each agent's module docstring for its exact
INPUT -> PROCESSING -> OUTPUT -> DATABASE UPDATE -> HUMAN APPROVAL contract.
