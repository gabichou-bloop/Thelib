from thelib.hasher._encodings import *
from ._encodings import Hashs, HashsReversible

__all__ = [
    "Hashs",
    "HashsReversible"
]
import os
__version__ = "1.0.2"
Banner = (
    "\033[36m\033[1m"
    "\n=============================================================="
    rf"""
___    __    _  __    __ _ 
 | |_||_ |_||_|(_ |_||_ |_)
 | | ||__| || |__)| ||__| \v{__version__}
"""
    "=============================================================="
    "\033[0m"
)

Startup = (
    Banner
    + f"\n\033[1mThis script uses THEHASHER version {__version__}. "
    "Copyright © 2026 Gabriel Teston. All rights reserved.\n"
    "\033[32mThanks for using THEHASHER!\033[0m"
)

if os.environ.get("THELIB_QUIET", "0") not in ("1", "2"):
    print(Startup)
