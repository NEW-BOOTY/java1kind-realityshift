# Configuration and contract format

`realityshift init` writes a starter `realityshift.json` without overwriting. In this bootstrap the CLI's JSON `--contract` accepts schema `realityshift.contract/v1`, one supported bundled `scenario`, optional `fixture` (`defective` or `corrected`), and optional bounded `input`. The expected assertion remains authoritative in the bundled scenario definition; custom assertion semantics are not supported.
