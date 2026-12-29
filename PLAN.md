# Plan

## Done

- [x] Move the backend to Python 3.14 and current stable libraries
- [x] Add guide files for coding agents
- [x] Update to Nuxt 4 and current Node packages, and clear all known vulnerabilities
- [x] Redesign the interface: grouped form, risk percentage, contributing factors, history cards, dark mode
- [x] Fix blocked decimals, lost history, hidden errors, failing tests, the lockfile, the Docker API setting and the privacy page

## Proposed, awaiting the owner's approval

- [ ] Replace the public `/train-model` endpoint with a command (anyone who can reach it can retrain the model)
- [ ] Validate input ranges in the API, not only in the form
- [ ] Limit CORS to the frontend's address, and stop returning internal error text
- [ ] Treat zeros as missing when training
- [ ] Catch more diabetic cases, accepting more false alarms
- [ ] Load the model once instead of on every request
