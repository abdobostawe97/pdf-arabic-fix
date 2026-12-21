"""Build the before/after demo page (the image at the top of the README).

Run: python examples/before_after.py [output.pdf]
"""

import sys

from pdf_arabic_fix.demo import build

if __name__ == "__main__":
    output = sys.argv[1] if len(sys.argv) > 1 else "arabic-before-after.pdf"
    print(build(output))
