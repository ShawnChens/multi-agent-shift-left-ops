# Security boundaries

The CLI evaluates supplied data offline. A trusted caller must enforce its decisions, authenticate reviewers and verify approval references. A digest checks consistency. Anyone who can replace both inputs can forge consistency.

Use a constrained client with redirects disabled and a network policy that controls DNS resolution and destinations. The URL check accepts literal lowercase HTTPS hosts and simple paths. It excludes query strings, fragments, ports, percent encoding and many write-like substrings. Substring matching can reject benign names. Audit endpoint semantics independently because even a GET can change state.

The text scanner targets common credential formats, email addresses and grouped phone numbers. It normalizes compatibility characters and strips controls and combining marks. Ambiguous numbers, unfamiliar formats, images and encoded payloads require separate review. Limit input size and inspect the final artifact before release.

Send a minimal synthetic reproduction privately to founder@shawnchen.cc. Exclude sensitive material from reports.
