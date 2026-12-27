# Security and trust model

The default execution target is a bundled deterministic fixture implemented in-process. The application accepts a finite set of scenario IDs and fixture names; it does not accept shell commands, arbitrary file paths, arbitrary URLs, plugins, or repository code. The server binds to loopback only and requires an ephemeral token on POST. JSON request bodies are capped at 8 KiB; demo input is capped at 4 KiB. HTML reports escape untrusted serialized content.

This is defense-in-depth for a local developer tool, not a sandbox. It does not protect a machine from malicious code because it does not execute such code at all. Do not expose the server over a public network. Git revision execution, third-party plugins, arbitrary targets, and hardened worker isolation are unsupported. No independent security audit was performed.
