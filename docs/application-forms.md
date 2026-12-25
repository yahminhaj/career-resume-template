# Filling in application forms

What we learned from filling in real forms with an agent, in late 2026. Sites change: read back every
field and trust the page over these notes. Add your own findings to
`~/.job-agent/profile/corrections.md`.

## Any site

- Upload the résumé first. Many sites then fill in the name, email and work history, often wrongly.
- If the form asks for a cover letter, prompt the person and ask whether to write one. Do not draft,
  paste, or upload a letter until they agree and then approve the text.
- Typing into a filled box can add to the old text ("JordanJordan"). Clear the box, type, read back.
- Take a new page snapshot after anything that changes the page. Element ids go stale.
- Don't press Next in the same step as filling. Read the page back first.
- Sticky headers and footers can cover a field. Scroll it to the middle before clicking.
- In dropdowns, click the exact option. Typing "Male" can highlight "Female" first.
- Ranges for years of experience: use the matching line of `years_of_experience`, and list every such
  answer for the person to check.
- Expected pay: the middle of the posted range, never below `pay_minimum`.

## By system

| System | Notes |
|---|---|
| **Greenhouse** | No account needed. Dropdowns: click, type, press Tab, read back, one at a time. School and location lists load slowly. It may email a security code when you submit; the person types it. |
| **Ashby** | No account needed. Picking a location can rebuild the page, so take a new snapshot. Check every Yes/No button in a screenshot. |
| **Lever** | No account needed. Pick the location from the list or it is cleared. |
| **Workday** | One account per company, made by the person. Add `/apply/applyManually` to the job address. Fill in the skills box (steps below). The school search also needs Enter, which the guard blocks there: leave it to the person. Choose Close, never Discard, if it asks about unsaved answers. |
| **Amazon** | Needs an account. Click the visible Yes/No text. Check answers saved from earlier applications, and replace an old saved résumé. Some roles ask for an identity check, which is the person's. |
| **Google, Apple** | Need an account. They build a profile from the résumé: check names, employers, dates, degree status and skills. |

### Workday's skills box

Always fill it in, even when it's optional. Use only `skills` from `standing-answers.yaml`, starting with the
ones the posting names. The box searches when you press Enter, so the guard allows one Enter there, and only
right after a snapshot that shows the cursor in the box:

1. Click the box, press Shift+Tab, then Tab, so the cursor is in it.
2. Take a snapshot. The box should say `focused`.
3. Use `type_text` with one skill and `submitKey: Enter`.
4. Take a snapshot and click the exact match. No match: skip that skill.
5. Clear leftover text by clicking the page heading, then repeat from step 1.

If the guard refuses, the cursor isn't in the box. Do this before leaving the My Experience page.

## When to stop

- A CAPTCHA, a sign-in, a code, a signature or an identity check: record `Needs you: <reason>`.
- A form that asks you to certify that you personally filled it in: don't fill it. Give the person the
  answers. The same goes for employers that ask for no AI help with written answers, including a cover letter.
- A site that refuses automated access: leave it to the person. Don't look for a way around it.
