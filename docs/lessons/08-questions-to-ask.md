# 08 · Questions to ask the client

Some wish-list items are the client's own tool names. Don't pretend to know them.
Asking these shows you understand the problem space:

**CI tools and flows**
- What is the main CI system, and how do Zuul and your other CI tools split the work?
- What do your named CI flows mean in practice? Which pipelines do they include?
- Where does the task runner run: on rig machines, in the cloud, or both?

**Rigs and test**
- How many rigs (HIL) are there, and how do jobs reserve them?
- Is CANoe started from CI today, or by hand? Which API is used?
- What are the most common causes of red builds right now?

**Software download**
- Is SWDL done over CAN or DoIP on the rigs? Which tool does the flashing?

**Data and logs**
- What is stored in Cosmos DB today? Who reads it?
- Where do task-runner logs end up now, and what's missing in Grafana?

**Config**
- What does your config hub store: rig config, ECU variants, job config?

**Team**
- Who are the stakeholders I would interface with week to week?
- What would success look like after 3 months?
