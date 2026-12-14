# LITTLEBITES Repository Instructions

## 1. Mandatory project context

Before planning, reviewing, or changing code, read `LITTLEBITES_MASTER_REFERENCE.md` in full. It is the single source of truth for product vision, architecture, current baseline, safety boundaries, and roadmap.

If the repository contains a newer approved version of that document, use the repository version. Do not rely on old chat context when the current code or master reference says otherwise.

## 2. Product goal

LITTLEBITES is intended to become a practical MPASI recommendation and food-response monitoring application for parents and caregivers in Indonesia, not merely a classroom prototype. Development must move in stages: academic prototype, clinically reviewed limited pilot, then public-use readiness.

The system is an evidence-informed decision-support and education tool. It is not a doctor, diagnostic device, or substitute for a pediatrician, allergist, or dietitian.

## 3. Non-negotiable medical and recommendation rules

- A caregiver's report of symptoms is an observation or suspected trigger, not a confirmed food-allergy diagnosis.
- Keep separate concepts for exposure history, observed response, clinician-reported/confirmed diagnosis, allergen relationship, and recommendation eligibility.
- Never infer allergy or cross-reactivity from nutritional similarity, TF-IDF, Cosine Similarity, food names, or broad food categories.
- Nutrition Cosine Similarity may rank nutritional alternatives only. It must never decide allergy risk.
- Allergen relationships must come from traceable allergen/protein information and clinical evidence reviewed by qualified people. Protein homology or sensitisation alone does not prove a clinical reaction in an individual child.
- Do not automatically block every food in a broad category because one food caused a reported reaction. For example, do not block every item whose name starts with `Ikan` merely because a caregiver reported a reaction to one fish.
- A confirmed trigger allergen may be excluded according to the documented clinical advice and the exact ingredient/form involved.
- A possible cross-reactive food without individual clinical assessment should be marked for review, not labelled as certainly unsafe. Do not automatically remove foods that the child has already tolerated.
- Use `Tercatat tanpa reaksi` for caregiver logs with no observed symptoms. Do not display this as `aman 100%` or as a medical guarantee.
- Use `Layak dipertimbangkan untuk dicoba` for a new food only after the available age, developmental readiness, texture, choking, preparation, hygiene, and allergen checks pass. This label is not a guarantee of safety.
- If information is incomplete or contradictory, request clarification or return `REVIEW`; do not guess.
- Red-flag symptoms must interrupt ordinary recommendations and show clear instructions to seek emergency medical care. Do not wait for a generative AI response.
- Never recommend an unsupervised home food challenge or reintroduction of a suspected trigger.
- Generative AI may explain validated system results and cited sources. It must never override `BLOCK`, `REVIEW`, emergency handling, or clinical limitations.

## 4. Engineering workflow

1. Inspect the live repository and the exact files involved before proposing or editing code.
2. Read related models, schemas, endpoints, services, and tests before changing a module.
3. Clearly distinguish existing functionality, required improvements, and roadmap targets.
4. Preserve working architecture and behavior. Do not add frameworks, tables, algorithms, or features outside the approved roadmap without explaining the need and requesting approval.
5. Make one focused change at a time. Do not perform broad rewrites without a demonstrated technical reason.
6. Before implementation, state the issue, root-cause evidence, files to change, intended behavior, and tests.
7. After implementation, run relevant unit, integration, API, and regression tests. Report actual command output and unresolved failures. Do not claim completion based only on successful compilation.
8. Do not commit, push, deploy, alter remote state, or handle secrets unless the user explicitly asks.
9. Do not include real child or caregiver personal/health data in public demonstrations. Use synthetic demo data.
10. Prefer Indonesian explanations and concise, actionable handoffs.

## 5. Current development priority

Follow the phase order in `LITTLEBITES_MASTER_REFERENCE.md`. The recommendation and safety foundation takes priority over cosmetic changes or new features. In particular, verify the current implementation of `backend/main.py`, `backend/app/personalized_recommender.py`, `backend/app/safety_validator.py`, `backend/app/rule_engine.py`, the database models/schemas, and the corresponding frontend response handling before changing recommendation behavior.
