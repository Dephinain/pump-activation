import pytest
from fastapi.testclient import TestClient
from pump_activation.broker import BrokerI
from pump_activation.main import app, get_broker, verify_token, get_fake_pos
from pump_activation.auth_settings import AuthSettings, get_settings
from pump_activation.models import PumpRequest
from pump_activation.fake_pos import FakePos
from pump_activation.store import Store

class FailingBroker(BrokerI):
    def __init__(self):
        super().__init__()
        self.fail_publish = False

    async def publish(self, topic: str, payload: PumpRequest) -> None:
          if self.fail_publish:
              raise Exception("Publish failed")

          await super().publish(topic, payload)

class IdlePos(FakePos):
    async def process(self, transaction_id: str, account_id: int, store: Store) -> None:
        pass

@pytest.fixture
def broker():
    return BrokerI()

@pytest.fixture
def failing_broker():
    return FailingBroker()

@pytest.fixture
def settings():
    return AuthSettings(client_id="test_id", 
        client_secret_hash="52bfd2de0a2e69dff4517518590ac32a46bd76606ec22a258f99584a6e70aca2", #sha256 hash of 'test_secret'
        signing_key= "test_signing_key_this_is_complete_nonsense",
        issuer="pump-activation-api",
        audience="mobile-app-client")

@pytest.fixture
def client(broker):
    app.dependency_overrides[get_broker] = lambda: broker
    app.dependency_overrides[verify_token] = lambda: None
    app.dependency_overrides[get_fake_pos] = lambda: IdlePos()
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture
def auth_client(broker, settings):
    app.dependency_overrides[get_broker] = lambda: broker
    app.dependency_overrides[get_settings] = lambda: settings
    app.dependency_overrides[get_fake_pos] = lambda: IdlePos()
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture
def client_no_raise(failing_broker):
    app.dependency_overrides[get_broker] = lambda: failing_broker
    app.dependency_overrides[verify_token] = lambda: None
    app.dependency_overrides[get_fake_pos] = lambda: IdlePos()
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture
def client_with_no_delay(broker):
    app.dependency_overrides[get_broker] = lambda: broker
    app.dependency_overrides[verify_token] = lambda: None
    app.dependency_overrides[get_fake_pos] = lambda: FakePos(step_delay=0)
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def pump_body():
    return {"transaction_id": "string", "store_number": 0, "terminal_number": 1001, "account_id": 0}

@pytest.fixture
def token_body():
    return {
        "grant_type": "client_credentials",
        "client_id": "test_id",
        "client_secret": "test_secret"
    }