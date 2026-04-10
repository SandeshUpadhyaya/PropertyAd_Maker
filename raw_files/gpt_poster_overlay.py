import os, json, io, textwrap, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
from typing import Dict, List, Tuple, Optional

# ============================================================================
# TEXT PARSING & LAYOUT GENERATION
# ============================================================================

def parse_marketing_text(marketing_text: str) -> Dict[str, any]:
    """
    Parse marketing copy from ocr_masking.generate_property_marketing_text() 
    into structured components: title, tagline, bullets, cta.
    
    Expected format:
    PROJECT NAME
    One-line tagline
    • Key point 1
    • Key point 2
    • Key point 3
    Strong call-to-action
    """
    lines = [line.strip() for line in marketing_text.split('\n') if line.strip()]
    
    if not lines:
        return {"title": "Property", "tagline": "", "bullets": [], "cta": "Enquire Now"}
    
    # Title is first line
    title = lines[0]
    tagline = ""
    bullets = []
    cta = ""
    
    # Parse remaining lines
    cta_keywords = ["call", "enquire", "contact", "visit", "whatsapp", "email", "now", "today"]
    
    for i, line in enumerate(lines[1:], 1):
        # Check if line is a bullet point
        if line.startswith(('•', '-', '•', '○')) or (i > 1 and len(line) < 100 and not any(kw in line.lower() for kw in cta_keywords)):
            # Remove bullet symbol
            clean_bullet = re.sub(r'^[•\-○]\s*', '', line)
            if clean_bullet and len(bullets) < 5:
                bullets.append(clean_bullet)
        # Check if line might be CTA
        elif any(kw in line.lower() for kw in cta_keywords):
            cta = line
        # Second line is typically tagline
        elif not tagline and i == 1:
            tagline = line
    
    # Fallback CTA if not found
    if not cta:
        cta = "Enquire Now"
    
    return {
        "title": title,
        "tagline": tagline,
        "bullets": bullets[:5],  # Max 5 bullets
        "cta": cta
    }


def generate_layout_with_positioning(
    parsed_text: Dict[str, any],
    image_width: int,
    image_height: int,
    style: str = "professional"
) -> Dict[str, any]:
    """
    Generate layout positioning for text elements on image.
    No external API calls - purely algorithmic layout.
    
    Styles: 'professional', 'luxury', 'modern', 'bold'
    """
    
    layout_configs = {
        "professional": {
            "title_size": int(image_height * 0.08),
            "tagline_size": int(image_height * 0.04),
            "bullet_size": int(image_height * 0.03),
            "cta_size": int(image_height * 0.035),
            "title_y": int(image_height * 0.08),
            "title_x": int(image_width * 0.05),
            "bg_opacity": 0.75,
            "title_color": (255, 255, 255, 255),
            "text_color": (255, 255, 255, 255),
            "bg_color": (0, 0, 0, 140),
            "cta_bg_color": (220, 80, 30, 220),
            "shadow_offset": 3,
            "shadow_blur": 4,
        },
        "luxury": {
            "title_size": int(image_height * 0.09),
            "tagline_size": int(image_height * 0.035),
            "bullet_size": int(image_height * 0.025),
            "cta_size": int(image_height * 0.03),
            "title_y": int(image_height * 0.1),
            "title_x": int(image_width * 0.08),
            "bg_opacity": 0.85,
            "title_color": (218, 165, 32, 255),  # Goldenrod
            "text_color": (240, 240, 240, 255),
            "bg_color": (20, 20, 30, 160),
            "cta_bg_color": (218, 165, 32, 240),
            "shadow_offset": 4,
            "shadow_blur": 6,
        },
        "modern": {
            "title_size": int(image_height * 0.07),
            "tagline_size": int(image_height * 0.035),
            "bullet_size": int(image_height * 0.03),
            "cta_size": int(image_height * 0.033),
            "title_y": int(image_height * 0.12),
            "title_x": int(image_width * 0.05),
            "bg_opacity": 0.6,
            "title_color": (255, 255, 255, 255),
            "text_color": (245, 245, 245, 255),
            "bg_color": (50, 50, 60, 120),
            "cta_bg_color": (0, 150, 200, 220),
            "shadow_offset": 2,
            "shadow_blur": 3,
        },
        "bold": {
            "title_size": int(image_height * 0.1),
            "tagline_size": int(image_height * 0.045),
            "bullet_size": int(image_height * 0.035),
            "cta_size": int(image_height * 0.04),
            "title_y": int(image_height * 0.05),
            "title_x": int(image_width * 0.05),
            "bg_opacity": 0.9,
            "title_color": (255, 255, 255, 255),
            "text_color": (255, 255, 255, 255),
            "bg_color": (200, 80, 30, 200),  # Orange
            "cta_bg_color": (255, 100, 0, 240),
            "shadow_offset": 5,
            "shadow_blur": 5,
        }
    }
    
    config = layout_configs.get(style, layout_configs["professional"])
    
    # Calculate positions
    title_y = config["title_y"]
    tagline_y = title_y + config["title_size"] + int(image_height * 0.02)
    bullets_y = tagline_y + config["tagline_size"] + int(image_height * 0.02)
    bullet_line_height = config["bullet_size"] * 1.4
    
    # Ensure bullets don't extend too far down (leave space for CTA)
    # Max bullets should end before CTA button area
    max_bullets_y = image_height - int(image_height * 0.15)
    
    # CTA at bottom with safe margin
    cta_y = image_height - int(image_height * 0.08)
    
    return {
        "title": {
            "text": parsed_text["title"],
            "x": config["title_x"],
            "y": title_y,
            "font_size": config["title_size"],
            "color": config["title_color"],
            "weight": "bold",
            "align": "left",
            "has_background": True,
            "bg_color": config["bg_color"],
        },
        "tagline": {
            "text": parsed_text["tagline"],
            "x": config["title_x"],
            "y": tagline_y,
            "font_size": config["tagline_size"],
            "color": config["text_color"],
            "weight": "normal",
            "align": "left",
            "has_background": True,
            "bg_color": config["bg_color"],
        } if parsed_text["tagline"] else None,
        "bullets": [
            {
                "text": bullet,
                "x": config["title_x"],
                "y": bullets_y + (i * bullet_line_height),
                "font_size": config["bullet_size"],
                "color": config["text_color"],
                "weight": "normal",
                "align": "left",
                "has_background": False,
            }
            for i, bullet in enumerate(parsed_text["bullets"][:4])
        ],
        "cta": {
            "text": parsed_text["cta"],
            "x": int(image_width * 0.85),  # Adjusted from 0.95 to allow for right alignment
            "y": cta_y,
            "font_size": config["cta_size"],
            "color": (255, 255, 255, 255),
            "weight": "bold",
            "align": "right",
            "has_background": True,
            "bg_color": config["cta_bg_color"],
            "padding": (15, 10),  # (horizontal, vertical)
        },
        "style_config": config,
    }


