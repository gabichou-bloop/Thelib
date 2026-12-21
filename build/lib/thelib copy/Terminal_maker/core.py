import ctypes


class Terminal():
    def __init__(self):
        """Core terminal shell"""
        self.title = "Terminal"
        self.prefix = ">"
        self.banner = ""
        self.running = True

        self.commands = {
            "help": lambda: print("Help is not available for this terminal"),
            "quit": self.quit
        }

        self.error_message = "An error occurred."
        self.wcm = "Invalid command entered."
        self.quit_message = "Bye"

    def set_command(self, name, func):
        self.commands[name] = func

    def quit(self):
        self.running = False

    def get_command(self, name):
        if name in self.commands:
            return self.commands[name]
        else:
            return None

    def run_command(self, name, *args):
        command = self.get_command(name)

        if command is not None:
            return command(*args)
        else:
            return None

    def run(self):
        ctypes.windll.kernel32.SetConsoleTitleW(self.title)
        print(self.banner)

        while self.running:
            c = input(self.prefix).split()

            if not c:
                continue

            if c[0] in self.commands:
                try:
                    result = self.run_command(c[0], *c[1:])

                    if result is not None:
                        print(result)

                except Exception as e:
                    print(self.error_message, e)
            else:
                print(self.wcm)

        print(self.quit_message)


def demo():
    terminal = Terminal()

    terminal.title = "TERMINAL MAKER"
    terminal.prefix = ">>> "
    terminal.banner = "Welcome to TERMINAL MAKER!"

    terminal.set_command("echo", lambda *args: " ".join(args))
    terminal.set_command("add", lambda a, b, *_: int(a) + int(b))
    terminal.set_command("hello", lambda *_: "Hello World!")

    terminal.run()


if __name__ == "__main__":
    demo()
