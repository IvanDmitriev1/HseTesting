# Vulture input. These references describe entry points outside the src scan.
from ru.hse.client.Client import Client
from ru.hse.IAuthorizationSource import IAuthorizationSource

Client.get_account_manager  # Public accessor reserved for tests.
IAuthorizationSource.ping  # The abstract interface and its implementation.
retry_count  # Keyword in the ping interface and override signatures.
