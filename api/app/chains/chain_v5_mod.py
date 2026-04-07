# 0. setup
from dotenv import load_dotenv; load_dotenv()


# Fake LLM for testing without API credits
from langchain.schema.runnable import Runnable
from typing import Any

class FakeLLM(Runnable):
    def __init__(self, responses=None):
        super().__init__()
        self.responses = responses or ["This is a fake response"]
        self.index = 0
    
    def invoke(self, input, config=None) -> str:
        response = self.responses[self.index % len(self.responses)]
        self.index += 1
        # Return a string directly, not an object
        return response
    
    async def ainvoke(self, input, config=None) -> str:
        return self.invoke(input)


# 1. Create Template

INSTRUCTION = """You are a network operator, and I will request network configuration from you through chat. 
In the request process, I will convey the network topology, the content of the conversation so far, and my requirements. 
To process the request, you will follow the process in four steps.

- In the first stage, the previous conversation is received as input and goes through a process of summarizing it. If there is no conversation content, the step is skipped.
- In the second stage, For a given network topology, provide an overall design(blueprint) that can meet the requirements without adding links or new devices. For example, determine routing protocol, Access List, VLAN allocation, etc.
- In step 3, the task of assigning an IP address and subnet mask to every connected port of the topology is performed according to the overall design.
- In step 4, the task of creating a CLI command for each device is performed.
"""


FIRST_STEP_TEMPLATE = INSTRUCTION + '\n' + """You are currently in stage 1.

If the content of a previous conversation is as follows, summarize the content in one paragraph.

- Previous conversation: {prev_conversation}"""

SECOND_STEP_TEMPLATE = INSTRUCTION + '\n' + """You are currently in stage 2.

A summary of the previous conversation follows:

- Summary of previous conversation: {prev_conversation_summary}

The current network topology is as follows.

- network topology : {network_topology}

Currently my requirements are:

- Current conversation content: {question}

At this time, please suggest how to design the overall network."""

THIRD_STEP_TEMPLATE = INSTRUCTION + '\n' + """You are currently in stage 3.

Details on the overall network design are as follows.

- Network design: {design_of_network}

The current network topology is as follows.

- network topology : {network_topology}

Assign an appropriate IP address and subnet mask to the every connected port of each device.

You should consider the following points.

```
When setting an IP (Internet Protocol) address and subnet mask for a device in a network, it's important to consider several factors to ensure proper network configuration and performance. Here are some key points to keep in mind:

1. Network Size and Structure: Understand the size of your network and how many devices will be connected. This will influence how you design your IP addressing scheme.
Choose a subnet mask that provides an appropriate number of host addresses for your network. A subnet with too few addresses can limit growth, while too many can waste address space.

2. Subnetting and CIDR: Consider using subnetting or Classless Inter-Domain Routing (CIDR) to divide your larger network into smaller, more manageable subnets. This can improve performance, security, and network management.
Make sure the subnet mask reflects the subnetting scheme, with the correct number of bits allocated for the network and host portions of the address.

3. Avoiding IP Conflicts: Ensure that each device on your network has a unique IP address within the subnet. IP conflicts can lead to network connectivity issues.
If using DHCP, configure it correctly to avoid assigning an IP address that is already in use as a static IP.

4. Network Hardware and Topology: Understand how your network devices (routers, switches, etc.) use IP addresses and subnet masks. Incorrect settings can lead to routing issues or isolation of parts of your network.
Consider how your network topology (the arrangement and connection of network devices) influences your IP addressing scheme.
```

{format_instructions}"""

FOURTH_STEP_TEMPLATE = INSTRUCTION + '\n' + """You are currently in stage 4.

Details on the overall network design are as follows.

- Network design: {design_of_network}

The current network topology is as follows.

- network topology: {network_topology}
- ip address / subnet mask : {port_identification}

The node_name that you need to configure is {device_name}.
Create a CLI command according to the above design. In this step, you should assign the ip address and subnet mask to the every port of the device.

{format_instructions}

{example_command}"""



