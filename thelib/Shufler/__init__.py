__version__ = "1.0.0"

from ._encodings import *

import os

Banner = (
    "\033[3m\033[31m"
    "\n=============================================================="
    rf"""
 __       __    __ _  v{__version__}
(_ |_|| ||_ |  |_ |_)
__)| ||_||  |__|__| \
"""
    "=============================================================="
    "\033[0m"
)

Startup = (
    Banner
    + f"\n\033[1mThis script uses Shufler version {__version__}. "
    "Copyright © 2026 Gabriel Teston. All rights reserved.\n"
    "\033[32mThanks for using Shufler!\033[0m"
)

if os.environ.get("THELIB_QUIET", "0") not in ("1", "2"):
    print(Startup)
