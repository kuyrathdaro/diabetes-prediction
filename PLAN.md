# Plan

## Done

- [x] Move the backend to Python 3.14 and current stable libraries
- [x] Add guide files for coding agents
- [x] Update to Nuxt 4 and current Node packages, and clear all known vulnerabilities
- [x] Redesign the interface: grouped form, risk percentage, contributing factors, history cards, dark mode
- [x] Fix blocked decimals, lost history, hidden errors, failing tests, the lockfile, the Docker API setting and the privacy page
- [x] Secure the API: training is a command, value limits, allowed origins, no internal error text
- [x] Add a second model from the CDC survey, with its own form and no blood test
- [x] Separate the web API from the model code, with repeatable training and evaluation
- [x] Admin page, step one: login, training, comparing and switching model versions
- [x] Admin page, step two: choosing the algorithm, and which options visitors see
- [x] Separate inference from training, load each model once, and add a health check
- [x] Postgres for model versions, settings, sign-ins, activity and daily counts, with a one-command Docker setup and a demo mode
- [x] Catch more diabetic cases with lab results, by lowering the cut-off from 50% to 35%
- [x] Browser tests in the project, and every check run by GitHub on each pull request
- [x] BMI calculator and "what if" sliders
- [x] Accuracy by age and sex, for every version

## Proposed, awaiting the owner's approval

- [ ] Help the survey model warn more young adults: it finds few cases under 35, because of its single cut-off
- [ ] Treat zeros as missing when training
