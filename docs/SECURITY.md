# Security

- Static files, no server, no accounts, no forms, no keys.
- Each page allows only scripts whose exact hash is listed, and connections to its own site. The build adds the hashes and fails without them.
- Imported text is treated as untrusted: allowlisted hosts and fields, no markup, size limits. It is never executed and never read as an instruction.
- Logos are checked for scripts, event handlers and outside references before they are copied.
- The build stops on anything that looks like a key, on a CNAME file, and on names that must stay private. Those names are stored as hashes only.
- GitHub Actions are pinned to commits and get the least rights each job needs.
- GitHub Pages cannot send custom headers, so `frame-ancestors` and similar rules are not possible here.
- `package.json` overrides three packages in Astro's SVG tool chain (css-select, css-what, domutils) with patched versions. Remove the overrides once Astro ships them.

Report a problem privately through **Security > Report a vulnerability** if it is enabled, or by the email on the contact page.
