# Product Overview

## Product Name
Sistema Inteligente de Gestión de Inventarios, Préstamos y Trazabilidad de Recursos de Formación

## Purpose
A centralized web application for the Centro de Acopio and training environments (rooms 608, 609, and the Networking Workshop) to manage all resources used in vocational training processes. It replaces manual tracking with a system that gives real-time visibility into stock, loans, and the full movement history of every item.

## Target Users

| Role           | Responsibilities                                                        |
|----------------|-------------------------------------------------------------------------|
| ADMINISTRADOR  | Full access: users, reports, dashboard, all operations                  |
| ALMACEN        | Day-to-day inventory: register items, entries, withdrawals, loans, returns |
| INSTRUCTOR     | Request consumable withdrawals for a training cohort (ficha)            |

## Key Features
1. Item registry with unique codes, categories, locations, and status tracking
2. Stock entries and consumable withdrawals with mandatory authorization
3. Loan management: create, track, and close loans with physical condition recording
4. Historical traceability: every movement of every item is permanently audited
5. Dashboard with real-time KPIs (pending loans, overdue returns, low stock, items by location)
6. CSV consumption report export
7. AI-powered consumption prediction (local scikit-learn model, fully offline)

## Business Context
This is a hackathon project (8-hour build window). The MVP must be fully functional and demonstrable by end of day. Decisions should favor working software over completeness. The minimum evaluable scope is: auth + item CRUD + loans + dashboard + one exportable report + one AI feature.

## Core Business Rules
- Every item has a unique code (RN-01)
- Items with status PRESTADO, DAÑADO, or DADO_DE_BAJA cannot be loaned (RN-02)
- Every stock withdrawal requires an authorizer (RN-03)
- Returns must record the physical condition of the item (RN-04)
- Every movement is audited with user, date, time, and action (RN-05)
- Inventory quantities can never go negative (RN-06)
