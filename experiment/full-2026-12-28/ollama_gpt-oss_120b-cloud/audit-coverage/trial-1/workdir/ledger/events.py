_listeners = []


def subscribe(listener) -> None:
    _listeners.append(listener)


def publish(event: dict) -> None:
    for listener in list(_listeners):
        listener(event)
