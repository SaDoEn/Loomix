from enum import Enum


class Visibility(str, Enum):
    PUBLIC = "public"
    CIRCLE = "circle"
    PRIVATE = "private"