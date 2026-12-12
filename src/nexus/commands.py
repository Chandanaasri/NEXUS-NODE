"""Local command registry. Actions are simulated until a hardware driver is added."""
class LocalCommandHandler:
    COMMANDS = {
        "turn on light": ("light_on", "The light is ON. (Simulated local action)"),
        "switch on light": ("light_on", "The light is ON. (Simulated local action)"),
        "turn off light": ("light_off", "The light is OFF. (Simulated local action)"),
        "switch off light": ("light_off", "The light is OFF. (Simulated local action)"),
        "turn on fan": ("fan_on", "The fan is ON. (Simulated local action)"),
        "turn off fan": ("fan_off", "The fan is OFF. (Simulated local action)"),
    }

    @staticmethod
    def normalize(command):
        return " ".join(command.lower().strip().replace(".", "").split())

    def resolve(self, command):
        return self.COMMANDS.get(self.normalize(command))

    def execute(self, command):
        result = self.resolve(command)
        if result:
            action_name, response = result
            print(f"[LOCAL ACTION] {action_name}")
            return action_name, response
        return None
