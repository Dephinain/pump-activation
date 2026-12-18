from fastapi import FastAPI, Depends
from pydantic import BaseModel, Field, field_validator
from pump_activation.broker import Broker, BrokerI
from typing import Annotated
from enum import StrEnum

FRONT_SIDE_MIN = 1001
FRONT_SIDE_MAX = 1032
BACK_SIDE_MIN = 2001
BACK_SIDE_MAX = 2032



class Topics(StrEnum):
    front_side_topic = "front-side-request"
    back_side_topic = "back-side-request"

class PumpRequest(BaseModel):
    transaction_id: str
    store_number: int
    terminal_number: int = Field(ge = FRONT_SIDE_MIN, le = BACK_SIDE_MAX)
    account_id: int
    @field_validator("terminal_number")
    @classmethod
    def check_if_front_or_back_terminal(cls, terminal_number: int) -> int:
        get_topic(terminal_number)
        return terminal_number

    
app = FastAPI()

async def get_broker() -> Broker:
    return BrokerI()

def get_topic(terminal_number: int) -> Topics:
    if terminal_number >= FRONT_SIDE_MIN and terminal_number <= FRONT_SIDE_MAX:
        return Topics.front_side_topic
    elif terminal_number >= BACK_SIDE_MIN and terminal_number <= BACK_SIDE_MAX:
        return Topics.back_side_topic
    else: 
        raise ValueError(f"Invalid terminal input: Terminal must be of range {FRONT_SIDE_MIN} - {FRONT_SIDE_MAX} for front terminals. For kiosk terminals, {BACK_SIDE_MIN} - {BACK_SIDE_MAX}.")


@app.post("/pump-activation", status_code=202)
async def activate_pump(mqtt_broker: Annotated[Broker, Depends(get_broker, scope="lifespan")], pump_request: PumpRequest) -> PumpRequest:
    await mqtt_broker.publish(get_topic(pump_request.terminal_number), pump_request)
    return pump_request

