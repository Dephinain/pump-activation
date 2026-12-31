from pydantic import SecretStr
from pump_activation.project_enum import ActivationStatus, Topics
from pump_activation.main import create_token
from pump_activation.fake_pos import DECLINED_ACCOUNT, REVERSED_ACCOUNT, SYSTEM_ERROR_ACCOUNT
from datetime import timedelta
import pytest

@pytest.mark.parametrize("terminal_number, expected_topic", [(1001, Topics.front_side_topic), (2001, Topics.back_side_topic)])
def test_pump_authorization_happy_path(client, broker, pump_body, terminal_number, expected_topic):
    pump_body["terminal_number"] = terminal_number
    result = client.post("/pump-activation", json=pump_body)
    assert result.status_code == 202
    assert result.json() == pump_body
    assert len(broker.sent_messages) == 1
    topic, _payload = broker.sent_messages[0]
    assert topic == expected_topic
    

@pytest.mark.parametrize("terminal_number", [123, 1033, 2000, 2033])
def test_pump_authorization_bad_terminal(client, broker, pump_body, terminal_number):
    pump_body["terminal_number"] = terminal_number
    result = client.post("/pump-activation", json=pump_body)
    assert result.status_code == 422
    assert broker.sent_messages == []

def test_pump_authorization_missing_field(client, broker, pump_body):
    pump_body.pop("terminal_number")
    result = client.post("/pump-activation", json=pump_body)
    assert result.status_code == 422
    assert broker.sent_messages == []

def test_pump_authorization_duplicate_request(client, broker, pump_body):
    result = client.post("/pump-activation", json=pump_body)
    result2 = client.post("/pump-activation", json=pump_body)
    assert result.status_code == 202
    assert result2.status_code == 202
    assert result2.json() == result.json()
    assert len(broker.sent_messages) == 1

def test_pump_authorization_same_trans_id_diff_body(client, broker, pump_body):
    client.post("/pump-activation", json=pump_body)
    pump_body["terminal_number"] = 2001
    result = client.post("/pump-activation", json=pump_body)
    assert result.status_code == 409
    assert len(broker.sent_messages) == 1

def test_pump_authorization_no_token(auth_client, broker, pump_body):
    result = auth_client.post("/pump-activation", json=pump_body)
    assert result.status_code == 401
    assert result.headers["WWW-Authenticate"] == "Bearer"
    assert broker.sent_messages == []

def test_pump_authorization_bad_token(auth_client, broker, pump_body):
    token = "bad_token"
    results = auth_client.post("/pump-activation", headers={"Authorization": f"Bearer {token}"}, json=pump_body)
    assert results.status_code == 401
    assert broker.sent_messages == []

def test_pump_authorization_expired_token(auth_client, broker, settings, pump_body):
    expired_settings = settings.model_copy(update={"token_lifetime":timedelta(hours=-1)})
    token = create_token(expired_settings)
    result = auth_client.post("/pump-activation", json=pump_body, headers={"Authorization": f"Bearer {token}"})
    assert result.status_code == 401
    assert broker.sent_messages == []

def test_pump_authorization_invalid_key(auth_client, broker, settings,  pump_body):
    bad_key = SecretStr("bad_key_with_a_ton_of_extra_junk")
    bad_settings = settings.model_copy(update={"signing_key":bad_key})
    token = create_token(bad_settings)
    result = auth_client.post("/pump-activation", headers={"Authorization": f"Bearer {token}"}, json=pump_body)
    assert result.status_code == 401
    assert broker.sent_messages == []

def test_token_valid_credentials(auth_client, token_body):
    result = auth_client.post("/token", data=token_body)
    assert result.status_code == 200
    assert result.json()["token_type"] == "bearer"
    assert result.json()["expires_in"] == 100800

def test_token_bad_grant_type(auth_client, token_body):
    token_body["grant_type"] = "bad_type"
    result = auth_client.post("/token", data=token_body)
    assert result.status_code == 400
    assert result.json()["detail"] == "Unsupported grant type"

@pytest.mark.parametrize("client_id, client_secret", [("test_id", "bad_secret"), ("bad_id", "test_secret")])
def test_token_bad_credentials(auth_client, token_body, client_id, client_secret):
    token_body["client_id"] = client_id
    token_body["client_secret"] = client_secret
    result = auth_client.post("/token", data=token_body)
    assert result.status_code == 401

def test_token_and_pump_authorization_full(auth_client, broker, token_body, pump_body):
    token_result = auth_client.post("/token", data=token_body)
    token = token_result.json()["access_token"] 
    pump_result = auth_client.post("/pump-activation", json=pump_body, headers={"Authorization": f"Bearer {token}"})

    assert pump_result.status_code == 202
    assert pump_result.json() == pump_body
    assert len(broker.sent_messages) == 1
    topic, _payload = broker.sent_messages[0]
    assert topic == Topics.front_side_topic

def test_publish_failure(client_no_raise, failing_broker, pump_body):
    failing_broker.fail_publish = True
    pump_result = client_no_raise.post("/pump-activation", json=pump_body)
    assert pump_result.status_code == 500
    assert failing_broker.sent_messages == []
    failing_broker.fail_publish = False
    pump_result_success = client_no_raise.post("/pump-activation", json=pump_body)
    assert pump_result_success.status_code == 202
    assert pump_result_success.json() == pump_body
    assert len(failing_broker.sent_messages) == 1
    topic, _payload = failing_broker.sent_messages[0]
    assert topic == Topics.front_side_topic

def test_get_pump_transaction_status_happy_path(client, pump_body):
    post_result = client.post("/pump-activation", json=pump_body)
    transaction_id = post_result.json()["transaction_id"]
    get_result = client.get(f"/pump-transaction-status/{transaction_id}")
    assert get_result.status_code == 200
    assert get_result.json()["activation_status"] == ActivationStatus.pre_approved

def test_get_pump_transaction_status_unknown_ID(client):
    get_result = client.get("/pump-transaction-status/unknown_id")
    assert get_result.status_code == 404
    assert get_result.json()["detail"] == "Transaction ID not found. No transaction in flight."

def test_get_pump_transaction_status_unauthorized(auth_client):
    get_result = auth_client.get("/pump-transaction-status/unknown_id")
    assert get_result.status_code == 401
    assert get_result.json()["detail"] == "Not authenticated"

def test_get_pump_transaction_status_publish_failure(client_no_raise, failing_broker, pump_body):
    failing_broker.fail_publish = True
    client_no_raise.post("/pump-activation", json=pump_body)
    get_result = client_no_raise.get(f"/pump-transaction-status/{pump_body["transaction_id"]}")
    assert get_result.status_code == 404
    assert get_result.json()["detail"] == "Transaction ID not found. No transaction in flight."
    failing_broker.fail_publish = False

@pytest.mark.parametrize("account_id, expected_status", [
    (0, ActivationStatus.completed),
    (DECLINED_ACCOUNT, ActivationStatus.declined),
    (REVERSED_ACCOUNT, ActivationStatus.reversed),
    (SYSTEM_ERROR_ACCOUNT, ActivationStatus.system_error),
])
def test_get_pump_transaction_status_no_delay(client_with_no_delay, pump_body, account_id, expected_status):
    pump_body["account_id"] = account_id
    post_result = client_with_no_delay.post("/pump-activation", json=pump_body)
    transaction_id = post_result.json()["transaction_id"]
    get_result = client_with_no_delay.get(f"/pump-transaction-status/{transaction_id}")
    assert get_result.status_code == 200
    assert get_result.json()["activation_status"] == expected_status
