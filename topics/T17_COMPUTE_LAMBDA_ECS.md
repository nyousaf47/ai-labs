# T17 — Compute: Lambda, API Gateway, ECS

Status: DRAFT. Refreshed before the topic starts.

**Goal:** run the T03 FastAPI app on AWS two ways, serverless and container, and know when to pick each. Explain compute choices in an interview.

**Cost rule:** build and test the container locally first. Apply on AWS only to check it works, then `terraform destroy` the same day.

## 1. Learn (1.5 h)

Read only the parts named.

- AWS Lambda: "How Lambda compute primitives compare": https://docs.aws.amazon.com/lambda/latest/dg/welcome.html
- Lambda with a container image: "Requirements", "Using an AWS base image for Lambda", "Runtime interface clients": https://docs.aws.amazon.com/lambda/latest/dg/images-create.html
- API Gateway HTTP APIs: the overview and "Protect your HTTP APIs": https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api.html
- ECS on Fargate: "Task definitions", "Service load balancing": https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html

## 2. Build (3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `17-compute/`; Terraform in the product repo's `infra/`.

1. `Dockerfile` for the T03 app. Run it locally; call `/health` and `/triage`.
2. Lambda: package the app as a Lambda container image, push it to ECR, put an HTTP API in front. Call `/triage` through the API URL.
3. The Groq key goes in a secret or parameter (no key in the image or Terraform files). Lambda reads it at start.
4. Note cold start time and the streaming endpoint: does `/chat/stream` work through API Gateway? Write down what you find.
5. ECS: the same image as a Fargate service in the T16 VPC. Note what extra parts it needs (cluster, task definition, load balancer) and their cost before applying.
6. Comparison table: setup effort, cold start, streaming, cost when idle, cost at 1,000 requests a day.
7. `terraform destroy` and check the budget.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`17-compute/README.md` (spoken, section by section):
- the two ways you ran the app, with a picture of each
- where the API key lives and how the app gets it
- your comparison table
- which one you would pick for this support agent, and why

## 4. Interview prep (45 min)

**Terms:** serverless, Lambda, cold start, container image, ECR, API Gateway, ECS, Fargate, task definition, load balancer, Secrets Manager, Parameter Store.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. Lambda or containers for an AI API: how do you choose?
2. What is a cold start, and how do you reduce it?
3. How do you stream LLM answers from AWS to the user?
4. How do you give a running app its API keys safely?
5. How does each option scale, and what does it cost when idle?

## 5. Exam practice (45 min)

Domains 2 and 3: Lambda, API Gateway, ECS and scaling questions in Skill Builder. Note every wrong answer and why.

## Done when

- [ ] `17-compute/` pushed; no key or account id in any commit
- [ ] App answered through API Gateway + Lambda; ECS tried or its cost written down
- [ ] Everything destroyed; budget checked
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T17 written (`notes/T17_COMPUTE_LAMBDA_ECS.md`)
