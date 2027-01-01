from .core import *
import os
__version__ = "1.0.3"
Banner = (
    "\033[35m\033[1m"
    "\n=============================================================="
    rf"""
___ __ _    ___    _           _     __ _ v{__version__}
 | |_ |_)|V| | |\||_||     |V||_||/ |_ |_)
 | |__| \| |_|_| || ||__   | || ||\ |__| \
"""
    "=============================================================="
    "\033[0m"
)

Startup = (
    Banner
    + f"\n\033[1mThis script uses TERMINAL MAKER version {__version__}. "
    "Copyright © 2026 Gabriel Teston. All rights reserved.\n"
    "\033[32mThanks for using TERMINAL MAKER!\033[0m"
)

if os.environ.get("THELIB_QUIET", "0") not in ("1", "2"):
    print(Startup)
