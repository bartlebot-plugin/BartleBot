---
# One file per user: <BartleBot folder>/_system/users/<Initials>.md. Only this user's Claude writes it.
name: "{Full Name}"
initials: "{Initials}"
email: "{Claude account email}"        # how Claude knows who is signed in
calendar_provider: google               # google | outlook
email_provider: gmail                   # gmail | outlook
calendar_access: connector              # connector | web. web: no calendar connector; Claude reads and writes the calendar in its web page through Claude in Chrome (protocols §11, "Calendar and email on the web")
email_access: connector                 # connector | web. web: no email connector; Claude reads email in its web page through Claude in Chrome
case_file_updates: queue                # queue | routine | direct (morning-run skill, "What the Run May Change"). queue: no case file changes without approval.
                                        # routine: the morning run applies routine additions for cases this user acts for. direct: it writes every update without review,
                                        # email finds included. Calendar entries and tasks are only ever proposed. Only the user sets this.
daily_cases: ""                         # file listing the cases the morning run audits on the calendar and checks in the document system each day, e.g. _system/users/<Initials>-daily-cases.md; empty: none
downloads_folder: ""                    # where this user's browser saves downloads (full path on their computer); the morning run files and deletes what it downloads there
firm_role: none                         # firm-manager | firm-backup | none
away_until: ""                          # YYYY-MM-DD while away; the backup acts until then
run_cadence: manual                     # manual | daily | weekly (day) | morning-run (the morning run ends with the manager run and updates the Decisions page)
email_folders: [Inbox]                  # e.g. [Action, Tomorrow, Next Week, Pending]
email_lookback_days: 7                  # inbox users; folder users are scanned in full
email_repeat_control: log               # log | sent-items
email_scan_folders: []                  # optional: folders for the email scan only; empty means email_folders
inbox_folder: ""                        # team mode: this user's private inbox, full path on their computer (setup, "Private inbox")
license:                                # written by setup when this user types "I accept" (setup, Step 0A); never filled in by Claude on its own
  title: ""                             # the license title, from the plugin's LICENSE.md
  version: ""                           # the license version, from the plugin's LICENSE.md; setup asks again only when it changes
  accepted_on: ""                       # YYYY-MM-DD
  accepted_by: ""                       # the user's name
  email: ""                             # the signed-in email at acceptance
---

# Cases I Follow

Cases not listed here are not followed: still readable, but left out of this user's brief and dashboard.
Roles: manager (one per case), backup (one per case), subscriber.

| Case | Role |
|------|------|
| {Case-Folder} | {manager / backup / subscriber} |

# Coverage

Agreed temporary takeovers (team-mode skill, "Backup and coverage"). Written only after the backup agrees in a live session.

| Case | Covering for | Until | Agreed |
|------|--------------|-------|--------|
