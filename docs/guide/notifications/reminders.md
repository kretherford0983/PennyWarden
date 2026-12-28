![Notifications](../img/notifications.png)

The **bell** shows how many reminders are due; click it for **Notifications**. Due reminders also appear on the
Dashboard. The tabs (2.7.0):

- **Due**: shown now, until resolved.
- **Upcoming**: not Due yet, but will be within the months you chose under **My account → Reminders → Show upcoming
  reminders** (1–12). Counted back from the day a reminder is shown: one due 15 December and shown 14 days before
  (1 December), with 2 months chosen, is under Upcoming from 1 October. **Off** (the default) hides this tab, and you
  see a reminder only once it's Due.
- **Scheduled**: further out (Budget Managers, and your own personal reminders). Called *Upcoming* before 2.7.0.
- **Resolved**: done. It opens at reminders resolved in the **last 3 months**; **Resolved in** changes that to the last
  6 or 9 months, this, last or the year before's **Fiscal Year**, or **All**. It always opens at 3 months again.

The tab never changes who can change a reminder: Budget Managers edit organization reminders in Upcoming and Scheduled
alike, and everything is editable until it's Due. **Register Users** see organization reminders in their own Upcoming
window, read-only. **Budget Users and Auditors** see Due organization reminders and Resolved ones (note, what resolved
it, attachments), read-only. Personal reminders are only ever seen by their owner. See also
**Users → Roles and responsibilities**.

