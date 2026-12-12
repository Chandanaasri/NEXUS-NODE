from nexus.commands import LocalCommandHandler

def test_known_command_is_resolved():
    handler = LocalCommandHandler()
    assert handler.resolve("Turn on light") == (
        "light_on", "The light is ON. (Simulated local action)"
    )

def test_unknown_command_is_not_executed():
    assert LocalCommandHandler().execute("open the door") is None
