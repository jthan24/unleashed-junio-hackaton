# unleashed-junio-hackaton
Caso 1 de la hackaton


# fase 1


## iteracion 1
```txt
I've already define a file called REQUIREMETNS.md! Setting this and converet into kiro files as expected. tks
```

```bash
Done. Three files created under .kiro/specs/inventory-management/:
  
  requirements.md — All 9 user stories (HU-01 through HU-09) in Kiro format with acceptance criteria, the 6 business rules, the MoSCoW
  priority table, acceptance tests, and the traceability matrix linking requirements → stories → tests.
  
  design.md — Relational data model (items, movements, loans, users), REST API surface, key business logic guards (loan status check, stock
  floor, audit trail, return resolution), and AI feature options for the hackathon differentiator.
  
  tasks.md — 38 tasks across 9 phases, ordered by dependency, covering setup through authentication, CRUD, movements, loans, traceability,
  dashboard/reports, the AI feature, and final validation against all acceptance tests.
 
▸ Credits: turn 0.88 • session 0.88 | Time: 1m 38s
```


## iteracion 2
```txt
I want to define the tecnologies to create that app! I'm as developer focused on Python and PostgresDB as back! For front I don't have much 
  experience with, please provide any framework as easy to do this integration! I want to pack those each for one as a Docker and 
  Docker-compose! For requirements please split in 2 main folders, one for backend and other for frontend, each folder contains the 
  docker-file and compose to up and running the whole app! Do any question as you consider to accomplish this as expected! tks

  1 FastAPI
  2 using an ORM
  3 Vue 3 + Vite
  4 yeah JWT is well 
  5 fully local, using a little model for it
```

## iteracion 3
```txt
please create the steerings files for this 

┌──────────────┬─────────────────┬─────────────────────────────────────────────────────────────────────────────────────────────────────┐
  │ File         │ Scope           │ Purpose                                                                                             │
  ├──────────────┼─────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────┤
  │ product.md   │ Always included │ Product purpose, target users, key features, all 6 business rules                                   │
  ├──────────────┼─────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────┤
  │ tech.md      │ Always included │ Full stack with versions, constraints, and "do not use" list                                        │
  ├──────────────┼─────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────┤
  │ structure.md │ Always included │ Full directory tree, naming conventions, architectural rules                                        │
  ├──────────────┼─────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────┤
  │ backend.md   │ Always included │ FastAPI/SQLAlchemy patterns, service layer, schemas, auth, error codes, Alembic workflow            │
  ├──────────────┼─────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────┤
  │ frontend.md  │ Always included │ Vue <script setup> conventions, Axios usage, Pinia store, router guard, error/loading pattern,      │
  │              │                 │ reusable components, route name table                                                               │
  ├──────────────┼─────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────┤
  │ docker.md    │ Always included │ Compose structure, both Dockerfiles, Nginx config, env vars, common commands, .gitignore entries    │
  └──────────────┴─────────────────┴─────────────────────────────────────────────────────────────────────────────────────────────────────┘

```


## iteracion 4
```txt
 define hooks files for this project, also the structure for each folder to maintain this as clean possible


 Hooks — 7 files in .kiro/hooks/
  
  ┌────────────────────────────┬────────────────────────────────┬─────────────────────────────────────────────────────────────────────┐
  │ Hook                       │ Trigger                        │ What it does                                                        │
  ├────────────────────────────┼────────────────────────────────┼─────────────────────────────────────────────────────────────────────┤
  │ python-format-lint.json    │ Any backend/*.py saved         │ Runs ruff format + ruff check --fix automatically                   │
  ├────────────────────────────┼────────────────────────────────┼─────────────────────────────────────────────────────────────────────┤
  │ vue-format-lint.json       │ Any frontend/*.vue|js|ts saved │ Runs prettier + eslint --fix automatically                          │
  ├────────────────────────────┼────────────────────────────────┼─────────────────────────────────────────────────────────────────────┤
  │ migration-reminder.json    │ Any models/*.py saved          │ Reminds you to generate an Alembic migration                        │
  ├────────────────────────────┼────────────────────────────────┼─────────────────────────────────────────────────────────────────────┤
  │ secret-guard.json          │ Any source file saved          │ Scans for hardcoded passwords, keys, connection strings             │
  ├────────────────────────────┼────────────────────────────────┼─────────────────────────────────────────────────────────────────────┤
  │ router-schema-check.json   │ Any routers/*.py saved         │ Enforces response_model, status_code, thin-router rules             │
  ├────────────────────────────┼────────────────────────────────┼─────────────────────────────────────────────────────────────────────┤
  │ vue-conventions-check.json │ Any *.vue saved                │ Enforces <script setup>, no direct Axios, error/loading pattern     │
  ├────────────────────────────┼────────────────────────────────┼─────────────────────────────────────────────────────────────────────┤
  │ business-rules-check.json  │ Any services/*.py saved        │ Verifies all 6 business rules (RN-01 through RN-06) are implemented │
  └────────────────────────────┴────────────────────────────────┴─────────────────────────────────────────────────────────────────────┘
  
  The command hooks (ruff, prettier, eslint) run silently and fix things automatically. The agent hooks only speak up when they find a
  violation — if everything is clean, they stay silent.
  
  ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
  
  .kiro/README.md
  
  A single reference document covering the full directory structure, what each steering file governs, a hook reference table, the spec file
  contents, and the rules for working with .kiro/ itself. Any developer joining the project can read it and understand the entire Kiro setup
  in one file.

```


# fase 2 implementation

```txt
/tools trust-all

implement

This session start with 6% of prev usage

```