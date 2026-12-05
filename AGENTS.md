# HireFlow AI project workflow

## Daily project log

At the start of every project chat, read the latest numbered entry under `docs/DD-MM-YYYY/` for the handoff. Use the calendar date in Asia/Kolkata. Create today's folder when recording the first entry of the day.

Record each project conversation, including planning, explanations, corrections and decisions made without code changes. During implementation, write an entry when each significant stage finishes or encounters a blocker. Before answering the user or handing off, check that the dated log covers the work just discussed. Append a follow-up to the current entry when it continues the same stage on the same day.

Use `N-short-topic.md`, starting at 1 each day. Inspect the existing numeric prefixes and use the next available number. Preserve earlier entries and their numbering. If a correction changes an earlier conclusion, add a dated follow-up that identifies what changed.

Write enough for the next contributor to resume:
- The user's request and the decision taken, including why it matters.
- Work completed, with relative links to the relevant implementation or design documents.
- Checks actually run, their outcomes, and any failures or unresolved limitations.
- The next concrete action, if one remains.

Summarize conversation content and diagnostic results in your own words. Keep passwords, tokens, connection strings, personal resume data and raw private transcripts out of Git. When committing project work, include its dated log in the same commit. Link known commit IDs when recording earlier work.
