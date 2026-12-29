# Plan

## Done

- [x] Move the backend to Python 3.14 and current stable libraries
- [x] Add guide files for coding agents

## Proposed, awaiting the owner's approval

### 1. Interface

- [ ] Accept decimals (BMI `33.6` cannot be submitted today)
- [ ] Top bar, teal palette and dark mode; form and result side by side on desktop, stacked on phones
- [ ] Grouped form with units, typical ranges, inline errors and an example button
- [ ] Optional skin thickness and insulin (needs the missing-value work below)
- [ ] Risk percentage and contributing factors instead of a "Diabetic" badge
- [ ] History that shows the result first, fits phones, and supports single-entry delete
- [ ] Always-visible disclaimer that states who the data covers

### 2. Backend and model

- [ ] Treat zeros in glucose, blood pressure, skin thickness, insulin and BMI as missing
- [ ] Return a calibrated probability and the contributing factors
- [ ] Catch more diabetic cases, accepting more false alarms
- [ ] Validate input ranges
- [ ] Load the model once and report clearly when it is not trained
- [ ] Replace the public `/train-model` endpoint with a command

### 3. Cleanup

- [ ] Fix the two failing backend tests
- [ ] Regenerate `package-lock.json` so `npm ci` works on Linux
- [ ] Fix the README start command and the Docker API setting
- [ ] Stop hiding frontend errors
- [ ] Correct the privacy page: history is stored in the browser
- [ ] Replace the repeated form fields with one component

## Open question

- Update the Node.js packages too?
