from typing import Any, Protocol

class Broker(Protocol):

   async def publish(self, topic: str, payload: Any) -> None:
      ...

class BrokerI():
   def __init__(self):
      self.sent_messages = []

   async def publish(self, topic: str, payload: Any) -> None:
      self.sent_messages.append((topic, payload))