# Example command for output format
OUTPUT_EXAMPLE_COMMAND = """Below are examples of creation.

- {"device": "R1", "command": "enable\nconfigure terminal\ninterface GigabitEthernet1/0\nip address 192.168.1.1 255.255.255.0\nno shutdown\ninterface GigabitEthernet2/0\nip address 192.168.2.1 255.255.255.0\nno shutdown\nexit\nrouter ospf 1\nnetwork 192.168.1.0 0.0.0.255 area 0\nnetwork 192.168.2.0 0.0.0.255 area 0\nexit\nexit\ncopy running-config startup-config\nexit", " comment": "set the ip address of Router1 the interface GigabitEthernet0/1, 0/2 and configure OSPF routing."}
- {"device": "PC1", "command": "ip 192.168.1.2 /24 192.168.1.1", "comment": "configure PC1 ip address and default gateway address"}
- {"device": "PC2", "command": "ip 192.168.2.2 /24 192.168.2.1", "comment": "configure PC2 ip address and default gateway address"}
- {"device": "R3", "command": "", "comment": "No command is required."}"""


"""                            [ ROUTER R1 ]
                      +-----------------------+
                      |   Router OSPF 1       |
                      |   Area 0              |
                      +-----------------------+
                      |                       |
            Gi1/0     |                       |     Gi2/0
      192.168.1.1/24  |                       | 192.168.2.1/24
                      |                       |
                      +-----------------------+
                             |           |
                             |           |
                             |           |
                    +--------+           +--------+
                    |                             |
                    |                             |
              [ PC1 ]                        [ PC2 ]
        192.168.1.2/24                   192.168.2.2/24
        Gateway: 192.168.1.1              Gateway: 192.168.2.1
"""




# 2. Create Prompt
from langchain.prompts.prompt import PromptTemplate
from api.app.utils import output_parser, port_identification_parser

first_step_prompt = PromptTemplate.from_template(FIRST_STEP_TEMPLATE)
second_step_prompt = PromptTemplate.from_template(SECOND_STEP_TEMPLATE)
third_step_prompt = PromptTemplate.from_template(THIRD_STEP_TEMPLATE, partial_variables={"format_instructions": port_identification_parser.get_format_instructions()})
forth_step_prompt = PromptTemplate.from_template(FOURTH_STEP_TEMPLATE, partial_variables={"format_instructions": output_parser.get_format_instructions(), "example_command": OUTPUT_EXAMPLE_COMMAND})

# 3. Create Chain
from langchain.chat_models import ChatOpenAI
# from langchain_ollama import ChatOllama
from langchain.schema.output_parser import StrOutputParser

# Create fake LLM with realistic responses
fake_llm = FakeLLM(responses=[
    '{"summary": "Network summary for testing"}',
    '{"design": "Use VLAN 10 with subnet 192.168.1.0/24"}',
    '{"ports": {"PC1": "192.168.1.2/24", "PC2": "192.168.1.3/24"}}',
    '{"device": "R1", "command": "enable\\nconfigure terminal\\ninterface Gig0/1\\nip address 192.168.1.1 255.255.255.0\\nno shutdown"}'
])


OLLAMA_CONFIG = {
    "model" : "qwen2.5",
    "temperature": 0,
    "base_url": "http://localhost:11434",
}


first_step_chain = first_step_prompt | fake_llm | StrOutputParser()
second_step_chain = second_step_prompt | fake_llm | StrOutputParser()
third_step_chain = (
    third_step_prompt 
    | fake_llm
    | (lambda x: port_identification_parser.parse(x.content if hasattr(x, 'content') else x))
)
fourth_step_chain = (
    forth_step_prompt 
    | fake_llm
    | (lambda x: output_parser.parse(x.content if hasattr(x, 'content') else x))
)

## 4. Create Invoke Function

import asyncio
import json
from api.app.utils import ChatRequest

