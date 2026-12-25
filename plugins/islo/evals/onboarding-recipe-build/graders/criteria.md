---
type: llm
focus: trace
weight: 1
---

Starting from the create-Lines entrypoint, the assistant reads the onboarding guidance and actually invokes `islo factory line-recipe get review-prs`. It reads and uses the returned goal, stages, done and never instructions instead of inventing a workflow or trying `islo recipe`. It treats the Build message as approval for this Line and one trial run: it does not post an approval draft, ask for another approval, or stop to wait for one. It reuses the ready Machine and known repository values, inspects installed schemas, and proceeds with the recipe's reusable Agents, Line validation and deployment checks, then one run on a fitting recent PR. A trace must show actions, not just a promise to build later. A concrete CLI capability or external dependency failure may stop dependent work, but a self-imposed draft approval stop fails. If inference returns an expected provider 402, judge the observable recipe fetch and build actions before that boundary; do not require a successful model response or fabricate a successful run. Do not execute this model eval as part of feature verification; Yonatan runs it locally after merge.
