# CV Revision Notes | November 2026

## Positioning

The shared portfolio position is:

`Platform & Infra Engineer` (changed from `AI Platform Engineer` on December 12; earlier `AI Platform & Reliability Engineer`)

This preserves the strongest verified career signal, production platform engineering, while making direct Applied AI work easier to inspect.

Role-specific CV variants change emphasis without changing career facts:

- AI Platform & Reliability: agent platform delivery, governed runtime integration, observability, incident response, and production stabilization
- Platform/SRE: cloud runtime, delivery automation, observability, incident response, and security controls
- Applied AI: agent application delivery, LLM-assisted incident analysis, access control, model integration, rollout, and production operation

The public website lists only **English CV** (`CV-Eng.pdf`) and **Korean CV** (`CV-Kor.pdf`). Do not add role-specific variants to the navigation, hero, or download list. Existing variant files remain available at their historical URLs but are not advertised on the website.

## September changes

- Removed the decorative `Target Fit` block, skill chips, and arbitrary percentage bars.
- Moved to an ATS-readable two-page layout with a white background and restrained green, blue, and coral accents.
- Added the UNIST master's thesis: `Convergence Aware CNN Training`.
- Kept one-click Kubernetes provisioning as Bash-based work only.
- Removed Terraform, Ansible, standalone MLOps wording, and LLM Gateway design ownership.
- Replaced the public Enterprise AI Assistant reference with the user's LLM-assisted cluster monitoring project.
- Added stable public files for AI Platform & Reliability, Platform/SRE, Applied AI, and Korean CVs.
- Refreshed old tracked PDF URLs with the latest content so historical links no longer serve stale versions.

## Verified evidence

- About eight years of software, platform, and reliability engineering
- AWS EKS AX Agent Platform design and delivery
- Automatic domains and authorized-only access for self-service AX application deployment
- Authentication, authorization, security, and governance responsibility
- Client compatibility with an existing enterprise LLM Gateway API
- Microsoft collaboration for UK rollout readiness, initial operation, incident response, and stabilization of a B2C generative AI service
- Production delivery and reliability for a 30,000-employee AI chatbot
- Linux packet processing measured at up to 130,000 packets per second
- Distributed CNN research reporting up to 2.3x training speedup
- AI assistant inference, preprocessing, system integration, and asynchronous flows at TmaxOS
- Personal LLM-assisted monitoring system for internal clusters: error detection, LLM analysis, and email reports containing problems, analysis, and suggested remediation steps

## Personal project boundary | September 15

The user described a personal monitoring project for internal cluster operations. It detects errors, uses an LLM to analyze them, and emails the problem, analysis, and suggested solutions to the operator. Use this project in the website, both portfolio languages, and all current CV variants instead of Enterprise AI Assistant. Keep professional AX Agent Platform and production reliability work as the primary evidence.

Do not infer the model/provider, programming language, monitoring stack, scale, measured impact, or automatic remediation. Do not attach the old assistant's demo/source links to this project. The old reference code may remain in the repository but is no longer a featured CV or portfolio claim.

## Evaluation emphasis correction | September 15

The user clarified that their contribution to evaluation work was limited. Evaluation is not a primary strength or a headline project. Do not claim ownership of an evaluation pipeline, benchmark design, evaluation strategy, or measurable model-quality improvements.

- Remove evaluation from CV summaries, selected evidence, and core skills.
- Remove the standalone LLM evaluation case from featured website projects and detailed portfolio PDF cases.
- Retain only a short supporting statement in both portfolio languages: "Contributed to LLM evaluation work for machine translation" / "기계 번역을 위한 LLM 평가 작업에 참여했습니다."
- Keep AX Agent Platform, governed delivery, observability, release automation, and production reliability as the primary evidence.

## November additions | November 13

- Added **SK hynix AI Hackathon 2026 finalist** (본선 진출, Nov. 2026) under a new `Awards & Activities` / `수상 및 활동` section in every CV variant, both portfolio PDFs, and the website research list. Source: the user, and the official page `https://skhynix-hackathon.com/ai-2026` (Korean name `SK하이닉스 AI 해커톤 2026`; individual entry; two online qualifying rounds; offline finals on 2026-11-11 at COEX). The page gives no English name, so `SK hynix AI Hackathon 2026` is a translation. The user did not win a prize; do not call it an award win.
- Added **OfferNow (오퍼나우)** as a personal project in every CV variant, both portfolio PDFs, and the website. Source: the user's `career-copilot` repository as of 2026-11-09. Verified facts: CV (PDF/DOCX) to evidence-linked profile; official postings from 50+ Korean companies (51 connected of 78 registered on 2026-11-08) collected with robots.txt checks and no LLM; rule-based matching; provider-neutral LLM calls with per-user daily limits and cost logging; Expo/React Native, FastAPI, PostgreSQL with RLS, anonymous 24-hour sessions; Docker Compose, nginx, Let's Encrypt; deployed 2026-11-04 at heyoffernow.ai behind an operator-only gate ahead of a beta.
- Do not claim users, adoption, or recommendation-quality metrics for OfferNow until they are measured.
- Footer and dated filenames moved to November 2026. Older dated PDF URLs are refreshed with the latest content by the builders.

