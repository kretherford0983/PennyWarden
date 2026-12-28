In **System/About → General → Required documentation**, an Administrator chooses what must be in place before a
Fiscal Year can be approved or closed. The same choices are on the [first start](../getting-started/first-start.md)
screen.

**Budget Approval**
- **Audit Approval Documentation** — an [Approval document](../fiscal-years/fiscal-year-page.md), or the year's
  *No approval document* mark, is needed to [approve a Fiscal Year](../fiscal-years/approve-fiscal-year.md).

**Fiscal Year Closure**
- **Audit Signoff** — an Audit Signoff document is needed to [close the year](../fiscal-years/close-fiscal-year.md).
- **Uncleared Transactions** — every transaction in the year must have cleared the bank before it is closed.

All three are **checked** on a new installation, and checked works as it always has: the missing item stops the
approval or the close.

**Unchecking one** turns it into a **warning**. PennyWarden still tells you what is missing, but lets the approval or the
close go ahead. This is meant for a small organization — often one person on a local install — that has no audit body
producing these documents.

When a year is approved or closed **without** a requirement, PennyWarden records it with the year, together with the
settings at that moment. The Fiscal Year page, the **Close report** and the Audit Log say so, for example:
*"Closed without an Audit Signoff: not required by this organization's settings."* Changing the settings later
doesn't change what was recorded.

**Unchecking Uncleared Transactions asks first.** A warning explains why it should stay checked: it makes sure every
payment and deposit has reached the bank before the year is closed. To go ahead anyway, type **ALLOW UNCLEARED** and
choose **Allow uncleared transactions**. Checking it again needs no confirmation.

**After closing with uncleared transactions,** each of them can still get its **Clear/Post Date** once, with
**Set clear date…** in the [register](../register/change-transaction.md). Nothing else about them can change. Their bank
account can only be [closed](../bank-accounts/close-account.md) once they have cleared.

Every change to these settings is in the Audit Log. Other users see the settings read-only on the General tab.
