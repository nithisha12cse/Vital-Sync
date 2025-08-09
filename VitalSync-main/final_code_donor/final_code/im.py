from PIL import Image, ImageDraw, ImageFont

# Load a font that supports both English and Hindi
font_path = "Roboto-Regular.ttf"  # Change this to an available Unicode font
font_title = ImageFont.truetype(font_path, 24)
font_text = ImageFont.truetype(font_path, 18)

# Create an image with a white background
img = Image.new('RGB', (600, 800), color=(255, 255, 255))
draw = ImageDraw.Draw(img)

# Title text
draw.text((150, 50), "Government of India", fill="black", font=font_title)
draw.text((80, 90), "Unique Identification Authority of India", fill="black", font=font_title)

# Aadhaar title
draw.text((250, 140), "Aadhaar", fill="black", font=font_title)
draw.text((250, 180), "आधार", fill="black", font=font_title)

# Personal details
draw.text((50, 240), "Name: John Doe", fill="black", font=font_text)
draw.text((50, 270), "जॉन डो", fill="black", font=font_text)

draw.text((50, 300), "Date of Birth: 01/01/1990", fill="black", font=font_text)
draw.text((50, 330), "Gender: Male / पुरुष", fill="black", font=font_text)

draw.text((50, 360), "Address: 123 Main Street, New Delhi, India", fill="black", font=font_text)
draw.text((50, 390), "पता: १२३ मेन स्ट्रीट, नई दिल्ली, भारत", fill="black", font=font_text)

# Aadhaar Number
draw.text((50, 450), "Aadhaar Number:", fill="black", font=font_title)
draw.text((50, 490), "3650 9932 9389", fill="black", font=font_title)

# Save the image
image_filename = "Aadhaar_Details4.png"
img.save(image_filename)

print(f"Image saved as {image_filename}")
