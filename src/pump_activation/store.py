from typing import Protocol, Any
from pump_activation.project_enum import StoreStatus

class Store(Protocol):
    async def store_response(self, transaction_id: str, request: Any) -> StoreStatus:
        ...
    async def remove_response(self, transaction_id: str):
         ...
    async def get_response(self, transaction_id: str) -> Any:
         ...


class StoreI():
    def __init__(self):
        self.request_list = {}

    async def store_response(self, transaction_id: str, request: Any) -> StoreStatus:
            if transaction_id not in self.request_list:
                self.request_list[transaction_id] = request
                return StoreStatus.new
            else:
                 if request == self.request_list[transaction_id]:
                      return StoreStatus.duplicate
                 else:
                      return StoreStatus.conflict

    async def remove_response(self, transaction_id: str):
         if transaction_id in self.request_list:
              self.request_list.pop(transaction_id)

    async def get_response(self, transaction_id: str):
         if transaction_id in self.request_list:
              return self.request_list[transaction_id]