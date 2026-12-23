import contextvars
import logging

trace_id = contextvars.ContextVar('trace_id', default="-")
transaction_id = contextvars.ContextVar('transaction_id', default="-")

class ContextFilter(logging.Filter):
    def filter(self, record):
        record.trace_id = trace_id.get()
        record.transaction_id = transaction_id.get()
        return True

def configure_logging():
    request_filter = ContextFilter()
    stream_handler = logging.StreamHandler()
    stream_handler.addFilter(request_filter)
    logging.basicConfig(format="%(asctime)s %(levelname)s %(name)s %(trace_id)s %(transaction_id)s %(message)s", level=logging.INFO, handlers=[stream_handler])