# SPDX-License-Identifier: GPL-2.0-only
from pathlib import Path
import re,sys
for p in sorted(Path('.').glob(sys.argv[2] if len(sys.argv)>2 else '*.js')):
 s=p.read_text()
 for m in list(re.finditer(sys.argv[1],s,re.I))[:int(sys.argv[3]) if len(sys.argv)>3 else 12]:
  print(p.name,m.start(),m.end())
