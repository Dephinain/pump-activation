from pydantic import BaseModel, SecretStr

class TokenRequest(BaseModel):
    grant_type: str
    client_id: str
    client_secret: SecretStr

class TokenResponse(BaseModel):
    access_token: str
    token_type: str 
    expires_in: int

