"""
Smoke data seed script.

Creates realistic demo data for the inventory management system:
  - 2 extra users per role  (6 new users on top of the 3 seeded at startup)
  - 25 items across 5 categories and 4 locations
  - 1 week of historical INGRESO movements (back-dated)
  - 1 week of historical SALIDA movements spread across items (for AI training)
  - 10 active loans (PENDIENTE)
  - 5 closed loans (DEVUELTO) with condition notes
  - 3 transfers between locations

Idempotent: aborts with a message if items already exist.

Usage (from project root):
    docker compose exec backend python scripts/seed_smoke.py
"""

import asyncio
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

# Make sure app package is importable when run directly inside the container
sys.path.insert(0, str(Path(__file__).parent.parent))

from passlib.context import CryptContext
from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.models.enums import ItemStatus, LoanStatus, MovementType, UserRole
from app.models.item import Item
from app.models.loan import Loan
from app.models.movement import Movement
from app.models.user import User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ---------------------------------------------------------------------------
# Reference data
# ---------------------------------------------------------------------------

NOW = datetime.now(timezone.utc)
TODAY = date.today()


def days_ago(n: int) -> datetime:
    return NOW - timedelta(days=n)


def date_ago(n: int) -> date:
    return TODAY - timedelta(days=n)


EXTRA_USERS = [
    # ALMACEN
    {
        "name": "Carlos Mendoza",
        "email": "carlos.mendoza@sena.edu.co",
        "password": "sena2026",
        "role": UserRole.ALMACEN,
    },
    {
        "name": "Luisa Fernanda Ríos",
        "email": "luisa.rios@sena.edu.co",
        "password": "sena2026",
        "role": UserRole.ALMACEN,
    },
    # INSTRUCTOR
    {
        "name": "Jorge Andrés Patiño",
        "email": "jorge.patino@sena.edu.co",
        "password": "sena2026",
        "role": UserRole.INSTRUCTOR,
    },
    {
        "name": "Mónica Salcedo",
        "email": "monica.salcedo@sena.edu.co",
        "password": "sena2026",
        "role": UserRole.INSTRUCTOR,
    },
    # ADMINISTRADOR
    {
        "name": "Ricardo Vargas",
        "email": "ricardo.vargas@sena.edu.co",
        "password": "sena2026",
        "role": UserRole.ADMINISTRADOR,
    },
    {
        "name": "Patricia Lozano",
        "email": "patricia.lozano@sena.edu.co",
        "password": "sena2026",
        "role": UserRole.ADMINISTRADOR,
    },
]

