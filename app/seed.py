"""Idempotent database seed script for Prahak (Godavari Specials + Hak Specials)."""

from app.database import Base, SessionLocal, engine
from app.auth import hash_password
from app.models import MenuItem, User

MENU_SEED = [
    # --- Godavari Specials (6 items, A–Z) ---
    {
        'name': 'Crab Biryani',
        'category': 'Godavari Specials',
        'description': 'Fresh coastal mud crab roasted in pepper-garlic masala, layered over fragrant long-grain basmati rice with mint and charred lime.',
        'price_paise': 89000,
        'dietary_tag': 'Non-Veg, Spicy',
        'image_url': '/static/images/godavari_crab_biryani.jpg',
        'is_signature': True,
        'is_available': True,
    },
    {
        'name': 'Crab Fry',
        'category': 'Godavari Specials',
        'description': 'Pan-roasted coastal crab tossed in bold red chili masala, freshly cracked black pepper, caramelized onions, garlic, and crisp curry leaves.',
        'price_paise': 78000,
        'dietary_tag': 'Non-Veg, Spicy',
        'image_url': '/static/images/godavari_crab_fry.jpg',
        'is_signature': False,
        'is_available': True,
    },
    {
        'name': 'Fish Pulusu',
        'category': 'Godavari Specials',
        'description': 'Traditional clay-pot fish curry gently simmered in tangy aged tamarind gravy, roasted fenugreek, green chilies, and tempered curry leaves.',
        'price_paise': 62000,
        'dietary_tag': 'Non-Veg, Spicy',
        'image_url': '/static/images/godavari_fish_pulusu.jpg',
        'is_signature': False,
        'is_available': True,
    },
    {
        'name': 'Mixed Biryani',
        'category': 'Godavari Specials',
        'description': 'A generous royal feast of spiced tiger prawns, tender chicken, and slow-braised lamb layered with saffron rice and toasted cashews.',
        'price_paise': 76000,
        'dietary_tag': 'Non-Veg, Spicy',
        'image_url': '/static/images/godavari_mixed_biryani.jpg',
        'is_signature': False,
        'is_available': True,
    },
    {
        'name': 'Natukodi Pulav',
        'category': 'Godavari Specials',
        'description': 'Free-range country chicken slow-simmered with aromatic chittimutyalu rice, whole warming spices, green chilies, and browned shallots.',
        'price_paise': 64000,
        'dietary_tag': 'Non-Veg, Spicy',
        'image_url': '/static/images/godavari_natukodi_pulav.jpg',
        'is_signature': True,
        'is_available': True,
    },
    {
        'name': 'Prawns Biryani',
        'category': 'Godavari Specials',
        'description': 'Plump tiger prawns tossed in fiery Godavari spice paste, sealed in a clay handi with saffron basmati rice, fried onions, and cashews.',
        'price_paise': 69000,
        'dietary_tag': 'Non-Veg, Spicy',
        'image_url': '/static/images/godavari_prawns_biryani.jpg',
        'is_signature': True,
        'is_available': True,
    },
    # --- Hak Specials (12 items, A–Z) ---
    {
        'name': 'Abishek Appalam',
        'category': 'Hak Specials',
        'description': 'Light, blistered crisp South Indian appalams stacked warm alongside a smoky roasted garlic-chili dipping chutney.',
        'price_paise': 14000,
        'dietary_tag': 'Vegan',
        'image_url': '/static/images/hak_abishek_appalam.jpg',
        'is_signature': False,
        'is_available': True,
    },
    {
        'name': 'Mahima Mango Curry',
        'category': 'Hak Specials',
        'description': 'Velvety, sweet-tangy raw mango coconut curry finished with tempered mustard seeds, dried red chilies, and fresh curry leaves.',
        'price_paise': 38000,
        'dietary_tag': 'Vegan',
        'image_url': '/static/images/hak_mahima_mango_curry.jpg',
        'is_signature': False,
        'is_available': True,
    },
    {
        'name': 'Narendra Butter Naan',
        'category': 'Hak Specials',
        'description': 'Hand-stretched, blistered tandoori flatbread brushed generously with melted cultured butter, roasted garlic, and fresh coriander.',
        'price_paise': 12000,
        'dietary_tag': 'Veg',
        'image_url': '/static/images/hak_narendra_butter_naan.jpg',
        'is_signature': False,
        'is_available': True,
    },
    {
        'name': 'Naveen Natukodi Pulusu',
        'category': 'Hak Specials',
        'description': 'Rustic clay-pot country chicken simmered slowly in a glossy, peppery Andhra red gravy laced with green chilies and garlic.',
        'price_paise': 62000,
        'dietary_tag': 'Non-Veg, Spicy',
        'image_url': '/static/images/hak_naveen_natukodi_pulusu.jpg',
        'is_signature': False,
        'is_available': True,
    },
    {
        'name': 'Pavithra Prawns Thokku',
        'category': 'Hak Specials',
        'description': 'Juicy tiger prawns folded into a rich, slow-caramelized onion, tomato, and roasted red chili reduction with fresh curry leaves.',
        'price_paise': 68000,
        'dietary_tag': 'Non-Veg, Spicy',
        'image_url': '/static/images/hak_pavithra_prawns_thokku.jpg',
        'is_signature': False,
        'is_available': True,
    },
    {
        'name': 'Pratheep Paneer Tikka',
        'category': 'Hak Specials',
        'description': 'Thick cubes of house-pressed paneer marinated in spiced yogurt masala and charred with bell peppers and red onions over live coals.',
        'price_paise': 44000,
        'dietary_tag': 'Veg, Spicy',
        'image_url': '/static/images/hak_pratheep_paneer_tikka.jpg',
        'is_signature': False,
        'is_available': True,
    },
    {
        'name': 'Rajashekar Rice',
        'category': 'Hak Specials',
        'description': 'Fragrant ghee-roasted basmati pilaf layered with caramelized shallots, toasted cashews, saffron strands, and crispy curry leaves.',
        'price_paise': 36000,
        'dietary_tag': 'Veg',
        'image_url': '/static/images/hak_rajashekar_rice.jpg',
        'is_signature': False,
        'is_available': True,
    },
    {
        'name': 'Rohini Roast',
        'category': 'Hak Specials',
        'description': 'Crisp, lacy golden ghee roast dosa folded into a towering cone, served with coconut chutney, tomato chutney, and steaming sambar.',
        'price_paise': 26000,
        'dietary_tag': 'Veg',
        'image_url': '/static/images/hak_rohini_roast.jpg',
        'is_signature': False,
        'is_available': True,
    },
    {
        'name': 'Sai Kiran Samosas',
        'category': 'Hak Specials',
        'description': 'Flaky, golden pastry triangles stuffed with spiced potato-pea masala, served with emerald mint-coriander and tamarind chutneys.',
        'price_paise': 22000,
        'dietary_tag': 'Vegan, Spicy',
        'image_url': '/static/images/hak_sai_kiran_samosas.jpg',
        'is_signature': False,
        'is_available': True,
    },
    {
        'name': 'Sanjana Sambhar Rice',
        'category': 'Hak Specials',
        'description': 'Comforting slow-cooked lentil, tamarind, and drumstick rice finished with crackling mustard-curry leaf tadka and crisp papadum.',
        'price_paise': 32000,
        'dietary_tag': 'Vegan',
        'image_url': '/static/images/hak_sanjana_sambhar_rice.jpg',
        'is_signature': False,
        'is_available': True,
    },
    {
        'name': 'Sanketh Smoors',
        'category': 'Hak Specials',
        'description': 'Warm skillet of gooey melted dark chocolate ganache crowned with toasted marshmallows and buttery crisp graham biscuit shards.',
        'price_paise': 42000,
        'dietary_tag': 'Veg',
        'image_url': '/static/images/hak_sanketh_smoors.jpg',
        'is_signature': False,
        'is_available': True,
    },
    {
        'name': 'Sudharshan Sambal',
        'category': 'Hak Specials',
        'description': 'Fiery stone-pounded crimson chili relish tempered with caramelized shallots, fresh lime juice, and fragrant coastal herbs.',
        'price_paise': 16000,
        'dietary_tag': 'Vegan, Spicy',
        'image_url': '/static/images/hak_sudharshan_sambal.jpg',
        'is_signature': False,
        'is_available': True,
    },
]

