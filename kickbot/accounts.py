"""Account loading and alias generation for Kick Stream Monitor."""

from __future__ import annotations

import csv
from pathlib import Path

NAMES: list[tuple[str, str]] = [
    ("James", "Carter"),
    ("Emily", "Rodriguez"),
    ("Michael", "Thompson"),
    ("Sarah", "Bennett"),
    ("David", "Martinez"),
    ("Jessica", "Nguyen"),
    ("Christopher", "Brooks"),
    ("Ashley", "Wilson"),
    ("Matthew", "Davis"),
    ("Amanda", "Clarke"),
    ("Daniel", "Lewis"),
    ("Melissa", "Torres"),
    ("Joshua", "Scott"),
    ("Rebecca", "Morgan"),
    ("Andrew", "King"),
    ("Laura", "Perry"),
    ("Ryan", "Hughes"),
    ("Kimberly", "Reed"),
    ("Brandon", "Cooper"),
    ("Stephanie", "Bailey"),
    ("Justin", "Foster"),
    ("Nicole", "Sanders"),
    ("Tyler", "Murphy"),
    ("Heather", "Rivera"),
    ("Jacob", "Collins"),
    ("Rachel", "Stewart"),
    ("Nicholas", "Price"),
    ("Samantha", "Graham"),
    ("Eric", "Morris"),
    ("Christina", "Hayes"),
    ("Kevin", "Bell"),
    ("Brittany", "Ward"),
    ("Brian", "Cox"),
    ("Danielle", "Flores"),
    ("Jason", "Griffin"),
    ("Erin", "Dawson"),
    ("Adam", "Sullivan"),
    ("Vanessa", "Ortiz"),
    ("Patrick", "Myers"),
    ("Hannah", "Cole"),
    ("Scott", "Turner"),
    ("Olivia", "Banks"),
    ("Nathan", "Holmes"),
    ("Diana", "Fowler"),
    ("Jeremy", "Caldwell"),
    ("Cassandra", "Dunn"),
    ("Keith", "Wagner"),
    ("Alexandria", "Sharp"),
    ("Peter", "Ross"),
    ("Monique", "Barnes"),
    ("Gregory", "Sutton"),
    ("Kaitlyn", "Parsons"),
    ("Raymond", "Drake"),
    ("Tanya", "Holloway"),
    ("Travis", "Shelton"),
    ("Jasmine", "Peters"),
    ("Samuel", "Grant"),
    ("Chloe", "Whitfield"),
    ("Logan", "Barrett"),
    ("Sierra", "Vaughn"),
    ("Bryan", "Fletcher"),
    ("Paige", "Callahan"),
    ("Vincent", "Ramsey"),
    ("Naomi", "Fuller"),
    ("Omar", "Nash"),
    ("Teresa", "Salazar"),
    ("Derek", "Wolfe"),
    ("Felicia", "Duran"),
    ("Marcus", "Ellison"),
    ("Angelica", "Roth"),
    ("Trevor", "Jennings"),
    ("Sadie", "Bowman"),
    ("Joel", "Harmon"),
    ("Isabel", "Garner"),
    ("Wesley", "Kaufman"),
    ("Bianca", "Espinoza"),
    ("Allen", "Farmer"),
    ("Miranda", "Gutierrez"),
    ("Ruben", "Calderon"),
    ("Candace", "Shepherd"),
    ("Garrett", "Cannon"),
    ("Alexa", "Merritt"),
    ("Todd", "Whitaker"),
    ("Eliza", "McNeil"),
    ("Hugo", "Delgado"),
    ("Priscilla", "Leonard"),
    ("Ivan", "Beck"),
    ("Nora", "Ochoa"),
    ("Malik", "Rivers"),
    ("Delilah", "Herrera"),
    ("Devon", "Branch"),
    ("Yolanda", "Cross"),
    ("Brock", "Weaver"),
    ("Lana", "Guzman"),
    ("Percy", "Malone"),
    ("Giselle", "Krause"),
    ("Kendrick", "Shaw"),
    ("Ivy", "Holland"),
    ("Enrique", "Villa"),
    ("Amara", "Brooks"),
    ("Colt", "Emerson"),
    ("Nadia", "Vang"),
    ("Saul", "Whitley"),
    ("Lucille", "Padilla"),
    ("Damien", "Schroeder"),
    ("Petra", "Blanchard"),
    ("Ellis", "Munoz"),
    ("Rosalie", "Kerr"),
    ("Tyson", "Ayala"),
    ("Mabel", "Oneill"),
    ("Quinn", "Delaney"),
    ("Farrah", "Whitmore"),
    ("Bryson", "Calhoun"),
    ("Renee", "Golding"),
    ("Zane", "Hackett"),
    ("Portia", "Marlow"),
    ("Cedric", "Underwood"),
    ("Esther", "Quintero"),
    ("Flynn", "Dougherty"),
    ("Imogen", "Ashford"),
    ("Lance", "Villanueva"),
    ("Georgia", "Hendricks"),
    ("Reid", "Macias"),
    ("Vivienne", "Sterling"),
    ("Duncan", "Coffey"),
    ("Tessa", "Aldridge"),
    ("Rocco", "Bianchi"),
    ("Winona", "Shepard"),
    ("Graham", "Pemberton"),
    ("Astrid", "Hollis"),
    ("Kai", "Brennan"),
    ("Cora", "Beaumont"),
    ("Silas", "Thorne"),
    ("Maren", "Ellis"),
    ("Jasper", "Fontaine"),
    ("Daphne", "Tolliver"),
    ("Gideon", "Prescott"),
    ("Lenora", "Ashby"),
    ("Atticus", "Sloan"),
    ("Ramona", "Vickers"),
    ("Felix", "Langley"),
    ("Ophelia", "Croft"),
    ("Maximilian", "Voss"),
    ("Genevieve", "Pierce"),
    ("Leopold", "Archer"),
    ("Celeste", "Montgomery"),
    ("Barnaby", "Quinn"),
    ("Imelda", "Huxley"),
    ("Phineas", "Marlowe"),
    ("Seraphina", "Castellanos"),
]


def load_accounts(path: str = "accounts.csv") -> list[dict[str, str]]:
    """Load accounts from CSV (email,password per line, no header)."""
    accounts: list[dict[str, str]] = []
    p = Path(path)
    if not p.exists():
        return accounts

    with p.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        for row in reader:
            if not row:
                continue
            line = ",".join(row).strip()
            if not line:
                continue
            email = row[0].strip() if len(row) >= 1 else ""
            password = row[1].strip() if len(row) >= 2 else ""
            if not email or "@" not in email:
                continue
            if not password:
                continue
            accounts.append({"email": email, "password": password})
    return accounts


def generate_aliases(
    count: int,
    base_email: str = "stream.monitor.user@gmail.com",
    password: str = "KickPass!2026",
) -> list[dict[str, str]]:
    """Generate plus-alias emails using the NAMES list.

    Builds addresses like first.last+kickN@gmail.com so they look organic.
    Falls back to base_email local-part +kickN when names are exhausted.
    """
    if "@" not in base_email:
        base_email = "stream.monitor.user@gmail.com"
    domain = base_email.split("@", 1)[1]

    accounts: list[dict[str, str]] = []
    for i in range(count):
        n = i + 1
        if i < len(NAMES):
            first, last = NAMES[i]
            local = f"{first.lower()}.{last.lower()}+kick{n}"
        else:
            base_local = base_email.split("@", 1)[0]
            local = f"{base_local}+kick{n}"
        accounts.append({"email": f"{local}@{domain}", "password": password})
    return accounts