ITEMS_DATA = [
    # --- Herramientas de Red ---
    {
        "code": "RN-001",
        "name": "Kit de Ponchado RJ45",
        "category": "Herramientas de Red",
        "location": "Taller de Redes",
        "quantity": 8,
        "status": ItemStatus.DISPONIBLE,
    },
    {
        "code": "RN-002",
        "name": "Probador de Cable UTP",
        "category": "Herramientas de Red",
        "location": "Taller de Redes",
        "quantity": 6,
        "status": ItemStatus.DISPONIBLE,
    },
    {
        "code": "RN-003",
        "name": "Crimpadora de Red",
        "category": "Herramientas de Red",
        "location": "Centro de Acopio",
        "quantity": 4,
        "status": ItemStatus.DISPONIBLE,
    },
    {
        "code": "RN-004",
        "name": "Pelacables Coaxial",
        "category": "Herramientas de Red",
        "location": "Taller de Redes",
        "quantity": 5,
        "status": ItemStatus.DISPONIBLE,
    },
    {
        "code": "RN-005",
        "name": "Reflectómetro de Dominio de Tiempo (TDR)",
        "category": "Herramientas de Red",
        "location": "Centro de Acopio",
        "quantity": 2,
        "status": ItemStatus.DISPONIBLE,
    },
    # --- Equipos de Cómputo ---
    {
        "code": "LAP-001",
        "name": "Portátil Lenovo ThinkPad E14",
        "category": "Equipos de Cómputo",
        "location": "Ambiente 608",
        "quantity": 15,
        "status": ItemStatus.DISPONIBLE,
    },
    {
        "code": "LAP-002",
        "name": "Portátil HP ProBook 450",
        "category": "Equipos de Cómputo",
        "location": "Ambiente 609",
        "quantity": 12,
        "status": ItemStatus.DISPONIBLE,
    },
    {
        "code": "LAP-003",
        "name": "Tablet Samsung Galaxy Tab A8",
        "category": "Equipos de Cómputo",
        "location": "Centro de Acopio",
        "quantity": 6,
        "status": ItemStatus.DISPONIBLE,
    },
    {
        "code": "PC-001",
        "name": "Computador de Escritorio Dell OptiPlex 7090",
        "category": "Equipos de Cómputo",
        "location": "Ambiente 608",
        "quantity": 10,
        "status": ItemStatus.DISPONIBLE,
    },
    {
        "code": "PC-002",
        "name": "Monitor LED 24\" LG",
        "category": "Equipos de Cómputo",
        "location": "Ambiente 609",
        "quantity": 14,
        "status": ItemStatus.DISPONIBLE,
    },
    # --- Infraestructura de Red ---
    {
        "code": "SW-001",
        "name": "Switch Cisco Catalyst 2960 24 puertos",
        "category": "Infraestructura de Red",
        "location": "Taller de Redes",
        "quantity": 4,
        "status": ItemStatus.DISPONIBLE,
    },
    {
        "code": "SW-002",
        "name": "Router Cisco 2911",
        "category": "Infraestructura de Red",
        "location": "Taller de Redes",
        "quantity": 3,
        "status": ItemStatus.DISPONIBLE,
    },
    {
        "code": "AP-001",
        "name": "Punto de Acceso Ubiquiti UniFi AP AC Lite",
        "category": "Infraestructura de Red",
        "location": "Centro de Acopio",
        "quantity": 5,
        "status": ItemStatus.DISPONIBLE,
    },
    {
        "code": "PW-001",
        "name": "UPS APC Back-UPS 600VA",
        "category": "Infraestructura de Red",
        "location": "Centro de Acopio",
        "quantity": 4,
        "status": ItemStatus.DISPONIBLE,
    },
    {
        "code": "CAB-001",
        "name": "Patch Panel 24 puertos Cat6",
        "category": "Infraestructura de Red",
        "location": "Taller de Redes",
        "quantity": 3,
        "status": ItemStatus.DISPONIBLE,
    },
    # --- Consumibles ---
    {
        "code": "CON-001",
        "name": "Cable UTP Cat6 (rollo 305 m)",
        "category": "Consumibles",
        "location": "Centro de Acopio",
        "quantity": 10,
        "status": ItemStatus.DISPONIBLE,
    },
    {
        "code": "CON-002",
        "name": "Conectores RJ45 Cat6 (caja x100)",
        "category": "Consumibles",
        "location": "Centro de Acopio",
        "quantity": 20,
        "status": ItemStatus.DISPONIBLE,
    },
    {
        "code": "CON-003",
        "name": "Cinta Velcro para Cableado (rollo)",
        "category": "Consumibles",
        "location": "Taller de Redes",
        "quantity": 15,
        "status": ItemStatus.DISPONIBLE,
    },
    {
        "code": "CON-004",
        "name": "Etiquetas para Rack (hoja x50)",
        "category": "Consumibles",
        "location": "Centro de Acopio",
        "quantity": 30,
        "status": ItemStatus.DISPONIBLE,
    },
    {
        "code": "CON-005",
        "name": "Pasta Térmica Cooler Master (jeringa)",
        "category": "Consumibles",
        "location": "Centro de Acopio",
        "quantity": 12,
        "status": ItemStatus.DISPONIBLE,
    },
    # --- Audiovisual ---
    {
        "code": "AV-001",
        "name": "Proyector Epson PowerLite X49",
        "category": "Audiovisual",
        "location": "Ambiente 608",
        "quantity": 2,
        "status": ItemStatus.DISPONIBLE,
    },
    {
        "code": "AV-002",
        "name": "Pantalla de Proyección 100\"",
        "category": "Audiovisual",
        "location": "Ambiente 609",
        "quantity": 2,
        "status": ItemStatus.DISPONIBLE,
    },
    {
        "code": "AV-003",
        "name": "Micrófono Inalámbrico Shure BLX24",
        "category": "Audiovisual",
        "location": "Centro de Acopio",
        "quantity": 3,
        "status": ItemStatus.DISPONIBLE,
    },
    {
        "code": "AV-004",
        "name": "Webcam Logitech C920 HD Pro",
        "category": "Audiovisual",
        "location": "Ambiente 608",
        "quantity": 8,
        "status": ItemStatus.DISPONIBLE,
    },
    {
        "code": "AV-005",
        "name": "Hub USB-C 7 en 1",
        "category": "Audiovisual",
        "location": "Centro de Acopio",
        "quantity": 10,
        "status": ItemStatus.DISPONIBLE,
    },
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _hash(password: str) -> str:
    return pwd_context.hash(password)


async def _get_users_by_role(session, role: UserRole) -> list[User]:
    result = await session.execute(select(User).where(User.role == role))
    return list(result.scalars().all())


# ---------------------------------------------------------------------------
# Main seed
# ---------------------------------------------------------------------------

async def seed() -> None:
    async with AsyncSessionLocal() as session:

        # --- Idempotency guard ---
        existing = await session.execute(select(Item).limit(1))
        if existing.scalar_one_or_none():
            print("⚠  Items already exist — smoke seed aborted to avoid duplicates.")
            print("   Run 'make nuke' then 'make up' to start fresh, then retry.")
            return

        print("🌱  Starting smoke data seed...")

        # ----------------------------------------------------------------
        # 1. Extra users
        # ----------------------------------------------------------------
        print("   Creating users...")
        new_users: list[User] = []
        for data in EXTRA_USERS:
            existing_user = await session.execute(
                select(User).where(User.email == data["email"])
            )
            if existing_user.scalar_one_or_none():
                continue
            user = User(
                name=data["name"],
                email=data["email"],
                password=_hash(data["password"]),
                role=data["role"],
            )
            session.add(user)
            new_users.append(user)
        await session.commit()
        print(f"   ✓ {len(new_users)} extra users created")

        # Reload all users by role for use below
        admins = await _get_users_by_role(session, UserRole.ADMINISTRADOR)
        almacen_users = await _get_users_by_role(session, UserRole.ALMACEN)
        instructors = await _get_users_by_role(session, UserRole.INSTRUCTOR)

        admin = admins[0]
        almacen1 = almacen_users[0]
        almacen2 = almacen_users[1] if len(almacen_users) > 1 else almacen_users[0]
        instructor1 = instructors[0]
        instructor2 = instructors[1] if len(instructors) > 1 else instructors[0]

        # ----------------------------------------------------------------
        # 2. Items
        # ----------------------------------------------------------------
        print("   Creating items...")
        items: list[Item] = []
        for data in ITEMS_DATA:
            item = Item(**data)
            session.add(item)
            items.append(item)
        await session.commit()
        for item in items:
            await session.refresh(item)
        print(f"   ✓ {len(items)} items created")

        # ----------------------------------------------------------------
        # 3. Historical INGRESO movements (days 7 → 4 ago)
        #    One entry per item spread across the week
        # ----------------------------------------------------------------
        print("   Creating ingreso (entry) movements...")
        ingreso_count = 0
        for i, item in enumerate(items):
            day_offset = 7 - (i % 4)  # spread across days 7,6,5,4 ago
            actor = almacen1 if i % 2 == 0 else almacen2
            m = Movement(
                item_id=item.id,
                type=MovementType.INGRESO,
                quantity=item.quantity,
                origin="Proveedor Externo",
                destination=item.location,
                user_id=actor.id,
                authorizer_id=admin.id,
                notes=f"Ingreso inicial de inventario — {item.name}",
                occurred_at=days_ago(day_offset),
            )
            session.add(m)
            ingreso_count += 1
        await session.commit()
        print(f"   ✓ {ingreso_count} ingreso movements created")

        # ----------------------------------------------------------------
        # 4. Historical SALIDA movements (days 6 → 1 ago)
        #    ~2–3 withdrawals per consumable item spread across the week
        #    This gives the AI predictor enough data points per item
        # ----------------------------------------------------------------
        print("   Creating salida (withdrawal) movements...")
        consumable_items = [it for it in items if it.category == "Consumibles"]
        tool_items = [it for it in items if it.category == "Herramientas de Red"]
        salida_targets = consumable_items + tool_items  # ~9 items × 3 = ~27 movements

        salida_count = 0
        salida_schedule = [
            # (item_index_in_targets, day_offset, quantity, instructor, ficha, notes)
            (0, 6, 2, instructor1, "2746123", "Práctica cableado estructurado ficha 2746123"),
            (1, 6, 3, instructor2, "2814567", "Laboratorio ponchado RJ45 ficha 2814567"),
            (2, 5, 1, instructor1, "2746123", "Consumo pasta térmica mantenimiento preventivo"),
            (3, 5, 2, instructor2, "2814567", "Etiquetado rack laboratorio redes"),
            (4, 4, 2, instructor1, "2746123", "Práctica cableado UTP Cat6"),
            (0, 4, 1, instructor2, "2814567", "Reposición conectores RJ45 ficha 2814567"),
            (1, 3, 2, instructor1, "2746123", "Laboratorio certificación cableado"),
            (2, 3, 1, instructor2, "2814567", "Mantenimiento correctivo equipos"),
            (3, 2, 3, instructor1, "2746123", "Práctica organización cableado"),
            (4, 2, 1, instructor2, "2814567", "Etiquetado puertos switch"),
            (0, 1, 2, instructor1, "2746123", "Laboratorio UTP avanzado ficha 2746123"),
            (1, 1, 2, instructor2, "2814567", "Práctica ponchado Cat6A"),
            (5, 6, 1, instructor1, "2746123", "Préstamo crimpadora laboratorio"),
            (6, 5, 1, instructor2, "2814567", "Uso probador de cable práctica"),
            (7, 3, 1, instructor1, "2746123", "Pelacables para práctica coaxial"),
        ]

        for idx, day_offset, qty, instructor, ficha, notes in salida_schedule:
            if idx >= len(salida_targets):
                continue
            item = salida_targets[idx]
            if item.quantity < qty:
                qty = max(1, item.quantity // 2)
            item.quantity -= qty
            m = Movement(
                item_id=item.id,
                type=MovementType.SALIDA,
                quantity=qty,
                origin=item.location,
                destination=f"Ficha {ficha}",
                user_id=almacen1.id,
                authorizer_id=admin.id,
                notes=notes,
                occurred_at=days_ago(day_offset),
            )
            session.add(m)
            salida_count += 1
        await session.commit()
        print(f"   ✓ {salida_count} salida movements created")

        # ----------------------------------------------------------------
        # 5. Transfers between locations (days 5 → 2 ago)
        # ----------------------------------------------------------------
        print("   Creating transfer movements...")
        transfer_specs = [
            # (item, qty, origin override, destination, actor, day_offset, notes)
            (items[2], 1, "Centro de Acopio", "Taller de Redes", almacen1, 5,
             "Traslado crimpadora a taller para práctica programada"),
            (items[12], 1, "Centro de Acopio", "Ambiente 608", almacen2, 3,
             "Punto de acceso requerido para laboratorio WiFi"),
            (items[7], 2, "Centro de Acopio", "Ambiente 609", almacen1, 2,
             "Tablets asignadas a grupo de formación ambiente 609"),
        ]
        for item, qty, origin, destination, actor, day_offset, notes in transfer_specs:
            item.location = destination
            m = Movement(
                item_id=item.id,
                type=MovementType.TRASLADO,
                quantity=qty,
                origin=origin,
                destination=destination,
                user_id=actor.id,
                authorizer_id=admin.id,
                notes=notes,
                occurred_at=days_ago(day_offset),
            )
            session.add(m)
        await session.commit()
        print("   ✓ 3 transfer movements created")

        # ----------------------------------------------------------------
        # 6. Active loans — PENDIENTE (created days 3 → 1 ago)
        # ----------------------------------------------------------------
        print("   Creating active loans (PENDIENTE)...")
        loanable = [it for it in items if it.status == ItemStatus.DISPONIBLE and
                    it.category in ("Equipos de Cómputo", "Herramientas de Red", "Infraestructura de Red")]

        loan_specs = [
            # (item_index, receiver, deliverer, authorizer, created_offset, return_offset_from_today)
            (0,  instructor1, almacen1, admin, 3, 4),
            (1,  instructor2, almacen2, admin, 3, 4),
            (2,  instructor1, almacen1, admin, 2, 3),
            (3,  instructor2, almacen1, admin, 2, 3),
            (4,  instructor1, almacen2, admin, 2, 5),
            (5,  instructor2, almacen1, admin, 1, 2),
            (6,  instructor1, almacen2, admin, 1, 3),
            (7,  instructor2, almacen1, admin, 1, 4),
            (8,  instructor1, almacen1, admin, 1, 2),
            (9,  instructor2, almacen2, admin, 1, 3),
        ]

        active_loan_count = 0
        for idx, receiver, deliverer, authorizer, created_offset, return_days in loan_specs:
            if idx >= len(loanable):
                continue
            item = loanable[idx]
            if item.status != ItemStatus.DISPONIBLE:
                continue

            loan_time = days_ago(created_offset)
            m = Movement(
                item_id=item.id,
                type=MovementType.PRESTAMO,
                quantity=1,
                origin=item.location,
                destination=None,
                user_id=deliverer.id,
                authorizer_id=authorizer.id,
                notes=None,
                occurred_at=loan_time,
            )
            session.add(m)
            await session.flush()

            item.status = ItemStatus.PRESTADO
            loan = Loan(
                item_id=item.id,
                receiver_id=receiver.id,
                deliverer_id=deliverer.id,
                authorizer_id=authorizer.id,
                planned_return_date=TODAY + timedelta(days=return_days),
                status=LoanStatus.PENDIENTE,
                movement_id=m.id,
            )
            session.add(loan)
            active_loan_count += 1

        await session.commit()
        print(f"   ✓ {active_loan_count} active loans created")

        # ----------------------------------------------------------------
        # 7. Closed loans — DEVUELTO (all happened days 6 → 4 ago)
        # ----------------------------------------------------------------
        print("   Creating closed loans (DEVUELTO)...")
        # Use items that are still DISPONIBLE and not already loaned
        returnable = [it for it in items if it.status == ItemStatus.DISPONIBLE
                      and it.category in ("Equipos de Cómputo", "Audiovisual")][:5]

        return_specs = [
            ("Buen estado, sin daños observados", 6, 5),
            ("Equipo devuelto limpio, funcionando correctamente", 6, 4),
            ("Sin novedad, cargador incluido", 5, 4),
            ("Funciona correctamente, pantalla sin rayones", 5, 4),
            ("Buen estado general, se recomienda mantenimiento preventivo", 4, 3),
        ]

        closed_loan_count = 0
        for i, item in enumerate(returnable):
            if i >= len(return_specs):
                break
            condition, loan_offset, return_offset = return_specs[i]

            loan_time = days_ago(loan_offset)
            return_time = days_ago(return_offset)

            # PRESTAMO movement
            m_loan = Movement(
                item_id=item.id,
                type=MovementType.PRESTAMO,
                quantity=1,
                origin=item.location,
                destination=None,
                user_id=almacen1.id,
                authorizer_id=admin.id,
                notes=None,
                occurred_at=loan_time,
            )
            session.add(m_loan)
            await session.flush()

            loan = Loan(
                item_id=item.id,
                receiver_id=instructor1.id,
                deliverer_id=almacen1.id,
                authorizer_id=admin.id,
                planned_return_date=date_ago(return_offset - 1),
                actual_return_date=date_ago(return_offset),
                return_condition=condition,
                status=LoanStatus.DEVUELTO,
                movement_id=m_loan.id,
            )
            session.add(loan)
            await session.flush()

            # DEVOLUCION movement
            m_return = Movement(
                item_id=item.id,
                type=MovementType.DEVOLUCION,
                quantity=1,
                origin=None,
                destination=item.location,
                user_id=almacen2.id,
                authorizer_id=None,
                notes=condition,
                occurred_at=return_time,
            )
            session.add(m_return)
            closed_loan_count += 1

        await session.commit()
        print(f"   ✓ {closed_loan_count} closed loans created")

        # ----------------------------------------------------------------
        # Summary
        # ----------------------------------------------------------------
        print()
        print("✅  Smoke seed complete.")
        print(f"   Users      : {len(EXTRA_USERS)} extra ({len(admins)} admins, "
              f"{len(almacen_users)} almacen, {len(instructors)} instructors total)")
        print(f"   Items      : {len(items)}")
        print(f"   Movements  : {ingreso_count + salida_count + 3} "
              f"({ingreso_count} ingresos, {salida_count} salidas, 3 traslados)")
        print(f"   Loans      : {active_loan_count} pending + {closed_loan_count} returned")
        print()
        print("   Default smoke passwords : sena2026")
        print("   Seed user passwords     : see .env  (FIRST_*_PASSWORD)")


if __name__ == "__main__":
    asyncio.run(seed())
