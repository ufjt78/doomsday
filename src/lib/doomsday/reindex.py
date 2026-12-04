#!/usr/bin/env python3
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dsearch as ds  # noqa: E402

t = time.time()
ds.reindex_all(log=lambda s: print(s, flush=True))
print("done in %.0fs" % (time.time() - t), flush=True)
