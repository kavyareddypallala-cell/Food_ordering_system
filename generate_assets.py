import os

IMAGES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'images')
os.makedirs(IMAGES_DIR, exist_ok=True)

# List of all images referenced in database seed
IMAGES = [
    ("pizza_category.jpg", "Pizza", "🍕", "#e11d48", "#f43f5e"),
    ("burger_category.jpg", "Burgers", "🍔", "#d97706", "#f59e0b"),
    ("indian_category.jpg", "Indian", "🍛", "#ea580c", "#f97316"),
    ("chinese_category.jpg", "Chinese", "🥢", "#b91c1c", "#dc2626"),
    ("dessert_category.jpg", "Desserts", "🍰", "#c026d3", "#d946ef"),
    ("beverage_category.jpg", "Beverages", "🍹", "#0284c7", "#38bdf8"),

    ("pizza_margherita.jpg", "Margherita Supreme", "🍕", "#ef4444", "#fb7185"),
    ("pizza_pepperoni.jpg", "Pepperoni Passion", "🍕", "#dc2626", "#f87171"),
    ("pizza_mushroom.jpg", "Truffle Wild Mushroom", "🍄", "#78350f", "#b45309"),
    ("pizza_bbq_chicken.jpg", "BBQ Chicken Feast", "🍗", "#9a3412", "#c2410c"),

    ("burger_classic.jpg", "Classic Angus Cheeseburger", "🍔", "#b45309", "#d97706"),
    ("burger_bacon_avocado.jpg", "Bacon Avocado Smash", "🥓", "#15803d", "#22c55e"),
    ("burger_crispy_chicken.jpg", "Spicy Jalapeño Crunch", "🌶️", "#c2410c", "#ea580c"),
    ("burger_truffle.jpg", "Truffle Mushroom Swiss", "🧀", "#451a03", "#78350f"),

    ("indian_butter_chicken.jpg", "Butter Chicken", "🥘", "#c2410c", "#f97316"),
    ("indian_paneer_tikka.jpg", "Paneer Tikka Masala", "🍢", "#d97706", "#fbbf24"),
    ("indian_biryani.jpg", "Hyderabadi Chicken Biryani", "🍚", "#b45309", "#f59e0b"),
    ("indian_garlic_naan.jpg", "Garlic Butter Naan Basket", "🫓", "#a16207", "#eab308"),

    ("chinese_kung_pao.jpg", "Kung Pao Chicken", "🥢", "#991b1b", "#dc2626"),
    ("chinese_hakka_noodles.jpg", "Vegetable Hakka Noodles", "🍜", "#ca8a04", "#eab308"),
    ("chinese_dim_sum.jpg", "Steamed Pork & Shrimp Dim Sum", "🥟", "#0284c7", "#38bdf8"),
    ("chinese_crispy_beef.jpg", "Crispy Sesame Honey Beef", "🥩", "#854d0e", "#ca8a04"),

    ("dessert_lava_cake.jpg", "Molten Chocolate Lava Cake", "🍫", "#3b0764", "#6b21a8"),
    ("dessert_cheesecake.jpg", "New York Baked Cheesecake", "🍰", "#a21caf", "#c026d3"),
    ("dessert_tiramisu.jpg", "Classic Italian Tiramisu", "☕", "#78350f", "#a16207"),

    ("beverage_mango_smoothie.jpg", "Fresh Mango Passionfruit", "🥭", "#d97706", "#f59e0b"),
    ("beverage_mojito.jpg", "Classic Mint Mojito", "🍹", "#15803d", "#4ade80"),
    ("beverage_iced_latte.jpg", "Cold Brew Iced Caramel Latte", "☕", "#78350f", "#b45309")
]

def generate_svg_image(filename, title, emoji, col1, col2):
    svg_content = f'''<svg xmlns="http://www.w3.org/2000/svg" width="600" height="400" viewBox="0 0 600 400">
  <defs>
    <linearGradient id="grad_{filename.replace('.', '_')}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:{col1};stop-opacity:1" />
      <stop offset="100%" style="stop-color:{col2};stop-opacity:1" />
    </linearGradient>
    <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="8" stdDeviation="6" flood-color="#000000" flood-opacity="0.3"/>
    </filter>
  </defs>
  
  <rect width="600" height="400" rx="0" fill="url(#grad_{filename.replace('.', '_')})"/>
  
  <!-- Subtle decorative pattern -->
  <circle cx="50" cy="50" r="120" fill="#ffffff" opacity="0.05" />
  <circle cx="550" cy="350" r="160" fill="#ffffff" opacity="0.05" />
  <circle cx="500" cy="80" r="80" fill="#ffffff" opacity="0.05" />
  
  <!-- Content Container -->
  <g transform="translate(300, 180)" filter="url(#shadow)">
    <circle cx="0" cy="-20" r="75" fill="#ffffff" opacity="0.95" />
    <text x="0" y="5" font-size="70" text-anchor="middle" dominant-baseline="central">{emoji}</text>
  </g>
  
  <text x="300" y="320" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="26" font-weight="700" fill="#ffffff" text-anchor="middle" filter="url(#shadow)">
    {title}
  </text>
  <text x="300" y="355" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="14" font-weight="600" fill="#ffffff" opacity="0.85" text-anchor="middle" letter-spacing="2">
    SAVOR &amp; BITE GOURMET
  </text>
</svg>'''
    
    # Save as both filename and filename.svg for maximum compatibility
    filepath = os.path.join(IMAGES_DIR, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(svg_content)

if __name__ == '__main__':
    for filename, title, emoji, col1, col2 in IMAGES:
        generate_svg_image(filename, title, emoji, col1, col2)
    print(f"Generated {len(IMAGES)} image assets successfully in {IMAGES_DIR}")
