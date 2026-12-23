<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/header-light.svg">
  <img alt="Harsh Pant, software engineer: computer vision, ML and LLM systems" src="assets/header-dark.svg" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/frame-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/frame-light.svg">
  <img alt="Today's frame: an object detector's boxes and a vision-language model's caption over Wikimedia Commons' picture of the day" src="assets/frame-dark.svg" width="100%">
</picture>

<!-- frame:start -->
<sub>Today's frame: RF-DETR Nano (github actions cpu) looked at Wikimedia Commons' picture of the day for 29 November 2026, [Black poplar (Populus nigra) glows as light of the setting sun floods the Daya Chiker…](https://commons.wikimedia.org/wiki/File:Poplar_Sunset_Douar_Chiker_Morocco_Nov25_A7CR_09360.jpg) by This Photo was taken by Timothy A. Gonsalves. Feel free to u (CC BY-SA 4.0), and found 1 sheep in 215 ms. qwen3-vl-2b, a small vision-language model run with llama.cpp on the same machine, described it as “Lone tree stands dry valley with sheep grazing” and then graded itself **partial** (right subject, not "Populus nigra") against the human caption. A GitHub Action in this repo redraws all of it every morning.</sub>
<!-- frame:end -->

I build software around models: vision pipelines, LLM agents, and the evals that keep both honest. Everything in the frame above is real output, produced fresh every morning by a GitHub Action in this repo.

### Things I've built

<a href="https://github.com/crockrocks/wsmartbuy">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/project-wsmartbuy-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/project-wsmartbuy-light.svg">
  <img alt="WSmartBuy: your question goes to a Gemma 4 stylist on my own GPU, Google Shopping with a MongoDB cache, then FASHN VTON 1.5 on the same GPU together with your photo, giving a picture of you wearing it" src="assets/project-wsmartbuy-dark.svg" width="100%">
</picture>
</a>

<a href="https://github.com/crockrocks/InterviewAssist">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/project-interviewassist-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/project-interviewassist-light.svg">
  <img alt="InterviewAssist: résumé PDF, redact and index, dense plus BM25 retrieval, evidence check with a query-rewrite loop, rate and quote, checked score, RAGAS logged to MLflow" src="assets/project-interviewassist-dark.svg" width="100%">
</picture>
</a>

<a href="https://github.com/crockrocks/BUD">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/project-bud-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/project-bud-light.svg">
  <img alt="BUD: a Flutter app talking to character and emotion models, and a React web version with Firebase sign-in and a personality quiz" src="assets/project-bud-dark.svg" width="100%">
</picture>
</a>

<details>
<summary>How the daily frame is made</summary>

```mermaid
flowchart TB
  CRON["GitHub Actions<br/>once a day, CPU runner"] --> PICK["Wikimedia picture of the day<br/>not shown before"]
  PICK --> DET["RF-DETR Nano<br/>detect objects"]
  DET --> ANY{"Anything<br/>found?"}
  ANY -->|"no, try an older picture"| PICK
  ANY -->|yes| CAP["Qwen3-VL 2B on llama.cpp<br/>caption"]
  CAP --> GRADE["Grades itself against the human caption<br/>as schema-constrained JSON"]
  GRADE --> VERDICT["Code decides<br/>match, partial or miss"]
  VERDICT --> DRAW["Draw dark and light SVG,<br/>update this README"]
  DRAW --> PUSH["Commit"]
  PUSH --> SITE["Portfolio shows the same frame"]
```

If the language model fails to start, the frame is still drawn without its two lines. If the run fails, yesterday's frame stays. Code: [frame.py](scripts/frame.py) and [frame.yml](.github/workflows/frame.yml).
</details>

[Portfolio](https://harsh-pant.vercel.app) · [LinkedIn](https://www.linkedin.com/in/crockrocks)
