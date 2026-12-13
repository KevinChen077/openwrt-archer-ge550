# SPDX-License-Identifier: GPL-2.0-only
from pathlib import Path
from collections import Counter
import gzip,io,tarfile,re,sys
s=gzip.decompress(Path(sys.argv[1]).read_bytes())
with tarfile.open(fileobj=io.BytesIO(s)) as t:
 assert [m.name for m in t if m.isfile()]==['./syslog.log']
 buf=t.extractfile('./syslog.log').read()
u=buf.decode(errors='replace')
assert 'GE550' in u[:500] and '20260331' in u[:500] and '26942' in u[:500]
print('GE550 / 20260331 / 26942 verified, archive expansion',len(s),'log bytes',len(buf),'lines',len(u.splitlines()),'timestamp matches',len(re.findall(r'\d{4}-\d\d-\d\d \d\d:\d\d:\d\d',u)))
pat=r"(?i)\b(?:Linux|U-Boot|IPQ95\d+|RAM|DDR\d*|NAND|RTL825\w+|QCA808\w+|MDIO|PHY|CPU|Kernel|Memory|reserved-memory|SMEM|MHz|GHz|boot|flash|uboot|mtd|spi|QCN\d+|bootloader|dmesg|CPR|MP5496|DRAM|SDRAM|SBL|XO|PHYID|eMMC|earlycon|clocksource|MemTotal|mtdparts|Booting)\b"
print("Keyword matches", len(re.findall(pat,u)))
print('classifier boot',u.lower().count('classifier boot'))
