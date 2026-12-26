class Router:
    def __init__(self):
        self._handlers = {}

    def on(self, kind, handler):
        self._handlers[kind] = handler

    def route(self, message):
        handler = self._handlers.get(message.get("type"))
        return handler(message) if handler else None
