# Filling in application forms (ATS guide)

Field notes from real application forms (incorporating ATS gotchas from `azizu06/job-agent`, MIT
License). Sites change frequently — always read every field back and trust the live page over
these notes. Save new findings in `~/.job-agent/profile/corrections.md`.

## Universal rules (every site)

- **Upload the résumé first**, and only to the real résumé attachment input — never to an
  "Autofill with resume" or "Import your profile" input when a separate résumé input exists
  (autofill can scramble work descriptions or wipe filled fields).
- **Cover letters:** if a form asks for a cover letter and the person has not asked for one, stop
  and prompt them first. Draft only after they agree, and paste/upload only after they approve the
  text.
- **Real input only:** click and type (`browser_fill.py type` uses CDP `Input.insertText`; in MCP
  use `click` + `type_text`, never `fill` for answers ≥ 100 chars). Values set via JavaScript can
  leave Submit dead on Lever or fail validation on Ashby.
- **Clear prefilled fields:** browser autofill can prefill inputs and cause concatenation
  (`a@x.coma@x.com`). Pass `--clear` (or select and overwrite), then read back.
- **Refresh snapshots after page changes:** conditional fields appear after answers, and element
  IDs go stale. Never reload a filled tab.
- **Read back before Next:** never click Next in the same step as filling. Run
  `browser_fill.py read-back` and inspect errors.
- **Dropdowns:** click the exact matching option; never press Enter or Escape inside a dropdown.
- **Years of experience & pay:** use `years_of_experience` from `standing-answers.yaml` (list
  range picks for review) and posted pay midpoint, never below `pay_minimum` and never current pay.
- **Written answers:** draft from real history following [written-answers.md](../resume/written-answers.md),
  run `scripts/job_search/core/writecheck.py check` (and `crossform` across multiple boxes on one
  form), and list every drafted answer for the person to review.

## By ATS / portal

| System | Key gotchas |
|---|---|
| **Greenhouse** | No account needed. `job-boards.greenhouse.io` labels the phone dial-code picker "Country" (not residence). School lists load asynchronously — wait 3–5 s and pick the exact school or leave blank. Scope cover-letter "Enter manually" to `#cover_letter`. File inputs clear their DOM value after upload — verify the displayed filename/size with `upload_guard.py verify`. Invisible reCAPTCHA may appear when the person clicks Submit. |
| **Ashby** | No account needed. Picking a location can rebuild the DOM — take a fresh snapshot. Upload to the real résumé input (`#_systemfield_resume`), not the autofill box. Verify Yes/No buttons visually. |
| **Lever** | No account needed. Pick location from the dropdown list or it clears. Pressing Enter in a dropdown can submit — never press Enter. Use real clicks on radios/checkboxes. |
| **Workday** | One account per employer (person creates/signs in). Append `/apply/applyManually` to the URL. Never press Escape in a dropdown (it can navigate away) or Tab while a dropdown is open. Multiselect prompts need two clicks (open, then option). Check the Review page text after autofill to ensure Projects didn't bleed into the last job's description. Fill the skills box using the focused-Enter exception below. |
| **Phenom** | **Next can record the application early.** Stop after step 1, report total steps, and only proceed with the person's approval. |
| **iCIMS / one-click** | Some "Apply Now" buttons submit immediately using a stored profile. Always treat them as final and leave to the person. |
| **Amazon** | Account needed (person signs in). Click visible Yes/No labels, check pre-saved answers from prior applications, and replace stale résumés. Identity checks stay with the person. |
| **Oracle / TI** | Never upload to "Import your profile" — it wipes already-filled fields. |
| **Google / Apple** | Account needed; they build a profile from the résumé — verify names, dates, degree status, and skills. |

### Workday's skills box (the one Enter exception)

Workday's `"Type to Add Skills"` box only searches when Enter is pressed. `submit_guard.py`
permits **one single-line Enter** there, strictly after a fresh snapshot showing that exact box
focused on a `*.myworkdayjobs.com` URL:

1. Click the skills box (or `Shift+Tab`, then `Tab`) so the cursor is inside it.
2. Take a fresh `snapshot` and confirm the box line shows `focused`.
3. Type one confirmed skill from `standing-answers.yaml` with `--submit-key Enter`
   (or `type_text` with `submitKey: "Enter"`).
4. Take a snapshot and click the exact rendered option (skip if no match).
5. Clear leftover text by clicking a neutral heading and repeat.

## When to stop and hand off (`Needs you: <reason>`)

- Any sign-in, account creation, password, 2FA/SMS/email code, CAPTCHA, identity check,
  signature, consent/arbitration box, SSN, government ID, or date of birth.
- Any form asking you to certify that you personally filled it in, or any employer banning AI help
  on written answers or cover letters (give the person the facts/answers to type themselves).
- Any button that may finalize the application (even a step button labelled "Submit", or "Next" on
  Phenom), and any site that blocks automated access.
