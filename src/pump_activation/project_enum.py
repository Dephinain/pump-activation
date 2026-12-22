from enum import Enum, StrEnum

class StoreStatus(Enum):
    new = 1
    duplicate = 2
    conflict = 3

class Topics(StrEnum):
    front_side_topic = "front-side-request"
    back_side_topic = "back-side-request"