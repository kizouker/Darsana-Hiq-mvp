# 06 · AMI build: machine images with Packer

AMI = **Amazon Machine Image**, a template for a virtual machine in AWS. CI machines are often built
from images, so every build agent is identical.

```
 packer template (HCL) ──► start temp VM ──► run Ansible/shell (install tools) ──► snapshot = AMI
                                                                                     │
                       CI agents / Zuul nodes start from this AMI  ◄───────────────────┘
```

## Five ideas
1. **Packer** (HashiCorp) builds images from a template. Same idea in Azure: managed images / compute gallery.
2. **Immutable agents:** don't patch build machines by hand; rebuild the image.
3. **Versioned images** so you can roll back when a new image breaks builds. Good fault-tracing habit: "did the image change?"
4. **Zuul's Nodepool** starts test machines from images like these.
5. **Bake vs fry:** bake slow, stable things into the image (compilers, CANoe-independent tools); fry fast-changing things at job start.

## Try it (30 min)
Install Packer and build a local image without AWS (the Docker builder):
```bash
brew install packer
```
Then follow "Get started: Docker" on https://developer.hashicorp.com/packer/tutorials and add `pip install -r requirements.txt` from this repo as a provisioner step.

## Interview question
*"Builds started failing this morning on half the agents. Nothing changed in the code."*
Check whether those agents run a new image version, compare the image diff, and roll back the image.