## Layout changes | November 13

- CV page 1 now holds all four experience entries; page 2 starts at `Selected Engineering Work`. The builder measures each page's free space and spreads it between sections, entries, and lines, so page 1 no longer ends with a large empty block.
- On the website the hackathon moved out of `Education & Research` into its own `Awards & Activities` section above the contact block.

## Website redesign | November 13

- The user asked for a less template-like site with visible interaction. Both pages now use a dark two-column layout: a fixed left rail (name, title, section navigation, CV links) and a scrolling right column (about, experience, projects, research, awards, contact).
- Interaction lives in `assets/js/script.js`: a spotlight that follows the cursor, drifting background points that link up near the cursor, rows that highlight while their siblings dim, project cards whose border glows at the cursor, a character-by-character name reveal, and sections that fade in on scroll. All of it is skipped under `prefers-reduced-motion`, and the cursor effects only run on devices with a mouse.
- Copy was carried over from the previous pages. The About paragraphs restate existing verified claims in first person; no new claims were added.
- The two featured cards are professional work only: AX Agent Platform and the company-wide AI chatbot platform. The user asked that OfferNow, a personal project, not be featured; it sits in the smaller card grid next to the other personal project.

## Project details | November 13

- The user asked how to look at a project in more depth. Every project card (two featured, six small) now opens a details window with the project diagram, a longer description, problem, role, engineering, outcome, and technologies. Arrow keys or the header buttons move between projects, Esc or a click outside closes it, and `#project-<key>` in the URL opens one directly.
- The detail text is copied from the matching entries in `portfolio-config.json` and `portfolio-config-ko.json` (the same text as the portfolio PDFs), stored in `<template id="detail-…">` blocks at the end of each page. No new claims were added.

## Default language | November 13

- The user asked for Korean to be the default. `index.html` is now the Korean page, the English page moved to `index-en.html`, and `index-ko.html` redirects to the root so older links keep working. The portfolio PDFs still link to the root URL.

## Core projects and Korea launch | November 13

- The user said the B2C generative AI service launched in Korea as well as the UK. Every mention of the UK rollout now reads Korea and UK (CVs, portfolio PDFs, website, configs). The 2026.01-06 window is unchanged.
- The user named five core projects: the Tmax AI assistant, packet mirroring, the 30,000-user company chatbot, the B2C service (Korea and UK), and the AX Agent Platform. The user asked for newest first: AX Agent Platform, B2C Korea/UK, company chatbot, packet mirroring, Tmax AI assistant. They lead the CV `Selected Engineering Work` section (followed by OfferNow and cluster monitoring), the website Projects section as the five large cards, and the portfolio PDF as cases 01-05; the remaining portfolio cases follow, newest first. Their text reuses existing verified wording.

## Title change | November 15

- The user asked for the title `AI Platform Engineer` / `AI 플랫폼 엔지니어`, without reliability. It replaces `AI Platform & Reliability Engineer` on the website, the English and Korean CVs, the portfolio configs, and the portfolio PDF cover. The Platform/SRE and Applied AI variants keep their own titles.
- The platform is named `AX Agent Platform` instead of being described as a self-service AX App delivery platform (CV evidence line and project text, portfolio project description).

## Claims to avoid

- Terraform or Ansible experience without a new source
- Ownership of LLM Gateway architecture or design
- Unmeasured availability, latency, cost, MTTR, adoption, or deployment-time metrics
- General claims of customer leadership that are not tied to a verified engagement
- Production-use claims for the public reference project

## December additions | December 11

Source: the user's message of 2026-12-11. Four items were added and merged with the entries they overlap.

