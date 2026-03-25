from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1800, 1100
BG = (245, 248, 252)
BOX_FILL = (255, 255, 255)
BOX_OUTLINE = (52, 73, 94)
TITLE_COLOR = (22, 44, 66)
TEXT_COLOR = (35, 55, 75)
LINE_COLOR = (41, 128, 185)


def load_font(size: int):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Supplemental/Helvetica.ttc",
        "/System/Library/Fonts/Supplemental/Tahoma.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def text_width(draw, text, font):
    left, _, right, _ = draw.textbbox((0, 0), text, font=font)
    return right - left


def wrap_text(draw, text, font, max_width):
    words = text.split()
    if not words:
        return [""]

    wrapped = []
    current = words[0]
    for word in words[1:]:
        candidate = f"{current} {word}"
        if text_width(draw, candidate, font) <= max_width:
            current = candidate
        else:
            wrapped.append(current)
            current = word
    wrapped.append(current)
    return wrapped


def draw_box(draw, rect, title, lines, title_font, body_font):
    x1, y1, x2, y2 = rect
    draw.rounded_rectangle(rect, radius=20, fill=BOX_FILL, outline=BOX_OUTLINE, width=3)
    draw.text((x1 + 18, y1 + 16), title, fill=TITLE_COLOR, font=title_font)

    content_max_width = (x2 - x1) - 36
    y = y1 + 58
    for line in lines:
        for wrapped_line in wrap_text(draw, line, body_font, content_max_width):
            draw.text((x1 + 18, y), wrapped_line, fill=TEXT_COLOR, font=body_font)
            y += 28


def connect(draw, start, end):
    draw.line([start, end], fill=LINE_COLOR, width=5)
    arrow = 12
    ex, ey = end
    sx, sy = start
    if ex > sx:
        draw.polygon([(ex, ey), (ex - arrow, ey - arrow // 2), (ex - arrow, ey + arrow // 2)], fill=LINE_COLOR)
    elif ex < sx:
        draw.polygon([(ex, ey), (ex + arrow, ey - arrow // 2), (ex + arrow, ey + arrow // 2)], fill=LINE_COLOR)
    elif ey > sy:
        draw.polygon([(ex, ey), (ex - arrow // 2, ey - arrow), (ex + arrow // 2, ey - arrow)], fill=LINE_COLOR)
    else:
        draw.polygon([(ex, ey), (ex - arrow // 2, ey + arrow), (ex + arrow // 2, ey + arrow)], fill=LINE_COLOR)


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)

    title_font = load_font(36)
    box_title_font = load_font(28)
    body_font = load_font(22)
    caption_font = load_font(20)

    draw.text((70, 40), "Eureka Server Microservices - Application Structure", fill=TITLE_COLOR, font=title_font)

    discovery = (720, 150, 1120, 330)
    gateway = (690, 470, 1150, 700)
    users = (170, 790, 760, 1020)
    account = (1040, 790, 1630, 1020)

    draw_box(
        draw,
        discovery,
        "photoappdiscoveryservice",
        [
            "Role: Eureka Server",
            "Port: 8010",
            "Service Registry + Discovery",
        ],
        box_title_font,
        body_font,
    )

    draw_box(
        draw,
        gateway,
        "api-gateway",
        [
            "Role: API Gateway (WebFlux)",
            "Port: 8082",
            "Routes to users-ws and account-ws",
            "Discovery Locator enabled",
        ],
        box_title_font,
        body_font,
    )

    draw_box(
        draw,
        users,
        "photoapp-apiusers (users-ws)",
        [
            "Role: User Service",
            "Port: random (${PORT:0})",
            "Endpoints: /users/status/check, /users, /users/whoami",
            "Tech: Spring Security + JPA + H2",
        ],
        box_title_font,
        body_font,
    )

    draw_box(
        draw,
        account,
        "photoappapi-accountmanagement (account-ws)",
        [
            "Role: Account Service",
            "Port: random (0)",
            "Endpoint: /account/status/check",
        ],
        box_title_font,
        body_font,
    )

    connect(draw, (920, 330), (920, 470))
    # Start both downward arrows exactly from the gateway bottom border (y=700).
    connect(draw, (760, 700), (760, 790))
    connect(draw, (1080, 700), (1080, 790))

    draw.text((928, 390), "register/discover", fill=TEXT_COLOR, font=caption_font)
    draw.text((575, 720), "lb://users-ws", fill=TEXT_COLOR, font=caption_font)
    draw.text((1120, 720), "lb://account-ws", fill=TEXT_COLOR, font=caption_font)

    out_path = "app-structure.jpg"
    image.save(out_path, format="JPEG", quality=95)
    print(f"Generated {out_path}")


if __name__ == "__main__":
    main()
