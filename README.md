# Twin Cities Backgammon Club starter

A first-pass mobile-friendly homepage and a Meetup iCalendar-to-JSON sync. The calendar is **not yet live** until the workflow is tested and Firebase Hosting is connected.

## Setup
1. Create a **new repository** for TCBC and add these files, preserving folders (including `.github/workflows`). Prefer a public repository for no-cost standard GitHub Actions runs.
2. In repository Settings > Actions > General, enable workflow read/write permissions so the scheduled action can commit the updated calendar.
3. Open Actions > Refresh Meetup calendar > Run workflow. Check logs and confirm `public/events.json` contains upcoming events. If Meetup blocks GitHub's runner, the action will fail and preserve existing data.
4. Create a **separate Firebase project** for TCBC. Install Firebase CLI locally and sign in (`npm install -g firebase-tools`, then `firebase login`).
5. In this folder run `firebase use --add` and choose your TCBC project, then `firebase deploy --only hosting` to publish a test site. Firebase's GitHub deployment integration can be configured later with `firebase init hosting:github` for automatic deploys on commits.
6. Test calendar refreshes, especially edited and canceled events, before replacing SociableKIT. Do not switch DNS yet.

## Notes
- The feed currently exposes only a rolling set of upcoming events, not a complete future calendar.
- The iCalendar feed lacks a structured LOCATION field, so the website links to Meetup for full venue details.
- An empty or invalid feed is treated as an error, preserving prior events.
- The GitHub workflow runs hourly but GitHub schedules can be delayed and can be disabled in inactive public repositories.
- The initial homepage is a design foundation, not a complete migration of standings, email signup, and other existing pages.
- The sync fetch is untested against GitHub-hosted network access; verify before relying on it.
