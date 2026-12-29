# Deployment

GitHub Pages, source **GitHub Actions**, in this repository only. A push to `main` runs all tests, publishes and then checks the live site. `version.json` shows the commit that is online, and the live check waits for it, so a push alone is never taken for a release.

**Restore.** Actions > Test and publish > Run workflow, and enter the older commit in `ref`. To make it permanent, `git revert` the faulty commit.

**Address.** The account's user site has its own domain, so GitHub serves this project at `https://sahillab.com/sahil-labs/`. Do not add a CNAME file or change that domain here. If the account's domain changes, update `SITE` in `astro.config.mjs` and the address in the two workflows.
