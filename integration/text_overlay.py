import os, re, io
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from typing import Dict, Tuple, Optional

class text_overlay:
    def __init__(self, img, prompt_txt):
        self.img = img
        if isinstance(self.img, str):
            self.img = Image.open(self.img)
        if isinstance(self.img, bytes): 
            self.img = Image.open(io.BytesIO(self.img))   
        self.prompt_txt = prompt_txt

    def parse_marketing_text(self,marketing_text: str) -> Dict[str, any]:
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
    
    def generate_layout_with_positioning(self,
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
    
    def get_font(self,size: int, weight: str = "normal", fallback_to_default: bool = True) -> ImageFont.FreeTypeFont:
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
    
    def render_text_with_drop_shadow(self,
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
    
    def render_background_box(self,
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

    
    def render_text_with_background_and_shadow(self,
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
            self.render_background_box(image, draw, x, y, text, font, bg_color, padding)
        
        # Render text with shadow
        if has_shadow:
            self.render_text_with_drop_shadow(
                image, draw, text, (x, y), font, text_color,
                shadow_offset=shadow_offset,
                shadow_blur=shadow_blur
            )
        else:
            draw.text((x, y), text, font=font, fill=text_color)

    def render_background_box(self,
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


    def overlay_text_on_image(self,
    style: str = "professional",
    ) -> Image.Image:
        
        # Ensure image is RGBA for transparency support
        if self.img.mode != "RGBA":
            self.img = self.img.convert("RGBA")
        
        # Parse marketing text into components
        parsed_text = self.parse_marketing_text(self.prompt_txt)
        
        # Generate layout positions and styles
        layout = self.generate_layout_with_positioning(
            parsed_text,
            self.img.width,
            self.img.height,
            style=style
        )
        
        # Create drawing context
        draw = ImageDraw.Draw(self.img)
        
        # Render title
        if layout.get("title"):
            title_block = layout["title"]
            font = self.get_font(title_block["font_size"], weight="bold")
            self.render_text_with_background_and_shadow(
                self.img, draw,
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
            font = self.get_font(tagline_block["font_size"])
            self.render_text_with_background_and_shadow(
                self.img, draw,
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
                font = self.get_font(bullet_block["font_size"])
                # Add bullet symbol
                bullet_text = "• " + bullet_block["text"]
                self.render_text_with_background_and_shadow(
                    self.img, draw,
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
            font = self.get_font(cta_block["font_size"], weight="bold")
            self.render_text_with_background_and_shadow(
                self.img, draw,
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
        # if output_path:
        #     self.img.save(output_path, format="PNG")
        #     print(f"✓ Overlay complete. Saved to: {output_path}")
        
        return self.img