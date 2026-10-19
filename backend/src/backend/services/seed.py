from __future__ import annotations

from decimal import Decimal

from sqlalchemy.orm import Session

from backend.models.core import Look, Service

SERVICE_SEEDS = [
    {
        "name": "Wig Installation",
        "description": "Custom fitting and styling for a polished, natural-looking finish that feels secure, comfortable, and camera-ready.",
        "price": Decimal("1500.00"),
        "duration_minutes": 120,
        "is_active": True,
    },
    {
        "name": "Makeup",
        "description": "Soft-glam or event-ready makeup designed to enhance your features and leave you looking fresh, defined, and radiant.",
        "price": Decimal("950.00"),
        "duration_minutes": 90,
        "is_active": True,
    },
    {
        "name": "Cluster Lashes",
        "description": "Lightweight lash clusters for a fuller, lifted eye look with a clean, defined finish.",
        "price": Decimal("850.00"),
        "duration_minutes": 75,
        "is_active": True,
    },
    {
        "name": "Wig Wash & Treatment",
        "description": "Gentle cleansing, conditioning, and maintenance to refresh your wig and keep it healthy, soft, and beautifully styled.",
        "price": Decimal("600.00"),
        "duration_minutes": 60,
        "is_active": True,
    },
    {
        "name": "Customisation",
        "description": "Tailored styling adjustments and finishing touches to personalise the look with precision and confidence.",
        "price": Decimal("700.00"),
        "duration_minutes": 90,
        "is_active": True,
    },
    {
        "name": "Plucking",
        "description": "Careful detailing and refinement for a natural-looking hairline finish and clean, beautifully shaped result.",
        "price": Decimal("450.00"),
        "duration_minutes": 45,
        "is_active": True,
    },
    {
        "name": "Lace Wash",
        "description": "Quick lace closure cleaning and maintenance to keep your wig closure fresh and ready to wear.",
        "price": Decimal("100.00"),
        "duration_minutes": 20,
        "is_active": True,
    },
]


LOOK_SEEDS = [
    {
        "title": "Basic installation",
        "description": "A sleek signature wig installation with a clean, polished finish.",
        "image_url": "/images/looks/basic-installation.jpeg",
        "starting_price": Decimal("250.00"),
        "service_name": "Wig Installation",
    },
    {
        "title": "Cluster lashes",
        "description": "Soft, defined lash styling for a lifted and elegant look.",
        "image_url": "/images/looks/cluster-lashes.jpeg",
        "starting_price": Decimal("100.00"),
        "service_name": "Cluster Lashes",
    },
    {
        "title": "8 inch full frontal",
        "description": "A silky full frontal wig finish in a precise, low-maintenance style.",
        "image_url": "/images/looks/full-frontal-8-inch.jpeg",
        "starting_price": Decimal("650.00"),
        "service_name": "Wig Installation",
    },
    {
        "title": "SDD 10 inch full frontal",
        "description": "A premium full frontal wig with a polished and confident finish.",
        "image_url": "/images/looks/full-frontal-10-inch.jpeg",
        "starting_price": Decimal("750.00"),
        "service_name": "Wig Installation",
    },
    {
        "title": "Frontal ponytail",
        "description": "A sleek ponytail installation created for a refined, elegant everyday look.",
        "image_url": "/images/looks/frontal-ponytail.jpeg",
        "starting_price": Decimal("400.00"),
        "service_name": "Wig Installation",
    },
    {
        "title": "Installation with style",
        "description": "A confident styling install that balances comfort and a refined finish.",
        "image_url": "/images/looks/installation-with-style.jpeg",
        "starting_price": Decimal("350.00"),
        "service_name": "Customisation",
    },
    {
        "title": "Burmese curly wig",
        "description": "A luxurious 13x4 SDD Burmese curly frontal wig with natural volume and definition. Available in multiple lengths (16\", 18\", 20\") for a perfect custom fit.",
        "image_url": "/images/looks/burmese-curly-wig.jpeg",
        "starting_price": Decimal("1600.00"),
        "service_name": "Wig Installation",
    },
    {
        "title": "Maroon straight wig",
        "description": "A bold maroon straight wig finish in your choice of lengths (8\" or 10\") for a striking and confident look.",
        "image_url": "/images/looks/maroon-straight-wig.jpeg",
        "starting_price": Decimal("750.00"),
        "service_name": "Wig Installation",
    },
    {
        "title": "Lace wash",
        "description": "Professional lace closure cleaning and care to maintain your wig's appearance and durability.",
        "image_url": "/images/looks/lace-wash.jpeg",
        "starting_price": Decimal("100.00"),
        "service_name": "Lace Wash",
    },
]


def seed_services(db: Session) -> None:
    if db.query(Service).count() > 0:
        return

    for service_data in SERVICE_SEEDS:
        db.add(Service(**service_data))

    db.commit()


def seed_looks(db: Session) -> None:
    existing_by_title = {look.title: look for look in db.query(Look).all()}

    for look_data in LOOK_SEEDS:
        service = db.query(Service).filter_by(name=look_data["service_name"]).first()
        if service is None:
            continue

        existing = existing_by_title.get(look_data["title"])
        if existing is not None:
            existing.description = look_data["description"]
            existing.image_url = look_data["image_url"]
            existing.service_id = service.id
            existing.starting_price = look_data["starting_price"]
            continue

        db.add(
            Look(
                title=look_data["title"],
                description=look_data["description"],
                image_url=look_data["image_url"],
                service_id=service.id,
                starting_price=look_data["starting_price"],
            )
        )

    db.commit()
