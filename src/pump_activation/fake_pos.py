import asyncio
import logging
from pump_activation.project_enum import ActivationStatus
from pump_activation.store import Store

logger = logging.getLogger(__name__)

DECLINED_ACCOUNT = 9001
REVERSED_ACCOUNT = 9002
SYSTEM_ERROR_ACCOUNT = 9003

DEFAULT_PATH = [ActivationStatus.activated, ActivationStatus.completed]

ACCOUNT_PATHS = {
    REVERSED_ACCOUNT: [ActivationStatus.activated, ActivationStatus.reversed],
    DECLINED_ACCOUNT: [ActivationStatus.activated, ActivationStatus.declined],
    SYSTEM_ERROR_ACCOUNT: [ActivationStatus.activated, ActivationStatus.system_error]
}

class FakePos:
    def __init__(self, step_delay: float = 2.0):
        self.step_delay = step_delay

    async def process(self, transaction_id: str, account_id: int, store: Store) -> None:
        path = ACCOUNT_PATHS.get(account_id, DEFAULT_PATH)
        for status in path:
            await asyncio.sleep(self.step_delay)
            await store.update_status(transaction_id, status)
            logger.info("Transaction %s updated to status %s", transaction_id, status)
        logger.info("Transaction %s processing complete", transaction_id)