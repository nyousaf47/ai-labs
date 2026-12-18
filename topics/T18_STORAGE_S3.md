# T18 — Storage: S3

Status: DRAFT. Refreshed before the topic starts.

**Goal:** store the help articles and app files in S3 safely, and load them into the app from there. Explain S3 security and storage classes in an interview.

## 1. Learn (1 h)

Read only the parts named.

- S3 security best practices: "Disable access control lists (ACLs)", "Enforce encryption of data in transit", "Enable S3 Versioning", block public access: https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html
- S3 storage classes: "Comparing the Amazon S3 storage classes": https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html

## 2. Build (2–3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `18-s3/`; Terraform in the product repo's `infra/`.

1. Terraform: a private bucket with block public access, ACLs off, encryption, versioning on, a policy that denies non-HTTPS requests.
2. Upload the T04 help articles under `docs/`. Change one and see both versions.
3. A lifecycle rule: old versions move to a cheaper class, then expire.
4. Update `ingest.py` (T04) to read articles from S3 instead of the local folder. The app's role gets read-only access to `docs/` only (T15 policy skills).
5. A pre-signed URL that lets someone download one file for 5 minutes. Check it stops working.
6. Event idea for T20: note which S3 event would start re-ingesting when an article changes.
7. `terraform destroy` (empty the bucket first) and check the budget.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`18-s3/README.md` (spoken, section by section):
- how the bucket is locked down, rule by rule
- versioning and the lifecycle rule
- how the app reads from S3 with only the access it needs
- what a pre-signed URL is for

## 4. Interview prep (45 min)

**Terms:** bucket, object, bucket policy, block public access, encryption at rest, versioning, lifecycle rule, storage class, pre-signed URL, S3 event notification.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. How do you make sure an S3 bucket is never public by mistake?
2. How would you store documents for a RAG system on AWS?
3. Which storage class would you use for old chat logs, and why?
4. How do you let a user download a private file without making it public?

## 5. Exam practice (45 min)

Domains 1 and 4: S3 security and storage class questions in Skill Builder. Note every wrong answer and why.

## Done when

- [ ] `18-s3/` pushed; no key or account id in any commit
- [ ] Ingest reads from S3 with a read-only role
- [ ] Bucket destroyed; budget checked
- [ ] 4 questions answered out loud and checked against the model answers
- [ ] Notes for T18 written (`notes/T18_STORAGE_S3.md`)