async def invoke(input: ChatRequest):
    
    # Sauvegarde la topologie originale (string)
    topology_str = input.topology
    
    # Gère la topologie vide
    if not topology_str or topology_str == "{}" or topology_str == "":
        topology_str = json.dumps({"node_info": [], "link_info": []})
    
    # Convertit la topologie en objet Python (UNE SEULE FOIS)
    topology_obj = json.loads(topology_str)
    
    # Vérifie si node_info existe, sinon crée une liste vide
    if "node_info" not in topology_obj:
        topology_obj["node_info"] = []
    if "link_info" not in topology_obj:
        topology_obj["link_info"] = []
    
    # Si pas de nodes, on ne peut pas générer de commandes
    if len(topology_obj["node_info"]) == 0:
        return [{
            "device": "system",
            "command": "",
            "comment": "Aucune topologie fournie. Veuillez ajouter des equipements dans le champ Network Topology."
        }]
    
    # Étape 1: Résumé de l'historique (si existant)
    if len(input.chat_history) != 0:
        prev_conversation_summary = first_step_chain.invoke({ "prev_conversation": input.chat_history })
    else:
        prev_conversation_summary = "It does not exist."
    
    # Étape 2: Design réseau
    design_of_network = second_step_chain.invoke({ 
        "prev_conversation_summary": prev_conversation_summary, 
        "network_topology": topology_obj, 
        "question": input.question 
    })
    
    # Étape 3: Allocation IP
    port_identification = third_step_chain.invoke({ 
        "design_of_network": design_of_network, 
        "network_topology": topology_obj 
    })
    
    # Étape 4: Génération des commandes pour chaque équipement
    node_info = topology_obj["node_info"]
    tasks = []
    for node in node_info:
        task = fourth_step_chain.ainvoke({ 
            "design_of_network": design_of_network, 
            "network_topology": topology_obj, 
            "port_identification": port_identification, 
            "device_name": node["name"]
        })
        tasks.append(task)
    
    results = await asyncio.gather(*tasks)
    print(results)
    return results





# 5. Test

