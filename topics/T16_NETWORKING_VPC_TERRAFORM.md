# T16 — Networking (VPC) with Terraform

Status: DRAFT. Refreshed before the topic starts.

**Goal:** build a VPC with Terraform, understand how traffic flows in and out, and tear it all down with one command. Explain VPC design in an interview.

**Cost rule:** no NAT gateway. It is charged by the hour and per GB (VPC pricing page). Private subnets reach AWS services through gateway endpoints instead. Run `terraform destroy` at the end of every session.

## 1. Learn (1.5 h)

Read only the parts named.

- Terraform on AWS: "Install Terraform", "Create infrastructure", "Manage infrastructure", "Destroy infrastructure": https://developer.hashicorp.com/terraform/tutorials/aws-get-started
- Amazon VPC: "Features", "Pricing for Amazon VPC", "Pricing for public IPv4 addresses": https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html
- Security groups: "Security group basics", "Security group example": https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html
- VPC pricing: "NAT Gateway Pricing" (read why it is avoided): https://aws.amazon.com/vpc/pricing/

## 2. Build (3 h)

Code: product repo; Terraform in the product repo's `infra/` (used again in T17–T22). Lab folder: `16-vpc/` (README).

1. `infra/main.tf`: AWS provider, region, default tags. Remote state not needed yet; keep `terraform.tfstate` out of git.
2. `infra/vpc.tf`: one VPC, two public and two private subnets in two Availability Zones, an internet gateway, route tables.
3. A gateway endpoint for S3 so private subnets reach S3 without a NAT gateway.
4. Security groups: `app` (HTTPS in from anywhere) and `db` (PostgreSQL in only from `app`).
5. `terraform plan`, `apply`, check in the console, then `destroy`. Time each step.
6. `variables.tf` and `outputs.tf`: no hard-coded ids.
7. Draw the VPC (subnets, routes, endpoints, security groups) for the README.

Build in small pieces and explain each block out loud before committing.

## 3. Explain (30 min)

`16-vpc/README.md` (spoken, section by section):
- the VPC picture: what is public, what is private, and why
- security group rules for app and db
- why there is no NAT gateway, and what you used instead
- plan → apply → destroy, and what Terraform state is

## 4. Interview prep (45 min)

**Terms:** VPC, CIDR, subnet, public subnet, private subnet, Availability Zone, internet gateway, NAT gateway, route table, security group, network ACL, VPC endpoint, infrastructure as code, Terraform state.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. Public vs private subnet: what makes a subnet public?
2. Security group vs network ACL?
3. How does a resource in a private subnet reach the internet or AWS services?
4. Why use infrastructure as code?
5. How would you design the network for an AI app with a database?

## 5. Exam practice (45 min)

Domains 1 and 2: VPC, security group and endpoint questions in Skill Builder. Note every wrong answer and why.

## Done when

- [ ] `infra/` and `16-vpc/` pushed; no state file, account id or key in any commit
- [ ] VPC applied and destroyed cleanly; budget shows $0
- [ ] Folder README written, with the VPC picture
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T16 written (`notes/T16_NETWORKING_VPC_TERRAFORM.md`)
