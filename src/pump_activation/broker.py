from typing import Protocol
from pump_activation.models import PumpRequest

class Broker(Protocol):

   async def publish(self, topic: str, payload: PumpRequest) -> None:
      ...

class BrokerI():
   def __init__(self):
      self.sent_messages = []

   async def publish(self, topic: str, payload: PumpRequest) -> None:
      self.sent_messages.append((topic, payload))