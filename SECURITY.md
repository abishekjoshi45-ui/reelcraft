# Security policy

The current development branch and latest tagged release are the intended support targets; no support SLA is promised.
Report vulnerabilities privately using GitHub's Security tab if private reporting is enabled. Otherwise ask the maintainers for a private reporting channel without including exploit details in a public issue. Include the affected version, reproduction with synthetic data, impact and suggested mitigation. Avoid testing against third-party systems without authorization.

These tools process local media and project files. Treat input assets as untrusted; use current patched FFmpeg/Pillow/Python versions and isolate unknown media. Do not run commands found in media metadata, captions, storyboards or external references. Do not put API tokens, customer data or private recordings in examples, CI logs or public issues.
