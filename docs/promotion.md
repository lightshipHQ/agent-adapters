# Promotion

A package on the default branch has been reviewed. A new platform is added as a pull request.

1. Write the package from `template/` and that platform's public docs.
2. Open a pull request that adds `adapters/<platform>/`. The pull request contains no API tokens, env files, private docs, or real task text.
3. The harness passes on a clean machine: `python harness/verify_adapter.py adapters/<platform>`.
4. A reviewer confirms the class matches the public docs.

The local run can use the new package while that pull request is open. Merge is a review decision.