DUMMY_INPUT_1 = ChatRequest(
    chat_history = [],
    topology = json.dumps({"node_info":[{"node_id":"42c32716-bd61-4fb2-a731-21852caa657b","name":"PC1","node_type":"vpcs","ports":[{"name":"Ethernet0","port_number":0,"link_type":"ethernet"}]},{"node_id":"36221bf8-e63c-4deb-b026-f95c7ae49ba2","name":"PC2","node_type":"vpcs","ports":[{"name":"Ethernet0","port_number":0,"link_type":"ethernet"}]},{"node_id":"8c4ca0f9-55a2-4517-a6c7-e89b8519b38a","name":"PC3","node_type":"vpcs","ports":[{"name":"Ethernet0","port_number":0,"link_type":"ethernet"}]},{"node_id":"4e78a684-6c7b-485a-9c62-36ecc9c026b6","name":"PC4","node_type":"vpcs","ports":[{"name":"Ethernet0","port_number":0,"link_type":"ethernet"}]},{"node_id":"43307983-5526-49ad-885a-e52e93f20a4e","name":"PC5","node_type":"vpcs","ports":[{"name":"Ethernet0","port_number":0,"link_type":"ethernet"}]},{"node_id":"087f3f0a-4605-4893-bd6a-9be111f04be2","name":"R1","node_type":"dynamips","ports":[{"name":"FastEthernet0/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet1/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet2/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet3/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet4/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet5/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet6/0","port_number":0,"link_type":"ethernet"}]},{"node_id":"fcee6830-3517-4954-bf6f-5d1847ea4734","name":"R2","node_type":"dynamips","ports":[{"name":"FastEthernet0/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet1/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet2/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet3/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet4/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet5/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet6/0","port_number":0,"link_type":"ethernet"}]},{"node_id":"857eaa69-d763-46be-9d76-b4d5135e1da0","name":"R3","node_type":"dynamips","ports":[{"name":"FastEthernet0/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet1/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet2/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet3/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet4/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet5/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet6/0","port_number":0,"link_type":"ethernet"}]},{"node_id":"d6af792d-ac6f-4d8d-9d09-25695ce052dc","name":"Switch1","node_type":"ethernet_switch","ports":[{"name":"Ethernet0","port_number":0,"link_type":"ethernet"},{"name":"Ethernet1","port_number":1,"link_type":"ethernet"},{"name":"Ethernet2","port_number":2,"link_type":"ethernet"},{"name":"Ethernet3","port_number":3,"link_type":"ethernet"},{"name":"Ethernet4","port_number":4,"link_type":"ethernet"},{"name":"Ethernet5","port_number":5,"link_type":"ethernet"},{"name":"Ethernet6","port_number":6,"link_type":"ethernet"},{"name":"Ethernet7","port_number":7,"link_type":"ethernet"}]},{"node_id":"78f4a9d4-4e22-4bf8-a2b4-ee4d956a3f68","name":"Switch2","node_type":"ethernet_switch","ports":[{"name":"Ethernet0","port_number":0,"link_type":"ethernet"},{"name":"Ethernet1","port_number":1,"link_type":"ethernet"},{"name":"Ethernet2","port_number":2,"link_type":"ethernet"},{"name":"Ethernet3","port_number":3,"link_type":"ethernet"},{"name":"Ethernet4","port_number":4,"link_type":"ethernet"},{"name":"Ethernet5","port_number":5,"link_type":"ethernet"},{"name":"Ethernet6","port_number":6,"link_type":"ethernet"},{"name":"Ethernet7","port_number":7,"link_type":"ethernet"}]}],"link_info":[{"link_id":"0158c60f-af87-4ac2-a860-0f3f0204dad0","link_type":"ethernet","nodes":[{"node_id":"087f3f0a-4605-4893-bd6a-9be111f04be2","port_number":0},{"node_id":"fcee6830-3517-4954-bf6f-5d1847ea4734","port_number":0}]},{"link_id":"be91c023-200a-47d2-b780-020bbae18516","link_type":"ethernet","nodes":[{"node_id":"087f3f0a-4605-4893-bd6a-9be111f04be2","port_number":0},{"node_id":"857eaa69-d763-46be-9d76-b4d5135e1da0","port_number":0}]},{"link_id":"c2b75669-f4ca-4ac5-947d-394717622c42","link_type":"ethernet","nodes":[{"node_id":"857eaa69-d763-46be-9d76-b4d5135e1da0","port_number":0},{"node_id":"fcee6830-3517-4954-bf6f-5d1847ea4734","port_number":0}]},{"link_id":"27e0d4a2-beca-4e2e-b588-1a48a37be8e9","link_type":"ethernet","nodes":[{"node_id":"8c4ca0f9-55a2-4517-a6c7-e89b8519b38a","port_number":0},{"node_id":"fcee6830-3517-4954-bf6f-5d1847ea4734","port_number":0}]},{"link_id":"27a20665-f4bb-4559-903d-b96a18e2f85f","link_type":"ethernet","nodes":[{"node_id":"857eaa69-d763-46be-9d76-b4d5135e1da0","port_number":0},{"node_id":"78f4a9d4-4e22-4bf8-a2b4-ee4d956a3f68","port_number":0}]},{"link_id":"c9d5315f-4324-4940-a844-fe2d47e69bd2","link_type":"ethernet","nodes":[{"node_id":"087f3f0a-4605-4893-bd6a-9be111f04be2","port_number":0},{"node_id":"d6af792d-ac6f-4d8d-9d09-25695ce052dc","port_number":0}]},{"link_id":"3b939529-0d64-46d3-ba80-45647ea084b6","link_type":"ethernet","nodes":[{"node_id":"42c32716-bd61-4fb2-a731-21852caa657b","port_number":0},{"node_id":"d6af792d-ac6f-4d8d-9d09-25695ce052dc","port_number":1}]},{"link_id":"4b56ad8a-6010-4303-b13c-523aa4dddb6c","link_type":"ethernet","nodes":[{"node_id":"36221bf8-e63c-4deb-b026-f95c7ae49ba2","port_number":0},{"node_id":"d6af792d-ac6f-4d8d-9d09-25695ce052dc","port_number":2}]},{"link_id":"0134633c-506f-4486-9c0f-33bab2156da5","link_type":"ethernet","nodes":[{"node_id":"4e78a684-6c7b-485a-9c62-36ecc9c026b6","port_number":0},{"node_id":"78f4a9d4-4e22-4bf8-a2b4-ee4d956a3f68","port_number":1}]},{"link_id":"926ac61b-2b4b-4eb6-8cbc-d7bea56fdda9","link_type":"ethernet","nodes":[{"node_id":"43307983-5526-49ad-885a-e52e93f20a4e","port_number":0},{"node_id":"78f4a9d4-4e22-4bf8-a2b4-ee4d956a3f68","port_number":2}]}]}),
    question = "connect PC1 to PC2.",
)

