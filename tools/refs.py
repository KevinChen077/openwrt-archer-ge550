# SPDX-License-Identifier: GPL-2.0-only
from pathlib import Path
import hashlib
out=['file\tline\tchar_offset_zero_based\tanchor\tsha256']
for glob,terms in {
'index.html':['GE550v1_'],
'update-store*js':['function decryptResponse','operation:"read"','load:async','file:async','function getUpdateInfo','/admin/firmware?form=upgrade";function','TechSupport:'],
'status-*js':['/admin/status?form=all'],
'allStatus*js':['await n()','e.cpu_usage','e.mem_usage','cpu${a}_usage','e.storage_capacity','e.usb_storages'],
'PerformanceCard*js':['cpuCoreNum','memoryUsageDetail'],
'PortConfig*js':['form=router','duplex:t.duplex'],
'EthernetStatus*js':['p.port.speed','p.port.duplex'],
'firmware*js':['firmware_version','hardware_version'],
'index-DmG*js':['/admin/syslog','function se()','save_log'],
'index-BRgj*js':['TraceRoute','/admin/diag']}.items():
 p=next(Path('.').glob(glob));s=p.read_text()
 for term in terms:
  i=s.index(term)
  out.append('\t'.join(map(str,[p.name,s.count('\n',0,i)+1,i,term,hashlib.sha256(p.read_bytes()).hexdigest()])))
Path('web-evidence.tsv').write_text('\n'.join(out)+'\n')
