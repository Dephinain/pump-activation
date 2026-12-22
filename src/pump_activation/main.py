from fastapi import FastAPI, Depends, Form, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field, field_validator
from pump_activation.broker import Broker, BrokerI
from pump_activation.auth import TokenRequest, TokenResponse
from pump_activation.auth_settings import AuthSettings, get_settings
from typing import Annotated
from enum import StrEnum
from datetime import datetime, timezone
import hashlib 
import secrets
import jwt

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
security = HTTPBearer()

async def get_broker() -> Broker:
    return BrokerI()

def get_topic(terminal_number: int) -> Topics:
    if terminal_number >= FRONT_SIDE_MIN and terminal_number <= FRONT_SIDE_MAX:
        return Topics.front_side_topic
    elif terminal_number >= BACK_SIDE_MIN and terminal_number <= BACK_SIDE_MAX:
        return Topics.back_side_topic
    else: 
        raise ValueError(f"Invalid terminal input: Terminal must be of range {FRONT_SIDE_MIN} - {FRONT_SIDE_MAX} for front terminals. For kiosk terminals, {BACK_SIDE_MIN} - {BACK_SIDE_MAX}.")

def create_token(auth_settings: AuthSettings) -> str:
    current_time = datetime.now(timezone.utc)
    claims = {"sub": auth_settings.client_id, "iss": auth_settings.issuer, "aud": auth_settings.audience, "iat": current_time, "exp": current_time + auth_settings.token_lifetime }
    token = jwt.encode(claims, auth_settings.signing_key.get_secret_value(), algorithm="HS256")
    return token

def verify_token(credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)], auth_settings: Annotated[AuthSettings, Depends(get_settings)]):
    try:
        jwt.decode(credentials.credentials, auth_settings.signing_key.get_secret_value(), algorithms=["HS256"], audience=auth_settings.audience, issuer=auth_settings.issuer)
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            headers={"WWW-Authenticate": "Bearer"}
        )




@app.post("/token")
async def get_auth_token(token_request: Annotated[TokenRequest, Form()], auth_settings: Annotated[AuthSettings, Depends(get_settings)]) -> TokenResponse:
    if token_request.grant_type != "client_credentials":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported grant type"
        )
    
    request_secret = hashlib.sha256(token_request.client_secret.get_secret_value().encode()).hexdigest()

    if not secrets.compare_digest(token_request.client_id, auth_settings.client_id):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED
        )

    if not secrets.compare_digest(request_secret, auth_settings.client_secret_hash.get_secret_value()):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED
        )
    access_token = create_token(auth_settings)
    response = TokenResponse(access_token=access_token, token_type="bearer", expires_in=int(auth_settings.token_lifetime.total_seconds()))
    return response
    
    

@app.post("/pump-activation", status_code=202, dependencies=[Depends(verify_token)])
async def activate_pump(mqtt_broker: Annotated[Broker, Depends(get_broker, scope="lifespan")], pump_request: PumpRequest) -> PumpRequest:
    await mqtt_broker.publish(get_topic(pump_request.terminal_number), pump_request)
    return pump_request

