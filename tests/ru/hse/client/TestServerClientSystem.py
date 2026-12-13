import contextlib
import os
import time
import shutil
import socket
import pytest

# Starts the bundled local test server jar only.
from subprocess import Popen, PIPE, TimeoutExpired  # nosec B404
from pathlib import Path
from random import randint

from ru.hse.client.Client import Client


def _wait_port(host: str, port: int, timeout_s: float = 10.0) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=0.3):
                return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError(f"Server did not start on {host}:{port} within {timeout_s}s")


class TestServerClientSystem:
    @pytest.fixture(scope="module", autouse=True)
    def server_for_tests(self):
        server_url = os.getenv("SERVER_URL")
        if server_url:
            yield "external-server"
            return

        project_root = Path(__file__).resolve().parents[4]
        server_dir = project_root / "server"
        jar_path = server_dir / "HomeTask04Java.jar"

        java = shutil.which("java")
        if java is None:
            pytest.fail("java executable not found on PATH")

        # Fixed argument list for the bundled server jar; no untrusted input.
        process = Popen(  # nosec B603
            [java, "-jar", jar_path.name],
            cwd=str(server_dir),
            stdin=PIPE,
            stdout=PIPE,
            stderr=PIPE,
            text=True,
        )

        _wait_port("127.0.0.1", 7000, timeout_s=12)

        yield "local-server"

        with contextlib.suppress(OSError, ValueError):
            if process.stdin:
                process.stdin.write("stop\n")
                process.stdin.flush()

        try:
            process.wait(timeout=5)
        except TimeoutExpired:
            try:
                process.terminate()
                process.wait(timeout=3)
            except (OSError, TimeoutExpired):
                with contextlib.suppress(OSError):
                    process.kill()

    def setup_method(self):
        self.client = Client(os.getenv("SERVER_URL", "http://localhost:7000"), None)

    def test_client_register_success(self):
        # arrange
        # Only makes test logins unique; not used for security.
        rand_value = randint(0, 2000)  # nosec B311
        login = f"loginRegisterCorrect_{rand_value}"

        # act
        account = self.client.register(login, "somePassword")

        # assert
        assert account is not None
        assert account.active_session

        self.client.logout(account)

    def test_client_login_success(self):
        # arrange
        # Only makes test logins unique; not used for security.
        rand_value = randint(0, 2000)  # nosec B311
        login = f"loginCorrectForRelogin_{rand_value}"
        account = self.client.register(login, "somePassword")
        self.client.logout(account)

        # act
        account = self.client.login(login, "somePassword")

        # assert
        assert account is not None
        assert account.active_session

        self.client.logout(account)
