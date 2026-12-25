from pump_activation.project_enum import Topics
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