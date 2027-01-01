from thelib.Module_Maker import module
from thelib.core import Colors
import os
import thelib.PrettyPrinted.core as core
__version__ = "v.1.0.0"
__mod__ = module("thelib.PrettyPrinted","thelib.PrettyPrinted",
f"""{Colors.BOLD + Colors.YELLOW}
{"=" *os.get_terminal_size().columns}
 _  _  ________\ / _  _ ___   ___ __ _ 
|_)|_)|_  |  |  Y |_)|_) | |\| | |_ | \
|  | \|__ |  |  | |  | \_|_| | | |__|_/
{"=" *os.get_terminal_size().columns}

{Colors.RESET}"""

f"\n\033[1mThis script uses PrettyPrinter version {__version__}. "
"Copyright © 2026 Gabriel Teston. All rights reserved.\n"
"\033[32mThanks for using PrettyPrinter!\033[0m","THELIB_QUIET",[{"data": core,"regpath":"thelib.PrettyPrinted"}])
if __package__:
    __mod__.reg_g()
