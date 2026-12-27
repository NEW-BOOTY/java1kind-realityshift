# Troubleshooting

- Python too old: install Python 3.12+ from python.org or your OS vendor's supported package manager; the builder does not install system software.
- Port busy (`Address already in use`): another process is already listening on the dashboard loopback address (default `127.0.0.1:8765`), possibly an earlier REALITYSHIFT server. Since v1.0.1 the error names the host/port and prints an exact alternate-port command, for example `realityshift serve --host 127.0.0.1 --port 8766`. On v1.0.0, use that same alternate-port command as the immediate workaround. To identify the existing listener first: macOS `lsof -nP -iTCP:8765 -sTCP:LISTEN`; Linux `ss -ltnp 'sport = :8765'`. Stop it only if it is yours. The dashboard remains loopback-only; do not work around this by binding a non-loopback host.
- Dashboard run rejected: refresh the page to obtain a new ephemeral token and use a supported fixture/scenario.
- Builder refuses overwrite: rerun with `--force`; modified generated files additionally require `--overwrite-modified`. Back up your changes first.
- Wheel/package checks unavailable: verify `pip` and a packaging frontend; normal app runtime has no third-party dependency.