**Who it's for** (2.7.0, organization reminders, set by Budget Managers): **Everyone** (the default) or one role —
Budget Managers, Register Users, Budget Users or Auditors. A reminder for one role is Due, in the bell and on the
Dashboard only for people with that role, and they resolve it (Budget Users and Auditors can resolve a reminder only
when it's for their role). It shows *For Register Users* (and so on) next to its title. Budget Managers' **Due** and
**Resolved** tabs have **Show**: *Mine* (for Everyone and Budget Managers, the default), *Assigned to others* — to
change one's details, links or steps — or *All*; Scheduled and Upcoming list every organization reminder, as before.
A repeating reminder keeps its role. Like the other required fields, it can be changed until the reminder is Due.

1. **New reminder** (Budget Managers and Register Users).
2. Enter what, the due date, how many days before to show it, details and an optional link to a Fiscal Year, budget or
   account.
3. Budget Managers can make it for the **whole organization** and make it **repeat** (see *Repeating reminders*
   below).

**Resolve** (with an optional note) clears it; a repeating one then creates the next. A resolved reminder can be
**reopened**.

**Repeating reminders** (organization reminders only). Choose **Repeat → Repeats**, then a **Pattern**:
- **Every N days, weeks, months or years** — e.g. every 3 months. The first one is due on the **Due date**.
- **On a weekday of the month** (2.7.0) — the first, second, third, fourth or **last** of a weekday, every N months.
  Example: *the fourth Friday of every month*, or *the last Monday of every 3 months*.
- **On certain days of the week** (2.7.0) — tick the days, every N weeks. Example: *every Monday and Thursday*, or
  *every 2 weeks on Tuesday*.
- **On the last day of the month** (2.7.0) — always the month's last day (the 28th, 29th, 30th or 31st), every N
  months.

For the three new patterns the date field is called **Starts on**: the first reminder is the first matching date on or
after it. Starting on 1 January for *the fourth Friday*, the first one is due on the fourth Friday of January.

**Ends** (2.7.0): **Never**, **On a date**, or **After a number of times** (counting the first one). *12 times* every
month is a year's worth.

**Weekdays only** (2.7.0): a reminder that would fall on a **Saturday or Sunday** is due the **Friday before** instead.
Only that one moves; the next is back on the pattern. Example: *the last day of every month, weekdays only* — Sunday
31 January is due Friday 29 January, and the next is due Sunday 28 February → Friday 26 February, then Wednesday
31 March as usual. **Show days before** counts from the moved date, so it shows the same number of days ahead. Holidays
aren't taken into account. With *On certain days of the week*, Saturday and Sunday can't be ticked together with
weekdays only.

The reminder says its pattern in words, for example *Repeats on the fourth Friday of every month, weekdays only, 12
times*. The next one is always counted from the series' first date, never from the day a reminder was resolved, so the
dates don't drift.

**Web links** (2.7.0). Two ways to point a reminder at a web page, such as a filing portal or the bank's statements
page:

- **Type the address** in the details, a step or the resolution note. Anything starting with `https://` or `http://`
  becomes a link (punctuation right after it, like a closing bracket or full stop, isn't part of the link).
- **Links (optional)** in the reminder form: **Add link**, then a label (shown as the link text) and the web address.
  Up to 10. Only `https://` and `http://` addresses are accepted.

Links open in a new tab, and hovering over a label shows the full address. Web links are separate from the **Link to**
item (a Fiscal Year, budget or account): a reminder can have both. A repeating reminder's next occurrence gets the same
web links. Personal reminders' links are private, like the rest of the reminder.

**A repeating reminder's budget or Fiscal Year link follows the years** (2.7.0). Each new occurrence links to the
version in the Fiscal Year that contains its due date: the budget that **continues** the linked one (Budgets → Edit →
*Continues*; copied budgets are linked for you), even if it was renumbered or renamed. Examples, for a reminder linked
to *1000 Operations (FY2027)* that repeats every year:

- FY2028 was copied from FY2027: the next occurrence links to *1000 Operations (FY2028)*.
- FY2028 doesn't exist yet: the occurrence keeps the FY2027 budget and says *No Fiscal Year covers … yet*. When FY2028
  is created (copied), the link moves on its own.
- FY2028 exists but no budget in it continues *1000 Operations*: the occurrence keeps the last budget it reached and
  shows a **warning**. Link a FY2028 budget to it (*Continues*) and the reminder follows, or change the reminder's link.

Every move is in the audit log. The reminder you resolved, the first one in a series and one-time reminders keep the
link you chose.

**Changing a reminder that's shown** (2.7.0). Before a reminder is shown, **Edit** changes everything. Once it's shown
(Due) or resolved, its title, due date, show-days-before and repeat stay as they are (resolve it instead, or change
the next one under *Scheduled*), but its **details, its link and its web links** can still be changed: **⋯ → Edit
details and links…**. Use it to note what was missing when you found it — a contact, an instruction, a link. On a
repeating reminder:

- while it's **Due**, what you add is copied to the next occurrence when it's resolved, so it's fixed for every later
  one;
- once it's **resolved**, the next occurrence already exists and **isn't changed**. The dialog says so; update that one
  under *Scheduled* (or *Upcoming*) if it needs the same change.

Who can: the owner of a personal reminder, and Budget Managers for organization reminders. Each change is in the audit
log. The **Dashboard**'s Notifications list has the same **⋯** actions as this page: *Edit details and links…*,
*Add steps… / Edit steps…* and *Resolve…*.

**What resolved it** (optional): when resolving, choose the register **transaction** (search by number, entity,
description or amount) or the **event** that resolved the reminder — the insurance payment, the grant deposit. The
resolved reminder then shows *Resolved by:* with a link that opens it, so a reviewer gets there in one click. Whoever
can resolve the reminder can add, change or remove the link later (**Link what resolved it…** / **Change link…**, for
example when the check is entered a day later); each change is in the audit log. Someone who can't open the
transaction or event sees its name without a link. The next occurrence of a repeating reminder starts without one.

**Attachments** (2.7.0, optional): keep what was done with the reminder — the filed form, a confirmation page, a
receipt. Choose the files in the **Resolve** dialog, or add more later with **⋯ → Add attachment…** on a resolved
reminder. PDF, JPG or PNG, up to 5 MB each. They open from the reminder (📎) for anyone who can see it; a personal
reminder's attachments are yours alone. Whoever can resolve the reminder can add or remove them; a removed one is kept
in the history. They're **not in any report** (reminders aren't financial records), aren't copied to the next
occurrence of a repeating reminder, and stay when a reminder is reopened.

## Steps

Every reminder is also a task: its **objective**, always the last one. A reminder can carry **steps** in front of it
(up to 24) — for example *Prepare the letter*, *Receive approvals*, *Print*, *Mail* before *Send the annual holiday
letter*. Add them under **Steps** in the reminder form. To change their order (say, *D* before *C* once you've done it a
few times), drag a step by its handle **⠿** to its new place — a bar shows where it will land — or use **↑**/**↓**.
A step's **Contact** and **Opens** are both optional. A reminder without steps looks and works as always.

- Mark each step completed (its checkbox) as it is done, in any order; the first open one is marked **Next**, and each
  completed step shows *Marked completed by* who and when. Whoever can resolve the reminder can mark steps completed,
  once it is shown (set **Show days before** to start a long job early).
- Marking the **objective** completed (the reminder's own line, *completes the reminder*) — or **Resolve…** — finishes
  the reminder (you can add a note). Completing the last step doesn't finish it on its own. A repeating reminder's next
  one starts with no task completed.
- Finishing with steps still open needs a note; those steps are shown as *skipped*. Clearing the completion of a step
  (or of the objective) of a resolved reminder reopens it.
- **Contact:** any task, the objective too, can name *an organization or person* (always that entity) or *whoever holds
  a position* (for example City Clerk — the active individuals with that position when the reminder is shown). Both
  fields suggest as you type, matching any part of the text: *john* finds John Doe and Steve Johnson, and *city* finds
  *City Clerk* and *Mayor of the City of …*, each position listed with who holds it (typing a holder's name finds their
  position too), so you don't need to remember exactly how it was entered. Their
  name, email (with **Copy**), phone and mailing address show on the task; click the name to see the whole entity,
  read only — every field of the entity form, with *—* for any that are blank. Typing a position (e.g. *city clerk*) finds the person holding it
  and picks *Whoever is City Clerk*; switch to *This person* to keep that person instead. If nobody active holds the
  position, or the person was inactivated, the task says so: find the contact and edit the task.
- **Opens:** a task can open a report (for example **End of Year Audit**) or a page with one click; a report opens
  with its default options. If you can't open it, the button is greyed out with the reason (for example *The
  Invoices module is turned off.*).
- Once a reminder is shown its own details are locked, but Budget Managers (the owner, for a personal one) can still
  change its steps and every task's contact and link: **⋯ → Edit steps…**.
- **On the Dashboard**, a reminder with steps starts collapsed — just its title, due date and how many steps are done —
  so a long checklist doesn't take over the page. Click **▸** to show its steps (and the **Next** one), **▾** to hide
  them. A reminder without steps is always shown in full; the Notifications page always shows every step.
