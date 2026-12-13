# SPDX-License-Identifier: GPL-2.0-only
"""Audit post-dtc flattened trees. Run in work/dtstudy with Python 3.9+."""
from pathlib import Path
import struct,csv,collections,difflib
def decode(path):
    buf=Path(path).read_bytes()
    magic,size,i,strings=struct.unpack_from(">4I",buf)
    assert magic==0xd00dfeed and size==len(buf)
    nodes={}; stack=[]
    def word():
        nonlocal i
        n,=struct.unpack_from(">I",buf,i); i+=4
        return n
    while True:
        tok=word()
        if tok==1:
            j=buf.index(0,i)
            stack.append(buf[i:j].decode())
            path='/'.join(stack) or '/'
            assert path not in nodes
            nodes[path]={}
            i=(j+4)&~3
        elif tok==2:
            stack.pop()
        elif tok==3:
            n=word(); k=strings+word()
            key=buf[k:buf.index(0,k)].decode()
            nodes['/'.join(stack) or '/'][key]=buf[i:i+n]
            i=(i+n+3)&~3
        elif tok==4: continue
        elif tok==9:
            assert not stack
            return nodes
        else: raise ValueError(tok)
def string(b):
    return b.rstrip(b'\0').decode().replace('\0','|')
def cells(b):
    return struct.unpack('>'+str(len(b)//4)+'I',b)
def table(which):
    n=decode(which+'.UNTESTED.dtb')
    block={}; refs={v['phandle']:p for p,v in n.items() if 'phandle' in v}
    rows={}
    for p,v in n.items():
        state=string(v.get('status',b'-'))
        parent=p.rpartition('/')[0] or '/'
        block[p]=block.get(parent,'') or ('' if state in ('-','ok','okay') else p)
        rows[p]=(state,'blocked' if block[p] else 'available',block[p],string(v.get('compatible',b'')),
                 ' '.join(hex(x) for x in cells(v.get('reg',b''))),
                 refs.get(v.get('phy-handle'),''),refs.get(v.get('pcs-handle'),''))
    print(which,len(rows),collections.Counter(a[1] for a in rows.values()),'local status',collections.Counter(a[0] for a in rows.values()))
    print('memory',rows['/memory@40000000'][4])
    return n,rows
a,base=table('baseline')
b,port=table('p6')
with open('nodes.tsv','w') as f:
    w=csv.writer(f,delimiter='\t',lineterminator='\n')
    w.writerow(['path','baseline_status','baseline_effective','baseline_blocker','p6_status','p6_effective','p6_blocker','compatible','reg_cells_hex','phy_target','pcs_target','changed_properties'])
    for p,v in sorted({**base,**port}.items()):
        old=base.get(p,('absent','absent',''))
        new=port.get(p,('absent','absent',''))
        props=sorted(k for k in set(a.get(p,{}))|set(b.get(p,{})) if a.get(p,{}).get(k)!=b.get(p,{}).get(k))
        if old[:3]!=new[:3]: print(p,old[1],'->',new[1])
        w.writerow([p,*old[:3],*new[:3],*v[3:],','.join(props)])
root='/soc@0/ethernet@3a000000/ethernet-ports/'
ports=[p for p in port if p.startswith(root)]
assert ports==[root+'ethernet-port@6']
p=ports[0]
assert cells(b[p]['reg'])==(6,) and string(b[p]['phy-mode'])=='usxgmii'
assert string(b[p]['managed'])=='in-band-status'
assert port[p][5:]==('/soc@0/mdio@90000/ethernet-phy@3','/soc@0/ethernet-pcs@7a20000/pcs-mii@0')
assert all(port[t][1]=='available' for t in [p,*port[p][5:]])
assert cells(b[port[p][5]]['reg'])==(3,) and cells(b[port[p][6]]['reg'])==(0,)
assert string(b[port[p][5]]['compatible'])=='ethernet-phy-ieee802.3-c45'
assert len([t for t in port if t.startswith('/soc@0/mdio@90000/')])==1
assert cells(b['/memory@40000000']['reg'])==(0,0x40000000,0,0)
for prefix in ['pcie@','wifi@','spi@','serial@','mmc@','usb@','remoteproc@','crypto@','i2c@']:
    match=[v for t,v in port.items() if t.startswith('/soc@0/'+prefix)]
    assert match and all(v[1]=='blocked' for v in match),prefix
for k in ['clocks','resets']:
    vals=cells(b[p][k])
    assert len(vals)==6 and all(i==cells(b['/soc@0/clock-controller@39b00000']['phandle'])[0] for i in vals[::2])
    print(k,vals[1::2])
print('PASS: one port, PHY and PCS links, NSSCC providers, zero RAM size, disabled peripherals')
def issues(x):
    return [line.split(': ',1)[1] for line in Path(x+'.schema.log').read_text().splitlines() if line.startswith(x+'.UNTESTED.dtb: ')]
i,j=issues('baseline'),issues('p6')
assert j and not collections.Counter(j)-collections.Counter(i)
print('dt-validate diagnostics',len(i),'->',len(j),'new 0')
Path('schema.diff').write_text('\n'.join(difflib.unified_diff(i,j,'baseline','p6',lineterm=''))+'\n')
# Source-only view: this exact preprocessed input has no node overrides
# by label, node deletions or multi-line node declarations.
import re
raw={}; stack=[]
for line in Path('draft.cpp.dts').read_text().splitlines():
    t=line.strip()
    if not t or t.startswith('# '): continue
    assert not t.startswith(('/delete','/omit-if-no-ref/')),t
    if '{' in t:
        assert not t.startswith('&'),t
        assert t.endswith('{') and t.count('{')==1,t
        name=t[:-1].strip().split()[-1]
        stack.append('' if name=='/' else name)
        path='/'.join(stack) or '/'
        assert path=='/' or path not in raw
        raw[path]='-'
    elif '}' in t:
        assert t=='};',t
        stack.pop()
    elif t.startswith('status '):
        raw['/'.join(stack) or '/']=re.fullmatch('status = "(.+)";',t)[1]
assert not stack
regs='/remoteproc/glink-edge/rpm-requests/regulators'
assert set(base)-set(raw)=={regs,regs+'/s1'} and set(raw)<=set(base)
assert all(s==base[p][0] for p,s in raw.items())
print('draft CPP only',len(raw),collections.Counter(base[p][1] for p in raw),'all status fields cross-checked')
with open('draft-source.tsv','w') as f:
    w=csv.writer(f,delimiter='\t',lineterminator='\n')
    w.writerow(['path','cpp_status','ancestor_filter','blocked_at'])
    for p,s in sorted(raw.items()): w.writerow([p,s,*base[p][1:3]])