def generate_layout_with_gpt(text, image_width, image_height, model="gpt-4.1"):
    """
    Legacy function kept for backwards compatibility.
    Now uses parse_marketing_text + generate_layout_with_positioning.
    """
    try:
        parsed = parse_marketing_text(text)
        layout = generate_layout_with_positioning(parsed, image_width, image_height)
        return json.dumps(layout)  # Return as JSON string for compatibility
    except Exception as e:
        print(f"Error in generate_layout_with_gpt: {e}")
        return json.dumps({
            "title": {"text": "Property", "x": 50, "y": 50, "font_size": 40},
            "bullets": [],
            "cta": {"text": "Enquire Now"}
        })


# ============================================================================
# ADVANCED TEXT RENDERING WITH EFFECTS
# ============================================================================

def parse_color(color_str):
    """Return an RGBA tuple for PIL from CSS-style color strings."""
    if isinstance(color_str, tuple) and len(color_str) in (3, 4):
        return tuple(int(c) for c in color_str)

    c = str(color_str).strip()
    try:
        if c.startswith("#"):
            c = c.lstrip("#")
            if len(c) == 3:
                c = ''.join(ch*2 for ch in c)
            if len(c) == 6:
                r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
                return (r, g, b, 255)
            if len(c) == 8:
                r, g, b, a = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), int(c[6:8], 16)
                return (r, g, b, a)
        if c.startswith("rgba"):
            nums = c[c.find("(")+1:c.find(")")].split(",")
            if len(nums) >= 4:
                r = int(nums[0].strip()); g = int(nums[1].strip()); b = int(nums[2].strip())
                alpha = float(nums[3].strip())
                return (r, g, b, int(alpha * 255))
        if c.startswith("rgb"):
            nums = c[c.find("(")+1:c.find(")")].split(",")
            if len(nums) >= 3:
                r = int(nums[0].strip()); g = int(nums[1].strip()); b = int(nums[2].strip())
                return (r, g, b, 255)
    except Exception:
        pass

    # Fallback: white
    return (255, 255, 255, 255)


