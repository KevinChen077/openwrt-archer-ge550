# SPDX-License-Identifier: GPL-2.0-only
"""Verify vendor C4 aliases, dp ID, MDIO declaration, ESS map and merged U-Boot."""
from pathlib import Path
import re,csv
prod=Path('../GPL_Archer_GE550v1/Iplatform/build/product_configs/ge550v1')
s=(prod/'kernel-ipq9574-al02-c4-64bit.dts').read_text()
ub=Path('ub.switch.log').read_text()
def get(block,key):
    return int(re.search(re.escape(key)+r'\s*=\s*<(\w+)>',block)[1],0)
def node(src,name):
    m=re.search(r'\b'+re.escape(name)+r'\s*\{([^{}]+)\}',src)
    assert m,name
    return m[1]
assert [get(ub,'switch_mac_mode'+str(i)) for i in range(3)]==[get(s,'switch_mac_mode'+x) for x in ('','1','2')]==[21,13,13]
rows=[]
for alias,dp in re.findall(r'ethernet(\d+) = "/soc/(dp\d+)";',s):
    a=node(s,dp)
    idx=get(a,'qcom,id')
    adr=get(a,'qcom,phy-mdio-addr')
    phy=node(s,'ethernet-phy@'+str(idx-1))
    ess=node(s,'port@'+str(idx-1))
    boot=node(ub,'port@'+str(idx-1))
    assert idx==get(ess,'port_id')
    assert adr==get(phy,'reg')==get(ess,'phy_address')==get(boot,'phy_address')
    typ={6:'QCA8084',8:'RTL8251B'}[get(boot,'phy_type')]
    assert ('ieee802.3-c45' in phy)==(idx>=5)
    label={5:'5G LAN4 候選，初始化位址有異',6:'5G WAN 候選'}.get(idx,'2.5G LAN1–3 或未外接，未知')
    pcs='pcs0_ch'+str(idx-1) if idx<5 else 'pcs'+str(idx-4)+'_ch0'
    rows.append([label,'ethernet'+alias,dp,idx,'mdio@90000',adr,typ,pcs,
                 '10g-qxgmii' if idx<5 else 'usxgmii','K25–30,187–258,491–565 / B40–78 / O0349:79–198'])
assert sorted(r[3] for r in rows)==list(range(1,7))
with open('ports.tsv','w') as f:
    w=csv.writer(f,delimiter='\t',lineterminator='\n')
    w.writerow(['實體候選_未實機驗證','alias','dp','PPE_ID','MDIO','DTS位址_十進位','U-Boot型別','推定SoC_PCS','建議介面_推定','來源代號見README'])
    w.writerows(rows)
print('PASS: 6 addresses agree across dp / MDIO reg / ESS / merged U-Boot. Physical mapping not tested.')