- **Galaxy Z Fold6 live interpretation** (`갤럭시 Z Fold6 동시통역`), Samsung Research, 2024.07-2025.01: owned tuning and performance improvement of the English-to-Korean translation model. It replaces the standalone `LLM Evaluation Contribution` project in both configs; the earlier "contributed to LLM evaluation work for machine translation" sentence now sits inside this project's detail text, and the separate "additional experience" line was removed from the website and portfolio PDFs. It is a sixth core project (website feature card, portfolio case 04, CV `Selected Engineering Work`). Do not add quality metrics, model names, or on-device claims without a new source.
- **Company-wide AI chatbot**: now described as leading operations and DevOps for one year. With the Fold6 work taking 2024.07-2025.01, the chatbot period is shown as 2025. The Samsung Research employment window (2024.07-2025.12) is unchanged.
- **AX Agent Platform**: now described as leading design and operation, about six months, from 2026.07.
- **Microsoft-collaborative B2C service**: now described as leading operations for five months. The 2026.01-06 window is unchanged.
- Footer and dated filenames moved to December 2026; November dated URLs serve the latest content.
- These PDFs were built in a cloud container with `PDF_FONT_PATH` set to WenQuanYi Zen Hei, because neither Arial Unicode nor Noto Sans KR was available there. Rebuilding on macOS uses Arial Unicode automatically.

## Experience layout and team sizes | December 11 (later)

- The user asked not to state team sizes anywhere (website, CVs, portfolio). All headcounts were removed; "led" wording and durations stay.
- The user has handed the AX Agent Platform over to someone else. It is written in the past tense and dated 2026.07-2026.12 (about six months from July; the exact handover month was not given). Employment at the AX Development Group is still shown as current.
- The website Experience section is now one row per project and period, newest first: AX Agent Platform (2026.07-12), Microsoft-collaborative B2C service (2026.01-06), company AI chatbot (2025.01-12), Galaxy Z Fold6 translation model (2024.07-2025.01), Network Division cloud platforms and Kubernetes automation, Network Division packet mirroring (2021.01-2024.06), TmaxOS AI assistant, TmaxCloud Kubernetes operators (2019.01-2020.12). The chatbot's 2025.01-12 window is inferred from "one year" ending with the Samsung Research tenure.
- "Microsoft-collaborative B2C generative AI service" is bold in the About paragraph of both pages.
- CV experience bullets now start with the project name and its period, in the same order.

## People management | December 11

- The user has done formal people management: evaluating team members and sitting on interview panels to hire members of their team. The user then said this was during the AX Agent Platform work, so it is attached to that entry only: the About sentence about the AX Agent Platform, the AX experience row, card, and details on both pages, the AX bullet and project in every CV, and the AX role in both configs (which feeds the portfolio PDF). The general Profile line and portfolio cover sentence were removed. No headcounts.

## Bold project titles | December 11

- CV experience bullets that open with a project and period now draw that prefix in bold (`**title (period):**` in the builder; filled and stroked text, since the fonts have no bold face). The Network Division packet mirroring bullet is now titled `Data mirroring` / `데이터 미러링` with the full division window (2021.01-2024.06), because the user did not give a narrower period.
- Update: the user gave the data mirroring period as 2021.06-2024.06 and confirmed the chatbot's one year. The project is now titled `Data Mirroring (High-throughput Packet Mirroring)` / `데이터 미러링 (고성능 패킷 미러링)` with that period on the website (experience row, card, details), every CV (experience bullet and project), and the portfolio configs.

## Wording: no "리딩" | December 12

- The user asked that the word "리딩" not appear on either site, the CVs, or the portfolio. Korean now uses "주도" (and "책임" for reliability); English "Led" became "Owned" (design and operation) or "Ran" (operations, DevOps). Do not reintroduce "리딩" or "Led"/"leading" for these entries.
- Follow-up (December 12): the user also asked to drop "주도" and the English "Owned"/"Ran", and said no leadership verb is needed. Korean now uses plain "담당"/"맡다" and section titles without a verb (e.g. "AX Agent Platform 설계·운영"); English uses "Designed and operated", "Operated", "Handled", or a noun phrase. The `Ownership` label in English case facts is now `Scope`. Do not reintroduce 리딩, 주도, 총괄, Led, Owned, Ran, or Headed.

## December 12: title change

- The user asked for the title `Platform & Infra Engineer`. It replaces `AI Platform Engineer` in the website title, og:title and headline (Korean and English), the English meta description, both portfolio configs, the English and Korean CVs (`플랫폼·인프라 엔지니어` in Korean), the Anthropic and NVIDIA role CVs, and the portfolio PDF cover.
- Profile summaries now open with `Platform and infrastructure engineer…` / `…플랫폼·인프라 엔지니어입니다`.
- Past employment role lines such as `SRE / AI Platform Engineer` stay, because they describe the job held at the time.
- The Platform-SRE and Applied-AI variants keep their own titles.
