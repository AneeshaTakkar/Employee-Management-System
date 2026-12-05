---
title: Employee Management System
emoji: 🏢
colorFrom: blue
colorTo: purple
sdk: docker
pinned: false
---
# Employee Management System (EMS)

## Configuration

Set these environment variables before starting the application:

```bash
MONGO_URI=mongodb+srv://<username>:<password>@<cluster>/<database>
SECRET_KEY=<generate-a-random-secret>
```

Generate a Flask secret locally:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Never commit `.env` files or database connection strings. The application intentionally fails at startup if `MONGO_URI` or `SECRET_KEY` is missing.

## Demo Seeding

Demo seeding is destructive and disabled by default:

```bash
ALLOW_DEMO_SEED=true SEED_ADMIN_PASSWORD=<strong-password> SEED_EMPLOYEE_PASSWORD=<strong-password> python seed.py
```

The seed script never uses fixed passwords. Supply strong passwords through environment variables or store them in a secrets manager.
