# Vulture input. These references describe entry points outside the src scan.
from ru.hse.client.Client import Client
from unittest.mock import Mock
from ru.hse.IAuthorizationSource import IAuthorizationSource

Client.get_account_manager  # Public client API; nothing in the project calls it.
IAuthorizationSource.ping  # The abstract interface and its implementation.
retry_count  # Keyword in the ping interface and override signatures.
Mock.return_value  # unittest.mock attribute configured on autospec mocks; vulture cannot see mock reads.
Mock.side_effect  # unittest.mock attribute configured on autospec mocks; vulture cannot see mock reads.
server_for_tests  # Autouse pytest fixture invoked by pytest, never called by name.
