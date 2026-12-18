# T19 — Databases: Aurora + pgvector, DynamoDB

Status: DRAFT. Refreshed before the topic starts.

**Goal:** move the pgvector database to Aurora PostgreSQL, and keep chat sessions in DynamoDB. Explain how to choose a database in an interview.

**Cost rule:** Aurora serverless with scaling to zero (auto pause). Check its cost on the Free plan credits before applying. Destroy the same day.

## 1. Learn (1.5 h)

Read only the parts named.

- Aurora serverless: "How Aurora serverless works", "Requirements and limitations", "Scaling to Zero ACUs with automatic pause and resume": https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2.html
- Aurora PostgreSQL with pgvector: "Connecting to a database and installing pgvector", "Setting up database objects and privileges", "Create a secret in Secrets Manager" (also used again in T24): https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/AuroraPostgreSQL.VectorDB.html
- DynamoDB: "Characteristics of DynamoDB", "DynamoDB use cases", "DynamoDB pricing": https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Introduction.html

## 2. Build (3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `19-databases/`; Terraform in the product repo's `infra/`.

1. Terraform: Aurora PostgreSQL serverless in the T16 private subnets, `db` security group, minimum capacity 0 with auto pause. Password in Secrets Manager, not in code.
2. Connect (from the app running in AWS, or a short-lived way you can explain), run `CREATE EXTENSION vector`, and run the T04 ingest against Aurora.
3. Run the T12 retrieval evals against Aurora. The scores must match local PostgreSQL.
4. DynamoDB table `sessions`: partition key `customer_id`, sort key `timestamp`, on-demand mode, TTL to delete old items.
5. Save each chat turn of `/chat` to DynamoDB, and read the last 10 turns back.
6. Table: what goes in Aurora vs DynamoDB, and why.
7. `terraform destroy` and check the budget.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`19-databases/README.md` (spoken, section by section):
- Aurora serverless: how it scales and pauses, and what it cost you
- the same evals, local vs Aurora
- the DynamoDB key design and TTL
- which data goes where

## 4. Interview prep (45 min)

**Terms:** relational database, NoSQL, Aurora, serverless capacity (ACU), read replica, Multi-AZ, DynamoDB, partition key, sort key, on-demand capacity, TTL.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. When would you use DynamoDB instead of PostgreSQL?
2. How would you store vectors on AWS, and why Aurora with pgvector?
3. How do you design a DynamoDB key for chat history?
4. How do you make a database highly available on AWS?
5. Where do you keep database passwords?

## 5. Exam practice (45 min)

Domains 2, 3 and 4: RDS, Aurora and DynamoDB questions in Skill Builder. Note every wrong answer and why.

## Done when

- [ ] `19-databases/` pushed; no password, key or account id in any commit
- [ ] Evals match on Aurora; chat turns saved in DynamoDB
- [ ] Everything destroyed; budget checked
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T19 written (`notes/T19_DATABASES_AURORA_DYNAMODB.md`)
