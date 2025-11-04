from PIL import Image, ImageDraw, ImageFont
import os

def create_loma_logo(size=200):
    """Crée un logo attractif pour l'application Loma"""
    
    # Créer une image avec fond transparent
    img = Image.new('RGBA', (size, size), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    
    # Couleurs
    red = (220, 38, 38, 255)  # Rouge
    green = (22, 163, 74, 255)  # Vert
    white = (255, 255, 255, 255)
    
    # Dessiner un cercle de fond vert
    margin = 10
    draw.ellipse([margin, margin, size-margin, size-margin], fill=green)
    
    # Dessiner une maison stylisée
    house_margin = size * 0.25
    house_width = size - (house_margin * 2)
    house_height = house_width * 0.7
    house_x = house_margin
    house_y = size * 0.35
    
    # Toit (triangle rouge)
    roof_points = [
        (size // 2, house_y - house_height * 0.3),  # Sommet
        (house_x, house_y + house_height * 0.1),  # Gauche
        (house_x + house_width, house_y + house_height * 0.1)  # Droite
    ]
    draw.polygon(roof_points, fill=red)
    
    # Corps de la maison (rectangle blanc)
    body_y = house_y + house_height * 0.1
    body_height = house_height * 0.6
    draw.rectangle(
        [house_x + house_width * 0.15, body_y, 
         house_x + house_width * 0.85, body_y + body_height],
        fill=white
    )
    
    # Porte (rectangle rouge)
    door_width = house_width * 0.2
    door_height = body_height * 0.5
    door_x = size // 2 - door_width // 2
    door_y = body_y + body_height - door_height
    draw.rectangle([door_x, door_y, door_x + door_width, door_y + door_height], fill=red)
    
    # Fenêtres (carrés blancs avec bordure)
    window_size = house_width * 0.12
    window_y = body_y + body_height * 0.25
    
    # Fenêtre gauche
    window_left_x = house_x + house_width * 0.25
    draw.rectangle(
        [window_left_x, window_y, window_left_x + window_size, window_y + window_size],
        fill=green, outline=white, width=2
    )
    
    # Fenêtre droite
    window_right_x = house_x + house_width * 0.63
    draw.rectangle(
        [window_right_x, window_y, window_right_x + window_size, window_y + window_size],
        fill=green, outline=white, width=2
    )
    
    # Sauvegarder l'image
    if not os.path.exists('assets'):
        os.makedirs('assets')
    
    img.save('assets/loma_logo.png', 'PNG')
    
    # Créer aussi une version plus petite pour l'icône
    small_img = img.resize((64, 64), Image.Resampling.LANCZOS)
    small_img.save('assets/loma_icon.png', 'PNG')
    
    return 'assets/loma_logo.png'

def create_notification_badge(size=30):
    """Crée un badge de notification rouge"""
    img = Image.new('RGBA', (size, size), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    
    red = (220, 38, 38, 255)
    draw.ellipse([0, 0, size, size], fill=red)
    
    img.save('assets/notification_badge.png', 'PNG')
    return 'assets/notification_badge.png'

if __name__ == "__main__":
    create_loma_logo()
    create_notification_badge()
    print("Logo et assets créés avec succès!")
