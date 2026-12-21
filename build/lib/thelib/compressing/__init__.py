__version__ = "1.0.1"

from ._encodings import *
import os

Banner = (
    "\033[1;34m"
    "\n=============================================================="
    rf"""
___    __ __ _     _  _  __ __ __ _  _  v{__version__}
 | |_||_ /  / \|V||_)|_)|_ (_ (_ / \|_)
 | | ||__\__\_/| ||  | \|____)__)\_/| \
"""
    "=============================================================="
    "\033[0m"
)

Startup = (
    Banner
    + f"\n\033[1mThis script uses THECOMPRESSOR version {__version__}. "
    "Copyright © 2026 Gabriel Teston. All rights reserved.\n"
    "\033[32mThanks for using THECOMPRESSOR!\033[0m"
)

if os.environ.get("THELIB_QUIET", "0") not in ("1", "2"):
    print(Startup)
