# Contributing

Describe the failure, the trust boundary and the expected decision. Add a synthetic counterexample that fails before the fix and a nearby valid case that must continue to pass. Keep the runtime dependency-free.

Run `python3 -B -m unittest discover -v` from the repository root with Python 3.12. Include the result, any compatibility changes and remaining limitations. Request review from someone independent of the change. Follow [SECURITY.md](SECURITY.md) for sensitive issues.
