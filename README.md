There is only two but you need to put them in the right folder :
- requirement.txt goes to the root of the project.
- chain_v5_mod.py goes in api -> app -> chains

Requirements : you need to use python 3.11 (try to use a virtual environment, its easier)


To execute the app you need to use powershell and execute following commands :
  1) pip install -r requirement.txt
  2) python -m api.app.chains.chain_v5_mod   











The execution should give you something like this : 


============================================================
TESTING NETWORK CONFIGURATION CHAIN
============================================================
Question: connect PC1 to PC2.
------------------------------------------------------------
[{'ports': {'PC1': '192.168.1.2/24', 'PC2': '192.168.1.3/24'}}, {'device': 'R1', 'command': 'enable\nconfigure terminal\ninterface Gig0/1\nip address 192.168.1.1 255.255.255.0\nno shutdown'}, {'summary': 'Network summary for testing'}, {'design': 'Use VLAN 10 with subnet 192.168.1.0/24'}, {'ports': {'PC1': '192.168.1.2/24', 'PC2': '192.168.1.3/24'}}, {'device': 'R1', 'command': 'enable\nconfigure terminal\ninterface Gig0/1\nip address 192.168.1.1 255.255.255.0\nno shutdown'}, {'summary': 'Network summary for testing'}, {'design': 'Use VLAN 10 with subnet 192.168.1.0/24'}, {'ports': {'PC1': '192.168.1.2/24', 'PC2': '192.168.1.3/24'}}, {'device': 'R1', 'command': 'enable\nconfigure terminal\ninterface Gig0/1\nip address 192.168.1.1 255.255.255.0\nno shutdown'}]

============================================================
RESULTS:
============================================================

[Device 1]
{'ports': {'PC1': '192.168.1.2/24', 'PC2': '192.168.1.3/24'}}

[Device 2]
{ 'command': 'enable\n'
             'configure terminal\n'
             'interface Gig0/1\n'
             'ip address 192.168.1.1 255.255.255.0\n'
             'no shutdown',
  'device': 'R1'}

[Device 3]
{'summary': 'Network summary for testing'}

[Device 4]
{'design': 'Use VLAN 10 with subnet 192.168.1.0/24'}

[Device 5]
{'ports': {'PC1': '192.168.1.2/24', 'PC2': '192.168.1.3/24'}}

[Device 6]
{ 'command': 'enable\n'
             'configure terminal\n'
             'interface Gig0/1\n'
             'ip address 192.168.1.1 255.255.255.0\n'
             'no shutdown',
  'device': 'R1'}

[Device 7]
{'summary': 'Network summary for testing'}

[Device 8]
{'design': 'Use VLAN 10 with subnet 192.168.1.0/24'}

[Device 9]
{'ports': {'PC1': '192.168.1.2/24', 'PC2': '192.168.1.3/24'}}

[Device 10]
{ 'command': 'enable\n'
             'configure terminal\n'
             'interface Gig0/1\n'
             'ip address 192.168.1.1 255.255.255.0\n'
             'no shutdown',
  'device': 'R1'}

============================================================
Total devices configured: 10
============================================================