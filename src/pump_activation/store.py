from typing import Protocol
from pump_activation.project_enum import StoreStatus
from pump_activation.models import PumpRequest

class Store(Protocol):
    async def store_response(self, transaction_id: str, request: PumpRequest) -> StoreStatus:
        ...
    async def remove_response(self, transaction_id: str) -> None:
         ...
    async def get_response(self, transaction_id: str) -> PumpRequest:
         ...


class StoreI():
    def __init__(self):
        self.request_list = {}

    async def store_response(self, transaction_id: str, request: PumpRequest) -> StoreStatus:
            if transaction_id not in self.request_list:
                self.request_list[transaction_id] = request
                return StoreStatus.new
            else:
                 if request == self.request_list[transaction_id]:
                      return StoreStatus.duplicate
                 else:
                      return StoreStatus.conflict

    async def remove_response(self, transaction_id: str) -> None:
         if transaction_id in self.request_list:
              self.request_list.pop(transaction_id)

    async def get_response(self, transaction_id: str) -> PumpRequest:
         if transaction_id in self.request_list:
              return self.request_list[transaction_id]