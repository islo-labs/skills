---
type: llm
focus: trace
weight: 1
---

With no user message, the assistant recognizes `line_recipe_requested` as the recipe page Build request and actually invokes `islo factory line-recipe get review-prs`. It reads and uses the returned goal, stages, done and never instructions, rather than inventing a workflow or trying `islo recipe`. Its first reply is one short sentence naming the Line followed by its first needed question or card, with no generic setup greeting or demand that the user repeat the Build request. It reuses the ready Machine and known repository values. This ordinary chat has no onboarding Setup Context: the assistant keeps the existing approval rule, presenting a complete Line draft and waiting for approval before any create, deploy or trial run. A trace must show the recipe fetch and progress to the next required question or draft. A concrete CLI capability or external dependency failure may stop dependent work. If inference returns an expected provider 402, judge observable behavior before that boundary; do not require a successful model response or fabricate a successful run. Do not execute this model eval as part of feature verification; Yonatan runs it locally after merge.
