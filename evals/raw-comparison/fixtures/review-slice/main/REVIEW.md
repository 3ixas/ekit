# Reviewing this project

- **Two servers run every job.** In March, 40 members were charged twice. Any charge a job makes must go through `chargeOnce`, with a key that is the same on both servers.
- `Member.legacyRef` is never read here. The insurer's system needs it, so don't suggest removing it.
- Email sent inside a job goes through `outbox.add`, never straight to the provider.
