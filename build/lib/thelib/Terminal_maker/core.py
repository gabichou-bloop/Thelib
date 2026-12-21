import ctypes
import shlex


class Terminal():
    def __init__(self):
        """Core terminal shell"""
        self.title = "Terminal"
        self.prefix = ">"
        self.banner = "=============================================================================================" \
            "\nBase Terminal"
        self.running = True
        self.help_m = {"help": "Show this help message.",
                       "quit": "Quit the terminal."}
        self.commands = {
            "help": lambda *_: print("\n".join(f"Command: {k}" + (", Info : Not Aviable" if k not in self.help_m else f", Info : {self.help_m[k]}") for k in self.commands)),
            "quit": self.quit
        }

        self.error_message = "An error occurred."
        self.wcm = "Invalid command entered."
        self.quit_message = "Bye"

    def set_command(self, name, func, help=""):
        self.commands[name] = func
        if help:
            self.help_m[name] = help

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
            if hasattr(self, "loop"):
                if isinstance(self.loop, type(self.run)):
                    self.loop()
            try:
                c = shlex.split(input(self.prefix))
            except (KeyboardInterrupt, EOFError) as e:
                if type(e) is KeyboardInterrupt:
                    print()
                print("Use quit to quit!")
                c = None
            except Exception as e:
                print(self.error_message, e)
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

    terminal.set_command("echo", lambda *args: " ".join(args),
                         "Echoes your message back.")
    terminal.set_command("add", lambda a, b, *_: int(a) +
                         int(b), "Adds the first and second arguments.")
    terminal.set_command("hello", lambda *_: "Hello World!",
                         "Prints 'Hello World!'.")

    terminal.run()


if __name__ == "__main__":
    demo()
