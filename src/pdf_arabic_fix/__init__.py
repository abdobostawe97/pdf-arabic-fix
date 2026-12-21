"""pdf-arabic-fix - make Arabic render correctly in generated PDFs.

>>> from pdf_arabic_fix import fix
>>> fix("سلام")
'مﺎﻠﺳ'
"""

from .core import (
    fix,
    fix_lines,
    joining_type,
    remove_tashkeel,
    reorder,
    reshape,
    wrap_to_width,
)

__version__ = "1.0.1"

__all__ = [
    "fix",
    "fix_lines",
    "joining_type",
    "remove_tashkeel",
    "reorder",
    "reshape",
    "wrap_to_width",
    "__version__",
]
