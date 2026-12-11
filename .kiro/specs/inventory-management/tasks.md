# Tasks: Intelligent Inventory, Loans, and Traceability Management System

Tasks are ordered by dependency. Complete each group before moving to the next.

---

## Phase 1 — Project Setup

- [ ] 1. Initialize repository structure (frontend, backend, shared types if applicable)
- [ ] 2. Configure database (schema migrations for `users`, `items`, `movements`, `loans`)
- [ ] 3. Configure environment variables (DB connection, JWT secret, port)
- [ ] 4. Implement basic health-check endpoint (`GET /health`)

---

## Phase 2 — Authentication (HU-09)

- [ ] 5. Create `users` table seed with at least one admin, one warehouse manager, and one instructor
- [ ] 6. Implement `POST /auth/login` — validate credentials, return JWT token
- [ ] 7. Implement `POST /auth/logout` — invalidate session / blacklist token
- [ ] 8. Add auth middleware that verifies JWT and attaches user + role to request context
- [ ] 9. Build login screen (form + error display)

---

## Phase 3 — Item Registration and Query (HU-01, HU-02, RQ-01, RQ-02)

- [ ] 10. Implement `POST /items` — validate required fields (name, category, location, quantity, status), reject duplicates
- [ ] 11. Implement `GET /items` — support query params: `name`, `location`, `category`
- [ ] 12. Implement `GET /items/:id` — return full item detail
- [ ] 13. Implement `PATCH /items/:id` — update editable fields
- [ ] 14. Build item list view with search and filter controls (PA-01, PA-05)
- [ ] 15. Build item registration form with client-side and server-side validation

---

## Phase 4 — Stock Movements (HU-06, HU-07, RQ-03)

- [ ] 16. Implement `POST /movements/entry` — record INGRESO, increment stock, insert movement row in same transaction
- [ ] 17. Implement `POST /movements/withdrawal` — validate stock ≥ requested quantity (RN-06), record SALIDA, require authorizer (RN-03)
- [ ] 18. Build entry form (item selector, quantity, origin, responsible user)
- [ ] 19. Build withdrawal form (item selector, quantity, cohort/ficha, purpose, requester, authorizer)

---

## Phase 5 — Loan Management (HU-03, HU-04, RQ-04, RQ-05)

- [ ] 20. Implement `POST /loans` — validate item status is "Disponible" (RN-02), validate return date ≥ loan date, set item status to "Prestado", insert PRESTAMO movement
- [ ] 21. Implement `GET /loans` — support filter by status (pending) and item
- [ ] 22. Implement `PATCH /loans/:id/return` — record return condition, insert DEVOLUCION movement, update item status (Disponible or Dañado), close loan (RN-04)
- [ ] 23. Build loan registration form (item, receiver, deliverer, authorizer, planned return date)
- [ ] 24. Build return form (loan selector, actual return date, condition, observations)
- [ ] 25. Build pending loans list view

---

## Phase 6 — Traceability (HU-05, RQ-06)

- [ ] 26. Implement `GET /items/:id/movements` — return all movements ordered by `occurred_at` desc, including type, quantity, user, date, time, and notes
- [ ] 27. Build traceability view per item — timeline or table of all movements (PA-04)

---

## Phase 7 — Dashboard and Reports (HU-08, RQ-07)

- [ ] 28. Implement `GET /dashboard` — return: items by location count, pending loans count, overdue loans count, low-stock items
- [ ] 29. Implement `GET /reports/consumptions` — return CSV of SALIDA movements with item, quantity, cohort, date, responsible user (PA-06)
- [ ] 30. Build dashboard view — cards/charts for each KPI
- [ ] 31. Add CSV download button to consumption report

---

## Phase 8 — AI Feature (RQ-09)

- [ ] 32. Choose AI feature: natural-language inventory search, consumption prediction, or overdue-risk alert
- [ ] 33. Implement chosen AI feature backend (LLM call or ML model)
- [ ] 34. Integrate AI feature into the UI with clear labeling

---

## Phase 9 — Validation and Polish

- [ ] 35. Verify all acceptance tests pass (PA-01 through PA-06)
- [ ] 36. Verify all business rules are enforced (RN-01 through RN-06)
- [ ] 37. Add loading states and error messages to all forms
- [ ] 38. Smoke-test the full flow: register item → loan → return → view traceability → export report
