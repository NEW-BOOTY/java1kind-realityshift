# Copyright © 2026 Devin B. Royal. All Rights Reserved.
import io, socket, unittest
from contextlib import redirect_stderr, redirect_stdout
from realityshift.cli import main

class CliTests(unittest.TestCase):
    def test_self_test(self): self.assertEqual(main(["self-test"]),0)
    def test_serve_occupied_port_error_is_actionable(self):
        sock=socket.socket()
        try:
            sock.bind(("127.0.0.1",0)); sock.listen(1)
            port=sock.getsockname()[1]
            err=io.StringIO()
            with redirect_stderr(err):
                rc=main(["serve","--host","127.0.0.1","--port",str(port)])
            self.assertEqual(rc,2)
            msg=err.getvalue()
            self.assertIn(f"127.0.0.1:{port} is already in use",msg)
            self.assertIn("Another process is already listening",msg)
            self.assertIn(f"realityshift serve --host 127.0.0.1 --port {port+1}",msg)
            self.assertIn("loopback-only",msg)
        finally:
            sock.close()
    def test_invalid_mode(self):
        with self.assertRaises(SystemExit): main(["challenge","arbitrary"])
# Copyright © 2026 Devin B. Royal. All Rights Reserved.
