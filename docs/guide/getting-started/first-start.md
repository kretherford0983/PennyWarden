A new installation opens the **Initialization Wizard**: a few short steps, one topic each, so every choice gets a
moment's thought. **Nothing is saved until you choose Initialize** on the last step — **Back** and **Change** let you
fix anything first, and closing the page before then leaves nothing behind. Each step has **Help with this step**,
which opens the matching page of this guide. The **☾ Dark** / **☀ Light** button at the top switches the screens between
light (the default) and dark; your choice becomes the Administrator's theme, which can be changed any time with the same
button in the app's header.

<a id="welcome"></a>
**1. Welcome.** Choose **Next** to set up a new organization. Moving an existing installation? Choose **Restore from a
backup instead** (see [Restoring a backup](../backup-and-restore/restore.md)).

![The Welcome step](../img/setup-welcome.png)

<a id="administrator"></a>
**2. Administrator account.** The first Administrator's first and last name, username, email address and password.
The password rules are listed beside the fields and tick off as you type (see [Signing in](sign-in.md)).

The step says who this account is, which depends on how PennyWarden was installed:
- **On your own computer** (Windows, Mac, or Linux started from the folder), the first user holds **every role**, so
  one person can run the organization's books.
- **On a server**, the first user is the **Administrator only**: they manage users and settings and never see
  financial data. Add the financial users under [Users](../users/manage-users.md) afterwards.

See [Who does what](who-does-what.md).

![The Administrator account step](../img/setup-administrator.png)

<a id="organization"></a>
**3. Organization details.** The organization's **name** is required. The address, phone, email and **EIN** (9 digits,
such as 12-3456789) appear on letters, invoices and reports; leave any of them empty if you don't have them yet. A
**logo** (PNG or JPEG, at most 2 MB) is optional: it's used on letters, envelopes, invoices and reports, and the other
versions (a small mark, logos for dark backgrounds) can be added later. All of this can be changed later under
**System/About → General** (see [Organization logos](../system-about/organization-logos.md)).

![The Organization details step, with a logo chosen](../img/setup-organization.png)

<a id="required-documentation"></a>
**4. Required documentation.** What must be in place before a Fiscal Year can be approved or closed: an approval
document, an Audit Signoff, and every transaction cleared. **Leave all three checked** unless your organization has no
audit body that produces these documents; unchecked, each becomes a warning. Unchecking **Uncleared Transactions**
asks you to type **ALLOW UNCLEARED** first. See [Required documentation](../system-about/required-documentation.md).

![The Required documentation step](../img/setup-required-documentation.png)

![The confirmation asked before Uncleared Transactions is unchecked](../img/setup-allow-uncleared.png)

<a id="modules"></a>
**5. Optional modules.** Tick only what your organization uses: **Events & Fundraisers**, **Payments** (check
printing), **Donations** (receipt letters) and **Invoices**. Each can be turned on or off later; turning one off hides
it and keeps what was set up. See [Optional modules](../system-about/optional-modules.md).

![The Optional modules step](../img/setup-modules.png)

<a id="backups"></a>
**6. Backups.** How many days without a backup before PennyWarden reminds Administrators (7 unless you change it;
0 turns the reminder off, which isn't recommended). Making backups and scheduling them comes after setup, under
**System/About → Backups** (see [Backups](../backup-and-restore/backups.md)).

![The Backups step](../img/setup-backups.png)

<a id="review"></a>
**7. Review and initialize.** Every choice in one list, each with **Change** to go back to its step. Choose
**Initialize**: the organization, the Administrator and all the choices are saved together, and you are signed in.
If something can't be saved (an EIN that isn't 9 digits, say), nothing is saved and the wizard returns to that step.

![The Review step](../img/setup-review.png)

**Then:**
1. **On a server**, set up two-step verification with an authenticator app, and save the recovery codes.
2. Choose your three **security questions** — they let you reset a forgotten password.
3. The dashboard opens. Next, the Administrator creates the other users under [Users](../users/manage-users.md) and
   sets up backups ([Backup and restore](../backup-and-restore/backups.md)).
