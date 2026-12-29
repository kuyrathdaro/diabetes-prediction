# Changelog

All notable changes to this project will be documented in this file.

---

## [Unreleased]

### Added
- AGENTS.md, CLAUDE.md, GEMINI.md and PLAN.md

### Changed
- Backend moved to Python 3.14 with current stable, pinned dependencies. Retrain any existing model: files saved by an older scikit-learn may not load correctly

---

## [1.1.0] - 2025-06-20

### Added
- Demo GIF added to README.md
- "Reset" button added to the prediction form

### Changed
- Update README.md

---

## [1.0.1] - 2025-06-17

### Change
- Update README.md

---

## [1.0.0] - 2025-05-27

### Added
- Initial release of Diabetes Prediction app
- FastAPI backend for diabetes prediction using PIMA Diabetes Dataset
- Nuxt 3 frontend with:
  - Prediction input form
  - Result display with badge styles
  - IndexedDB-powered local prediction history
  - History table with Nuxt UI
  - Clear history functionality
- Docker support for both frontend and backend
- Documentation and setup instructions