# Client report: plain-language summary

Purpose: a non-technical client or stakeholder understands the state of their product, the business risks, and what to do next, without reading code. The developer can send it as is. Produce it after (or alongside) the technical audit.

## Rules
- No jargon. If a technical word is unavoidable, explain it in half a sentence.
- Translate every issue into **business impact**: money, customers, reputation, legal exposure, time, or growth. Example: say "a stranger could read your customers' emails" instead of "missing authorization check on /api/users".
- No code, no file paths, no secrets. Never include credentials.
- Be calm and factual. No fear-mongering, no false reassurance. Show what is already good.
- Be honest about limits (what was not reviewed; not legal or penetration-test advice).
- Give choices with rough effort and cost framing (small/medium/large; days or weeks) rather than only problems.
- Keep it short: 1-3 pages.

## Layout
```
# Project Health Summary: <project>
Prepared for <client> · <date>

## Overall health: <traffic-light + score>
2-3 sentences: where the project stands in plain words.

## What is working well
3-5 bullets.

## What needs attention
A table: Issue (plain words) · Business risk · Urgency (Before launch / Soon / Later) · Effort (Small/Medium/Large)
Order by urgency.

## Ready for growth?
Plain answer to "what if many more people use this?": how many users it handles comfortably today, what would slow down or fail first, and what is needed for the next level, with rough timing.

## Safety and privacy
Data protection, backups, legal pages, accessibility in plain terms; recommend professional review where relevant.

## Running costs (monthly estimate)
Today and at 10x/100x usage, with assumptions.

## Recommended plan
1. Now (before launch)  2. Next 30-90 days  3. Future phase (ideas and improvements)

## Next steps and decisions needed from you
A short list of choices and approvals.
```

## Translation examples
| Technical | Client wording |
|---|---|
| No DB backups | If the server fails or data is deleted by mistake, customer data and orders could be permanently lost. |
| Missing rate limiting on login | Automated programs can try thousands of passwords against customer accounts. |
| No error tracking | We only learn something is broken when a customer complains. |
| N+1 queries, no indexes | Pages will get noticeably slower as the customer list grows, and may time out at a few thousand users. |
| Single server | If that one machine has trouble, the whole site is offline until it is fixed. |
| No CI/CD | Updates are released by hand, which is slow and makes mistakes more likely. |
| GPL dependency | One component's license may require sharing your source code; needs a decision before launch. |
| Missing alt text and keyboard support | Some visitors, including people using screen readers, cannot use the site; this can also create legal exposure in some countries. |

## Health labels
Green (75+): ready with minor items. Amber (55-74): usable, fix the urgent items before launch or growth. Red (<55): not ready for real users yet. Explain the label in a sentence.
