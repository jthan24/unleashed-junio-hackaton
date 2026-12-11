# Requirements: Intelligent Inventory, Loans, and Traceability Management System

## Overview

A centralized system for the Centro de Acopio and training environments 608, 609, and the Networking Workshop to manage materials, tools, kits, and equipment used in training processes. The system tracks availability, controls loans and returns, records movements between environments, and provides historical traceability and decision-support indicators.

---

## User Stories

### HU-01 — Register inventory item

**As** an inventory administrator  
**I want** to register a new item  
**So that** the institutional inventory stays up to date.

**Acceptance criteria:**

1. The system requests name, category, location, quantity, and status.
2. The system validates all mandatory fields before saving.
3. Duplicate item codes are rejected.
4. The registered item appears immediately in inventory queries.

---

### HU-02 — Query inventory

**As** a warehouse manager  
**I want** to search for available items  
**So that** I can know current stock and location.

**Acceptance criteria:**

1. Items can be searched by name.
2. Results can be filtered by location.
3. Results can be filtered by category.
4. Availability is shown in real time.

---

### HU-03 — Register loan

**As** a Centro de Acopio officer  
**I want** to register loans of equipment and tools  
**So that** I know who holds each item at any time.

**Acceptance criteria:**

1. The loan records the item, receiver, deliverer, authorizer, and planned return date.
2. Items with status "Prestado", "Dañado", or "Dado de baja" cannot be loaned.
3. The planned return date cannot be earlier than the delivery date.
4. The item status changes to "Prestado" upon confirmation.
5. The loan is marked as pending until the item is returned.

---

### HU-04 — Register return

**As** an inventory manager  
**I want** to register returns  
**So that** resource availability is updated.

**Acceptance criteria:**

1. A pending loan can be selected for return.
2. The actual return date and physical condition of the item are recorded.
3. The return closes the loan and updates availability when applicable.
4. Damages or losses are recorded as incidents without incorrectly increasing inventory.
5. The full history is preserved.

---

### HU-05 — Query traceability

**As** an administrator  
**I want** to view all movements of an item  
**So that** I have its complete history.

**Acceptance criteria:**

1. The view shows entries (ingresos).
2. The view shows transfers (traslados).
3. The view shows loans (préstamos).
4. The view shows returns (devoluciones).
5. The view shows registered incidents (incidencias).
6. Each movement shows type, quantity, responsible user, date, and time.

---

### HU-06 — Register stock entry

**As** an inventory officer  
**I want** to register material and equipment entries  
**So that** stock levels stay accurate.

**Acceptance criteria:**

1. The entry records item, quantity, date, origin, and responsible user.
2. Entry quantity must be greater than zero.
3. Available stock increases immediately upon confirmation.
4. The movement is linked to both the item and the responsible user.

---

### HU-07 — Register material withdrawal (consumable)

**As** an instructor  
**I want** to request withdrawal of consumable materials for a training cohort (ficha)  
**So that** I have the supplies needed for training.

**Acceptance criteria:**

1. The request identifies item, quantity, cohort (ficha), purpose, and requester.
2. Quantities exceeding available stock are rejected.
3. The withdrawal requires recording who authorizes and who delivers.
4. Upon confirming delivery, stock is decremented and the movement is preserved.

---

### HU-08 — Dashboard and indicators

**As** an administrator  
**I want** to view a dashboard with key indicators  
**So that** I can support decision-making.

**Acceptance criteria:**

1. The dashboard shows current stock levels by location.
2. The dashboard shows pending loans and overdue returns.
3. At least one report can be exported (PDF or CSV).

---

### HU-09 — User and role management

**As** an administrator  
**I want** to manage users and their roles  
**So that** access is controlled by responsibility.

**Acceptance criteria:**

1. Roles include at minimum: administrator, warehouse manager, instructor.
2. Each action is associated with the authenticated user.
3. Basic authentication (login/logout) is required.

---

## Business Rules

| ID    | Rule |
|-------|------|
| RN-01 | Every item must have a unique identifier. |
| RN-02 | Items with status "Prestado", "Dañado", or "Dado de baja" cannot be loaned. |
| RN-03 | Every stock withdrawal must be authorized by a responsible user. |
| RN-04 | Returns must record the physical condition of the item. |
| RN-05 | Every movement must be audited with: user, date, time, and action performed. |
| RN-06 | Inventory quantities can never be negative. |

---

## Requirements Prioritization (MoSCoW)

| ID    | Requirement                        | Priority    |
|-------|------------------------------------|-------------|
| RQ-01 | Item registration                  | Must Have   |
| RQ-02 | Inventory query                    | Must Have   |
| RQ-03 | Stock entries and withdrawals      | Must Have   |
| RQ-04 | Loan management                    | Must Have   |
| RQ-05 | Return registration                | Must Have   |
| RQ-06 | Historical traceability            | Should Have |
| RQ-07 | Indicators dashboard               | Should Have |
| RQ-08 | Return due alerts                  | Could Have  |
| RQ-09 | AI-based consumption prediction    | Could Have  |

---

## Acceptance Tests

| ID    | Scenario                          | Expected Result                              |
|-------|-----------------------------------|----------------------------------------------|
| PA-01 | Register a new laptop             | System saves the equipment successfully      |
| PA-02 | Register a network kit loan       | Status changes to "Prestado"                 |
| PA-03 | Register a return                 | Status changes to "Disponible"               |
| PA-04 | Query movement history            | All movements are displayed                  |
| PA-05 | Register an item without a name   | System rejects the registration              |
| PA-06 | Generate a consumption report     | A downloadable report is produced            |

---

## Traceability Matrix

| Requirement | User Story | Acceptance Test |
|-------------|------------|-----------------|
| RQ-01       | HU-01      | PA-01, PA-05    |
| RQ-02       | HU-02      | PA-04           |
| RQ-03       | HU-06, HU-07 | PA-02, PA-06  |
| RQ-04       | HU-03      | PA-02           |
| RQ-05       | HU-04      | PA-03           |
| RQ-06       | HU-05      | PA-04           |
| RQ-07       | HU-08      | PA-06           |
