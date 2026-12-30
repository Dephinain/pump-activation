from typing import Protocol
from pump_activation.project_enum import StoreStatus, ActivationStatus
from pump_activation.models import PumpRequest
from dataclasses import dataclass

class Store(Protocol):
    async def store_response(self, transaction_id: str, request: PumpRequest) -> StoreStatus:
        ...
    async def remove_response(self, transaction_id: str) -> None:
         ...
    async def get_response(self, transaction_id: str) -> PumpRequest:
         ...
    async def get_status(self, transaction_id: str) -> ActivationStatus | None:
        ...
    async def update_status(self, transaction_id: str, status: ActivationStatus) -> None:
         ...

class StoreI():
    def __init__(self):
        self.request_list = {}

    async def store_response(self, transaction_id: str, request: PumpRequest) -> StoreStatus:
            store_data = StoreData(transaction_id=transaction_id, request=request, activation_status=ActivationStatus.pre_approved)
            if transaction_id not in self.request_list:
                self.request_list[transaction_id] = store_data
                return StoreStatus.new
            else:
                 if request == self.request_list[transaction_id].request:
                      return StoreStatus.duplicate
                 else:
                      return StoreStatus.conflict

    async def remove_response(self, transaction_id: str) -> None:
         if transaction_id in self.request_list:
              self.request_list.pop(transaction_id)

    async def get_response(self, transaction_id: str) -> PumpRequest:
         if transaction_id in self.request_list:
              return self.request_list[transaction_id].request

    async def get_status(self, transaction_id: str) -> ActivationStatus | None:
         if transaction_id in self.request_list:
              return self.request_list[transaction_id].activation_status
         else:
              return None

    async def update_status(self, transaction_id: str, status: ActivationStatus) -> None:
         if transaction_id in self.request_list:
              self.request_list[transaction_id].activation_status = status


@dataclass
class StoreData:
    transaction_id: str
    request: PumpRequest
    activation_status: ActivationStatus
    