// Version 1 of the support desk's store, including fields from the old importer.
const legacyStore = {
  version: 1,
  workspace: "Fieldwork",
  assignees: [
    { id: "mira", name: "Mira Chen" },
    { id: "jo", name: "Jo Ellis" }
  ],
  issues: [
    {
      id: 104,
      title: "Invite links expire before first use",
      description: "Two new teammates received an expired link within minutes of the original invitation.",
      status: "open",
      assigneeId: "mira",
      updatedAt: "2026-04-22T14:20:00Z",
      source: "mail"
    },
    {
      id: 103,
      title: "Missing invoice for the March renewal",
      description: "The billing page lists the charge but the PDF is missing.",
      status: "open",
      assigneeId: "jo",
      updatedAt: "2026-04-21T16:00:00Z",
      source: "chat"
    },
    {
      id: 102,
      title: "Export drops the last column",
      description: "When a report has more than ten columns, the last one is missing from the CSV.",
      status: "open",
      assigneeId: "mira",
      updatedAt: "2026-04-20T10:00:00Z",
      source: "mail"
    },
    {
      id: 101,
      title: "Correct the team name on receipts",
      description: "Billing has confirmed the revised name now appears on all receipts.",
      status: "closed",
      assigneeId: "mira",
      updatedAt: "2026-04-17T15:45:00Z",
      source: "chat"
    }
  ]
};

if (typeof module !== "undefined") module.exports = legacyStore;