def get_font(size: int, weight: str = "normal", fallback_to_default: bool = True) -> ImageFont.FreeTypeFont:
    """
    Load a TrueType font. Tries common system font paths.
    Falls back to default PIL font if TrueType unavailable.
    
    Args:
        size: Font size in pixels
        weight: 'normal', 'bold', 'italic'
        fallback_to_default: If True, returns default font on error
    """
    # Common system font paths (Windows, Linux, Mac)
    font_paths = [
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if weight == "bold" else "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if weight == "bold" else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "arial.ttf",
        "arial.ttc",
    ]
    
    for font_path in font_paths:
        try:
            if os.path.exists(font_path):
                return ImageFont.truetype(font_path, int(size))
        except Exception:
            continue
    
    # Fallback
    if fallback_to_default:
        try:
            return ImageFont.load_default()
        except Exception:
            pass
    
    return None


def create_rounded_rect_background(
    image: Image.Image,
    x: int,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    bg_color: Tuple[int, int, int, int],
    padding: Tuple[int, int] = (10, 8),
    radius: int = 5
) -> Tuple[int, int, int, int]:
    """
    Create a rounded rectangle background for text.
    Returns the bounding box (x1, y1, x2, y2).
    """
    # Calculate text bounds
    draw_temp = ImageDraw.Draw(image)
    bbox = draw_temp.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    # Add padding
    total_width = text_width + padding[0] * 2
    total_height = text_height + padding[1] * 2
    
    # Position with offset
    x1 = x - padding[0]
    y1 = y - padding[1]
    x2 = x1 + total_width
    y2 = y1 + total_height
    
    return (x1, y1, x2, y2)


def render_text_with_drop_shadow(
    image: Image.Image,
    draw: ImageDraw.ImageDraw,
    text: str,
    position: Tuple[int, int],
    font: ImageFont.FreeTypeFont,
    text_color: Tuple[int, int, int, int],
    shadow_offset: int = 3,
    shadow_blur: int = 4,
    shadow_color: Tuple[int, int, int, int] = (0, 0, 0, 180)
):
    """
    Render text with drop shadow effect.
    Shadow creates depth and improves readability.
    All text stays within image boundaries.
    """
    x, y = position
    
    # Get text bounds to check if it fits
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    # Calculate bounds with shadow offset and blur
    margin = shadow_offset + shadow_blur + 5
    
    # Clamp position to ensure text stays within image
    x = max(margin, min(x, image.width - text_width - margin))
    y = max(margin, min(y, image.height - text_height - margin))
    
    # Create shadow layer for blur effect
    shadow_layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow_layer)
    
    # Draw shadow (multiple offset passes for blur effect)
    for offset in range(1, shadow_offset + 1):
        alpha = int(shadow_color[3] * (1 - offset / (shadow_offset + 1)))
        shadow_color_adj = shadow_color[:3] + (alpha,)
        shadow_draw.text(
            (x + offset, y + offset),
            text,
            font=font,
            fill=shadow_color_adj
        )
    
    # Optional blur for softer shadow
    if shadow_blur > 0:
        shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=shadow_blur))
    
    # Composite shadow onto main image
    image.paste(shadow_layer, (0, 0), shadow_layer)
    
    # Draw main text on top with clamped position
    draw.text((x, y), text, font=font, fill=text_color)


def render_background_box(
    image: Image.Image,
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    bg_color: Tuple[int, int, int, int],
    padding: Tuple[int, int] = (10, 8),
    corner_radius: int = 8
):
    """
    Render a semi-transparent background box behind text for readability.
    Automatically clamps box to fit within image boundaries.
    """
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    # Create box coords with padding
    x1 = x - padding[0]
    y1 = y - padding[1]
    x2 = x + text_width + padding[0]
    y2 = y + text_height + padding[1]
    
    # Clamp to image boundaries
    margin = 2
    x1 = max(margin, x1)
    y1 = max(margin, y1)
    x2 = min(image.width - margin, x2)
    y2 = min(image.height - margin, y2)
    
    # Draw rounded rectangle background
    if corner_radius > 0:
        # Create a separate image for the box with transparency
        box_layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
        box_draw = ImageDraw.Draw(box_layer)
        box_draw.rounded_rectangle([x1, y1, x2, y2], radius=corner_radius, fill=bg_color)
        image.paste(box_layer, (0, 0), box_layer)
    else:
        draw.rectangle([x1, y1, x2, y2], fill=bg_color)


