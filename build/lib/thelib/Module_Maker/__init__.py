import os


class namespace():
    def __init__(self, content, root):
        self.content = content
        self.root = root

    def add(self, key, content):

        self.content[key] = content

    def getattr(self, name):
        try:
            return self.content[name]
        except KeyError:
            return getattr(self.root, name)


class module():
    def __init__(self, path, regpath, banner="", sp="", sm=None):
        self.path = path
        self.regpath = regpath
        self.banner = banner
        self.sp = sp
        self.sm = sm

    def reg_g(self):
        if not os.getenv(self.sp):
            print(self.banner)
        g = globals()
        n = namespace({}, __import__(self.path))
        for x in self.sm if self.sm else []:
            n.add(self.path + "." + x["regpath"], x["data"])
        g[self.regpath] = n

    def reg(self):
        if not os.getenv(self.sp):
            print(self.banner)
        g = globals()
        n = namespace({}, __import__(self.path))
        for x in self.sm if self.sm else []:
            n.add(self.path + "." + x["regpath"], x["data"])
        return n


__version__ = "1.0.0"
module("thelib.Module_Maker", "Module_maker",
       ("\033[33m"
        "\033[3m"
        "\n=============================================================="
        rf"""
    _  _        __       _     __ _  v{__version__}
|V|/ \| \| ||  |_    |V||_||/ |_ |_)
| |\_/|_/|_||__|__   | || ||\ |__| \ 

"""
        "==============================================================\n"
        "\033[0m"
        f"\n\033[1mThis script uses MODULE MAKER version {__version__}. "
        "Copyright © 2026 Gabriel Teston. All rights reserved.\n"
        "\033[32mThanks for using MODULE MAKER!\033[0m"
        "\033[0m"), sm=[{"regpath": "module", "data": module}]).reg_g()
