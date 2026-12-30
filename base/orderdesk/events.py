from collections import defaultdict
from typing import Callable


class EventBus:
    """Process-wide publish/subscribe. subscribe() returns its own undo."""

    def __init__(self) -> None:
        self._handlers: dict[str, list[Callable]] = defaultdict(list)

    def subscribe(self, topic: str, handler: Callable) -> Callable[[], None]:
        self._handlers[topic].append(handler)
        return lambda: self._handlers[topic].remove(handler)

    def publish(self, topic: str, payload: dict) -> None:
        for handler in list(self._handlers[topic]):
            handler(payload)


bus = EventBus()