def render_text_with_background_and_shadow(
    image: Image.Image,
    draw: ImageDraw.ImageDraw,
    text: str,
    position: Tuple[int, int],
    font: ImageFont.FreeTypeFont,
    text_color: Tuple[int, int, int, int] = (255, 255, 255, 255),
    bg_color: Optional[Tuple[int, int, int, int]] = None,
    has_shadow: bool = True,
    shadow_offset: int = 3,
    shadow_blur: int = 3,
    padding: Tuple[int, int] = (10, 8),
):
    """
    Render text with optional background box and drop shadow.
    This is the main rendering function for professional text.
    Ensures all text and effects stay within image boundaries.
    """
    x, y = position
    
    # Get text dimensions to perform bounds checking
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    # Calculate required space with padding and effects
    margin = 15  # Margin for shadow, blur, and background padding
    
    # Clamp position to ensure text stays within bounds
    x = max(margin, min(x, image.width - text_width - margin))
    y = max(margin, min(y, image.height - text_height - margin))
    
    # Render background if specified
    if bg_color:
        render_background_box(image, draw, x, y, text, font, bg_color, padding)
    
    # Render text with shadow
    if has_shadow:
        render_text_with_drop_shadow(
            image, draw, text, (x, y), font, text_color,
            shadow_offset=shadow_offset,
            shadow_blur=shadow_blur
        )
    else:
        draw.text((x, y), text, font=font, fill=text_color)


def wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> str:
    """
    Wrap text to fit within max_width using the given font.
    Returns wrapped text with newlines.
    """
    draw = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    
    words = text.split()
    lines = []
    current_line = []
    
    for word in words:
        test_line = " ".join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        text_width = bbox[2] - bbox[0]
        
        if text_width <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = [word]
    
    if current_line:
        lines.append(" ".join(current_line))
    
    return "\n".join(lines)


def estimate_image_brightness(image: Image.Image) -> float:
    """
    Estimate overall brightness of image (0.0 = dark, 1.0 = bright).
    Used to determine if text should be white or black.
    """
    img_np = np.array(image.convert("RGB"))
    brightness = np.mean(img_np) / 255.0
    return brightness


# ============================================================================
# MAIN OVERLAY FUNCTION
# ============================================================================

def overlay_text_on_image(
    image: Image.Image,
    marketing_text: str,
    style: str = "professional",
    output_path: Optional[str] = None
) -> Image.Image:
    """
    Main function to overlay styled marketing text on a property image.
    
    Args:
        image: PIL Image object (must be RGB or RGBA)
        marketing_text: Marketing copy text from ocr_masking.generate_property_marketing_text()
        style: Layout style ('professional', 'luxury', 'modern', 'bold')
        output_path: Optional path to save the result
    
    Returns:
        PIL Image with overlaid text
    
    Usage:
        from PIL import Image
        from ocr_masking import ocr_masking
        from gpt_poster_overlay import overlay_text_on_image
        
        # Get cleaned image and marketing text
        ocr = ocr_masking(image_file)
        cleaned_img, marketing_text = ocr.ocr_detection()
        
        # Create PIL Image from cleaned_img (numpy array)
        pil_img = Image.fromarray(cleaned_img)
        
        # Overlay text
        final_img = overlay_text_on_image(pil_img, marketing_text, style="professional")
        final_img.save("output.png")
    """
    
    # Ensure image is RGBA for transparency support
    if image.mode != "RGBA":
        image = image.convert("RGBA")
    
    # Parse marketing text into components
    parsed_text = parse_marketing_text(marketing_text)
    
    # Generate layout positions and styles
    layout = generate_layout_with_positioning(
        parsed_text,
        image.width,
        image.height,
        style=style
    )
    
    # Create drawing context
    draw = ImageDraw.Draw(image)
    
    # Render title
    if layout.get("title"):
        title_block = layout["title"]
        font = get_font(title_block["font_size"], weight="bold")
        render_text_with_background_and_shadow(
            image, draw,
            text=title_block["text"],
            position=(title_block["x"], title_block["y"]),
            font=font,
            text_color=title_block["color"],
            bg_color=title_block.get("bg_color"),
            has_shadow=True,
            shadow_offset=layout["style_config"]["shadow_offset"],
            shadow_blur=layout["style_config"]["shadow_blur"],
            padding=(15, 10)
        )
    
    # Render tagline
    if layout.get("tagline") and layout["tagline"]:
        tagline_block = layout["tagline"]
        font = get_font(tagline_block["font_size"])
        render_text_with_background_and_shadow(
            image, draw,
            text=tagline_block["text"],
            position=(tagline_block["x"], tagline_block["y"]),
            font=font,
            text_color=tagline_block["color"],
            bg_color=tagline_block.get("bg_color"),
            has_shadow=True,
            shadow_offset=layout["style_config"]["shadow_offset"],
            shadow_blur=layout["style_config"]["shadow_blur"],
            padding=(12, 8)
        )
    
    # Render bullet points
    if layout.get("bullets"):
        for bullet_block in layout["bullets"]:
            font = get_font(bullet_block["font_size"])
            # Add bullet symbol
            bullet_text = "• " + bullet_block["text"]
            render_text_with_background_and_shadow(
                image, draw,
                text=bullet_text,
                position=(bullet_block["x"], bullet_block["y"]),
                font=font,
                text_color=bullet_block["color"],
                bg_color=None,  # No background for bullets
                has_shadow=True,
                shadow_offset=layout["style_config"]["shadow_offset"],
                shadow_blur=layout["style_config"]["shadow_blur"],
                padding=(8, 0)
            )
    
    # Render CTA button with prominent background
    if layout.get("cta"):
        cta_block = layout["cta"]
        font = get_font(cta_block["font_size"], weight="bold")
        render_text_with_background_and_shadow(
            image, draw,
            text=cta_block["text"],
            position=(cta_block["x"], cta_block["y"]),
            font=font,
            text_color=cta_block["color"],
            bg_color=cta_block.get("bg_color"),
            has_shadow=True,
            shadow_offset=layout["style_config"]["shadow_offset"],
            shadow_blur=layout["style_config"]["shadow_blur"],
            padding=cta_block.get("padding", (15, 10))
        )
    
    # Save if output path provided
    if output_path:
        image.save(output_path, format="PNG")
        print(f"✓ Overlay complete. Saved to: {output_path}")
    
    return image