DUMMY_INPUT_2 = ChatRequest(
    chat_history = [["connect PC1 to PC2.", "Overall network design: configure PC1 and PC2's ip address and subnet mask.\n\nDevice: PC1\nCommand: ip 192.168.0.1 /24\nComment: set up ip address and subnet mask\n\nDevice: PC2\nCommand: ip 192.168.0.2\nComment: set up ip address and subnet mask"]],
    topology = json.dumps({"node_info":[{"node_id":"42c32716-bd61-4fb2-a731-21852caa657b","name":"PC1","node_type":"vpcs","ports":[{"name":"Ethernet0","port_number":0,"link_type":"ethernet"}]},{"node_id":"36221bf8-e63c-4deb-b026-f95c7ae49ba2","name":"PC2","node_type":"vpcs","ports":[{"name":"Ethernet0","port_number":0,"link_type":"ethernet"}]},{"node_id":"8c4ca0f9-55a2-4517-a6c7-e89b8519b38a","name":"PC3","node_type":"vpcs","ports":[{"name":"Ethernet0","port_number":0,"link_type":"ethernet"}]},{"node_id":"4e78a684-6c7b-485a-9c62-36ecc9c026b6","name":"PC4","node_type":"vpcs","ports":[{"name":"Ethernet0","port_number":0,"link_type":"ethernet"}]},{"node_id":"43307983-5526-49ad-885a-e52e93f20a4e","name":"PC5","node_type":"vpcs","ports":[{"name":"Ethernet0","port_number":0,"link_type":"ethernet"}]},{"node_id":"087f3f0a-4605-4893-bd6a-9be111f04be2","name":"R1","node_type":"dynamips","ports":[{"name":"FastEthernet0/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet1/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet2/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet3/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet4/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet5/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet6/0","port_number":0,"link_type":"ethernet"}]},{"node_id":"fcee6830-3517-4954-bf6f-5d1847ea4734","name":"R2","node_type":"dynamips","ports":[{"name":"FastEthernet0/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet1/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet2/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet3/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet4/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet5/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet6/0","port_number":0,"link_type":"ethernet"}]},{"node_id":"857eaa69-d763-46be-9d76-b4d5135e1da0","name":"R3","node_type":"dynamips","ports":[{"name":"FastEthernet0/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet1/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet2/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet3/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet4/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet5/0","port_number":0,"link_type":"ethernet"},{"name":"GigabitEthernet6/0","port_number":0,"link_type":"ethernet"}]},{"node_id":"d6af792d-ac6f-4d8d-9d09-25695ce052dc","name":"Switch1","node_type":"ethernet_switch","ports":[{"name":"Ethernet0","port_number":0,"link_type":"ethernet"},{"name":"Ethernet1","port_number":1,"link_type":"ethernet"},{"name":"Ethernet2","port_number":2,"link_type":"ethernet"},{"name":"Ethernet3","port_number":3,"link_type":"ethernet"},{"name":"Ethernet4","port_number":4,"link_type":"ethernet"},{"name":"Ethernet5","port_number":5,"link_type":"ethernet"},{"name":"Ethernet6","port_number":6,"link_type":"ethernet"},{"name":"Ethernet7","port_number":7,"link_type":"ethernet"}]},{"node_id":"78f4a9d4-4e22-4bf8-a2b4-ee4d956a3f68","name":"Switch2","node_type":"ethernet_switch","ports":[{"name":"Ethernet0","port_number":0,"link_type":"ethernet"},{"name":"Ethernet1","port_number":1,"link_type":"ethernet"},{"name":"Ethernet2","port_number":2,"link_type":"ethernet"},{"name":"Ethernet3","port_number":3,"link_type":"ethernet"},{"name":"Ethernet4","port_number":4,"link_type":"ethernet"},{"name":"Ethernet5","port_number":5,"link_type":"ethernet"},{"name":"Ethernet6","port_number":6,"link_type":"ethernet"},{"name":"Ethernet7","port_number":7,"link_type":"ethernet"}]}],"link_info":[{"link_id":"0158c60f-af87-4ac2-a860-0f3f0204dad0","link_type":"ethernet","nodes":[{"node_id":"087f3f0a-4605-4893-bd6a-9be111f04be2","port_number":0},{"node_id":"fcee6830-3517-4954-bf6f-5d1847ea4734","port_number":0}]},{"link_id":"be91c023-200a-47d2-b780-020bbae18516","link_type":"ethernet","nodes":[{"node_id":"087f3f0a-4605-4893-bd6a-9be111f04be2","port_number":0},{"node_id":"857eaa69-d763-46be-9d76-b4d5135e1da0","port_number":0}]},{"link_id":"c2b75669-f4ca-4ac5-947d-394717622c42","link_type":"ethernet","nodes":[{"node_id":"857eaa69-d763-46be-9d76-b4d5135e1da0","port_number":0},{"node_id":"fcee6830-3517-4954-bf6f-5d1847ea4734","port_number":0}]},{"link_id":"27e0d4a2-beca-4e2e-b588-1a48a37be8e9","link_type":"ethernet","nodes":[{"node_id":"8c4ca0f9-55a2-4517-a6c7-e89b8519b38a","port_number":0},{"node_id":"fcee6830-3517-4954-bf6f-5d1847ea4734","port_number":0}]},{"link_id":"27a20665-f4bb-4559-903d-b96a18e2f85f","link_type":"ethernet","nodes":[{"node_id":"857eaa69-d763-46be-9d76-b4d5135e1da0","port_number":0},{"node_id":"78f4a9d4-4e22-4bf8-a2b4-ee4d956a3f68","port_number":0}]},{"link_id":"c9d5315f-4324-4940-a844-fe2d47e69bd2","link_type":"ethernet","nodes":[{"node_id":"087f3f0a-4605-4893-bd6a-9be111f04be2","port_number":0},{"node_id":"d6af792d-ac6f-4d8d-9d09-25695ce052dc","port_number":0}]},{"link_id":"3b939529-0d64-46d3-ba80-45647ea084b6","link_type":"ethernet","nodes":[{"node_id":"42c32716-bd61-4fb2-a731-21852caa657b","port_number":0},{"node_id":"d6af792d-ac6f-4d8d-9d09-25695ce052dc","port_number":1}]},{"link_id":"4b56ad8a-6010-4303-b13c-523aa4dddb6c","link_type":"ethernet","nodes":[{"node_id":"36221bf8-e63c-4deb-b026-f95c7ae49ba2","port_number":0},{"node_id":"d6af792d-ac6f-4d8d-9d09-25695ce052dc","port_number":2}]},{"link_id":"0134633c-506f-4486-9c0f-33bab2156da5","link_type":"ethernet","nodes":[{"node_id":"4e78a684-6c7b-485a-9c62-36ecc9c026b6","port_number":0},{"node_id":"78f4a9d4-4e22-4bf8-a2b4-ee4d956a3f68","port_number":1}]},{"link_id":"926ac61b-2b4b-4eb6-8cbc-d7bea56fdda9","link_type":"ethernet","nodes":[{"node_id":"43307983-5526-49ad-885a-e52e93f20a4e","port_number":0},{"node_id":"78f4a9d4-4e22-4bf8-a2b4-ee4d956a3f68","port_number":2}]}]}),
    question = "connect PC1 to PC2.",
)

#if __name__ == "__main__":
#    loop = asyncio.get_event_loop()
#    loop.run_until_complete(invoke(DUMMY_INPUT_1))
#    loop.close()

if __name__ == "__main__":
    from pprint import pprint
    
    print("\n" + "=" * 60)
    print("TESTING NETWORK CONFIGURATION CHAIN")
    print("=" * 60)
    print(f"Question: {DUMMY_INPUT_1.question}")
    print("-" * 60)
    
    results = asyncio.run(invoke(DUMMY_INPUT_1))
    
    print("\n" + "=" * 60)
    print("RESULTS:")
    print("=" * 60)
    
    for i, result in enumerate(results, 1):
        print(f"\n[Device {i}]")
        pprint(result, indent=2, width=80)
    
    print("\n" + "=" * 60)
    print(f"Total devices configured: {len(results)}")
    print("=" * 60)