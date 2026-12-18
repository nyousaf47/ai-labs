# T29 — Kubernetes basics

Status: DRAFT. Refreshed before the topic starts.

**Goal:** run the support agent on a local Kubernetes cluster, and explain pods, deployments, services and scaling in an interview.

**Cost rule:** kind on the Mac only. EKS is read about, not created (it is charged).

## 1. Learn (1.5 h)

Read only the parts named.

- Kubernetes overview: "Why you need Kubernetes and what it can do", "What Kubernetes is not": https://kubernetes.io/docs/concepts/overview/
- Kubernetes basics tutorial: the six modules (create, deploy, explore, expose, scale, update): https://kubernetes.io/docs/tutorials/kubernetes-basics/
- kind quick start: "Installation" (`brew install kind`), "Creating a Cluster", "Loading an Image Into Your Cluster", "Deleting a Cluster": https://kind.sigs.k8s.io/docs/user/quick-start/
- Secrets: "Uses for Secrets", "Using Secrets as environment variables", "Information security for Secrets": https://kubernetes.io/docs/concepts/configuration/secret/
- Horizontal Pod Autoscaling: "How does a HorizontalPodAutoscaler work?": https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/
- Amazon EKS: "Amazon EKS: Simplified Kubernetes Management", "Amazon EKS Pricing": https://docs.aws.amazon.com/eks/latest/userguide/what-is-eks.html

## 2. Build (3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `29-kubernetes/`.

1. Create a kind cluster. Load the T17 app image into it.
2. `k8s/`: a Deployment (2 replicas) and a Service for the app; a Deployment for PostgreSQL with pgvector (for learning only).
3. The Groq key as a Secret, read as an environment variable. Never commit the Secret file with a real key.
4. Readiness and liveness probes on `/health`. Kill a pod and watch it come back.
5. Rolling update: change the image tag and watch old pods replaced. Roll back.
6. HPA on CPU (with metrics-server). Send load and watch it scale.
7. Delete the cluster.

Build in small pieces and explain each file out loud before committing.

## 3. Explain (30 min)

`29-kubernetes/README.md` (spoken, section by section):
- pod, deployment, service, with your files as examples
- what happened when you killed a pod and rolled out a new version
- how the key reaches the app, and why a Secret is not encrypted by default
- Kubernetes vs ECS (T17): when you would pick each

## 4. Interview prep (45 min)

**Terms:** Kubernetes, cluster, node, pod, deployment, replica, service, Secret, ConfigMap, probe, rolling update, HPA, EKS, kind.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. What problems does Kubernetes solve?
2. Pod vs deployment vs service?
3. How does Kubernetes keep an app running when a pod fails?
4. Kubernetes or ECS for an AI app on AWS?
5. How would you scale an LLM API on Kubernetes, and what does CPU scaling miss?

## Done when

- [ ] `29-kubernetes/` pushed; no key in any commit
- [ ] App ran on kind with probes, a rollback and HPA scaling
- [ ] Folder README written
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T29 written (`notes/T29_KUBERNETES_BASICS.md`)