def overlay_with_gpt_image_edit(image_path, marketing_text, output_path):
    """
    Wrapper function for backwards compatibility.
    Works with both file paths and PIL Images.
    
    Args:
        image_path: Path to image file or PIL Image object
        marketing_text: Marketing text string or path to text file
        output_path: Path to save output image
    """
    # Handle image loading
    if isinstance(image_path, str):
        try:
            image = Image.open(image_path).convert("RGBA")
        except Exception as e:
            print(f"Error loading image: {e}")
            return None
    else:
        image = image_path
    
    # Handle text loading
    if isinstance(marketing_text, str):
        if os.path.isfile(marketing_text):
            try:
                with open(marketing_text, 'r', encoding='utf-8') as f:
                    marketing_text = f.read()
            except Exception as e:
                print(f"Error reading text file: {e}")
                return None
        # else: marketing_text is already a string
    
    # Apply overlay
    try:
        result = overlay_text_on_image(image, marketing_text, style="professional", output_path=output_path)
        return result
    except Exception as e:
        print(f"Error during overlay: {e}")
        return None


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 3:
        print("Usage: python gpt_poster_overlay.py <image_path> <marketing_text_or_file> [output_path] [style]")
        print("\nExample:")
        print("  python gpt_poster_overlay.py photo.png 'Amazing Property!' output.png professional")
        print("\nStyles: professional (default), luxury, modern, bold")
        sys.exit(1)

    image_path = sys.argv[1]
    marketing_text_input = sys.argv[2]
    output_path = sys.argv[3] if len(sys.argv) > 3 else "output_overlay.png"
    style = sys.argv[4] if len(sys.argv) > 4 else "professional"

    # Load image
    try:
        image = Image.open(image_path).convert("RGBA")
        print(f"✓ Loaded image: {image_path} ({image.width}x{image.height})")
    except Exception as e:
        print(f"✗ Error loading image: {e}")
        sys.exit(1)

    # Load or use marketing text
    marketing_text = marketing_text_input
    if os.path.isfile(marketing_text_input):
        try:
            with open(marketing_text_input, 'r', encoding='utf-8') as f:
                marketing_text = f.read()
            print(f"✓ Loaded text from file: {marketing_text_input}")
        except Exception as e:
            print(f"✗ Error reading text file: {e}")
            sys.exit(1)
    else:
        print(f"✓ Using provided marketing text")

    # Apply overlay
    try:
        result = overlay_text_on_image(image, marketing_text, style=style, output_path=output_path)
        print(f"\n✓ Success! Styled as: {style}")
    except Exception as e:
        print(f"✗ Error during overlay: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
