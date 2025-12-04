from typing import Dict, List, Any

class MessageBus:
    def __init__(self):
        self._messages: List[Dict[str, Any]] = []

    def broadcast(self, msg: Dict[str, Any]):
        self._messages.append(msg)

    def collect(self) -> List[Dict[str, Any]]:
        msgs = self._messages
        self._messages = []
        return msgs