SAMPLE_REVIEWS = [
    {
        "author": "Ananya Rao",
        "meta": "Dinner guest · Google Review",
        "rating": 5,
        "quote": "The Godavari Prawns Biryani and Fish Pulusu taste straight out of a coastal family kitchen. Warm, unhurried service and one of the best candlelit corners on 100 Feet Road.",
    },
    {
        "author": "Rohan Kulkarni",
        "meta": "Direct delivery · Bengaluru",
        "rating": 5,
        "quote": "Ordered the Hak Specials for our weekend gathering—Pavithra Prawns Thokku, Rohini Roast, and Sanketh Smoors arrived piping hot via Prahak’s own rider!",
    },
    {
        "author": "Meera Menon",
        "meta": "Lunch visit · Google Review",
        "rating": 4,
        "quote": "Finally a kitchen that nails spice balance without drowning everything in cream. The Natukodi Pulav and Crab Fry are unbeatable.",
    },
]


def seed_database() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        inserted = 0
        for item in MENU_SEED:
            existing = db.query(MenuItem).filter(MenuItem.name == item["name"]).first()
            if existing is None:
                db.add(MenuItem(**item))
                inserted += 1
            else:
                for key, val in item.items():
                    setattr(existing, key, val)
        if db.query(User).filter(User.email == "guest@prahak.in").first() is None:
            db.add(User(
                full_name="Demo Guest",
                email="guest@prahak.in",
                phone="+91 98450 12345",
                password_hash=hash_password("prahak123"),
            ))
        db.commit()
        total = db.query(MenuItem).count()
        print(f"Seed complete: {inserted} new item(s) added, {total} total menu items in database.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
