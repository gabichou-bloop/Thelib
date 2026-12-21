from thelib.Module_Maker import module
from thelib.CRASHDUMPER import Loop
from thelib.core import Colors
__version__ = "1.0.0"
# Importing Loop above already initializes the package during direct execution.
if __name__ == 'thelib.CRASHDUMPER':
    module(
        "thelib.CRASHDUMPER", "thelib.CRASHDUMPER",
        (fr"""
{Colors.BOLD + Colors.BLUE}
===================================================================
 __ _  _  __    _        _  __ _ v{__version__}
/  |_)|_|(_ |_|| \| ||V||_)|_ |_)
\__| \| |__)| ||_/|_|| ||  |__| \
===================================================================
{Colors.RESET}
"""
            "\033[0m"
            f"\n\033[1mThis script uses CRASHDUMPER version {__version__}. "
            "Copyright © 2026 Gabriel Teston. All rights reserved.\n"
            "\033[32mThanks for using CRASHDUMPER!\033[0m"
            "\033[0m"),sp = 'THELIB_QUIETE',sm=[{"data": Loop, "regpath": "thelib.CRASHDUMPER"}]).reg_g()
