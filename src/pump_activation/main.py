from fastapi import FastAPI
from pydantic import BaseModel, Field, field_validator

FRONT_SIDE_MIN = 1001
FRONT_SIDE_MAX = 1032
BACK_SIDE_MIN = 2001
BACK_SIDE_MAX = 2032

class PumpRequest(BaseModel):
    transaction_id: str
    store_number: int
    terminal_number: int = Field(ge = FRONT_SIDE_MIN, le = BACK_SIDE_MAX)
    account_id: int
    @field_validator("terminal_number")
    @classmethod
    def check_if_front_or_back_terminal(cls, terminal_number: int) -> int:
        if terminal_number >= FRONT_SIDE_MIN and terminal_number <= FRONT_SIDE_MAX:
            print("Put something here for front side kiosks")
        elif terminal_number >= BACK_SIDE_MIN and terminal_number <= BACK_SIDE_MAX:
            print("Put something here for back side kiosks")
        else:
            raise ValueError(f"Invalid terminal input: Terminal must be of range {FRONT_SIDE_MIN} - {FRONT_SIDE_MAX} for front terminals. For kiosk terminals, {BACK_SIDE_MIN} - {BACK_SIDE_MAX}.")
        
        return terminal_number

    


app = FastAPI()

@app.post("/pump-activation")
async def activate_pump(pump_request: PumpRequest):
    return pump_request