import pygame
import math
import sys

pygame.init()

# تمام‌صفحه برای اندروید (روی ویندوز هم پنجره باز می‌کند)
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
W, H = screen.get_size()
pygame.display.set_caption("Basketball")

clock = pygame.time.Clock()
font = pygame.font.Font(None, 28)
font_big = pygame.font.Font(None, 44)

# ابعاد منطقی ثابت (900x600) که روی هر صفحه‌ای مقیاس می‌شود
BW, BH = 900, 600
base = pygame.Surface((BW, BH))

G = 900.0
start_x, start_y = 130, 460
target_x, target_y = 650, 240
BALL_R = 16
ENTRY_DEG = 50.0


def calculate_shot(entry_deg):
    dx = target_x - start_x
    dy = target_y - start_y
    beta = math.radians(entry_deg)
    tan_beta = math.tan(beta)

    denom = 2.0 * (dx * tan_beta - dy)
    vx_sq = G * dx * dx / denom
    vx = math.sqrt(vx_sq)

    t_hit = dx / vx
    vy_target = vx * tan_beta
    vy0 = vy_target - G * t_hit

    speed = math.hypot(vx, vy0)
    launch_angle = math.degrees(math.atan2(-vy0, vx))
    return vx, vy0, speed, launch_angle, t_hit


def ball_pos(t, vx, vy0):
    x = start_x + vx * t
    y = start_y + vy0 * t + 0.5 * G * t * t
    return x, y


def draw_basketball(surf, x, y, r):
    pygame.draw.circle(surf, (235, 115, 30), (int(x), int(y)), r)
    pygame.draw.circle(surf, (80, 40, 10), (int(x), int(y)), r, 2)
    pygame.draw.line(surf, (80, 40, 10), (int(x - r), int(y)), (int(x + r), int(y)), 2)
    pygame.draw.line(surf, (80, 40, 10), (int(x), int(y - r)), (int(x), int(y + r)), 2)
    rect = pygame.Rect(int(x - r * 0.65), int(y - r), int(r * 1.3), int(r * 2))
    pygame.draw.arc(surf, (80, 40, 10), rect, -math.pi / 2, math.pi / 2, 2)


def draw_hoop_back(surf):
    pygame.draw.rect(surf, (220, 220, 220), (target_x + 46, target_y - 80, 12, 130), border_radius=3)
    pygame.draw.rect(surf, (255, 90, 0), (target_x + 46, target_y - 60, 12, 70), 2)

    rx, ry = 46, 12
    back_pts = []
    for i in range(18):
        a = math.pi + (math.pi * i / 17)
        back_pts.append((target_x + rx * math.cos(a), target_y + ry * math.sin(a)))
    pygame.draw.lines(surf, (200, 70, 0), False, back_pts, 4)

    for i in range(-3, 4):
        x_top = target_x + i * 12
        x_bot = target_x + i * 6
        pygame.draw.line(surf, (150, 160, 170), (x_top, target_y + 4), (x_bot, target_y + 95), 1)


def draw_hoop_front(surf):
    rx, ry = 46, 12
    front_pts = []
    for i in range(18):
        a = math.pi * i / 17
        front_pts.append((target_x + rx * math.cos(a), target_y + ry * math.sin(a)))
    pygame.draw.lines(surf, (255, 100, 0), False, front_pts, 5)

    for i in range(-3, 4):
        x_top = target_x + i * 12
        x_bot = target_x + i * 6
        pygame.draw.line(surf, (220, 230, 240), (x_top, target_y + 6), (x_bot, target_y + 95), 2)

    pygame.draw.line(surf, (220, 230, 240), (target_x - 20, target_y + 95), (target_x + 20, target_y + 95), 2)


def draw_button(surf, rect, text, active=False):
    color = (60, 130, 200) if active else (45, 70, 95)
    pygame.draw.rect(surf, color, rect, border_radius=12)
    pygame.draw.rect(surf, (180, 220, 255), rect, 2, border_radius=12)
    txt = font.render(text, True, (255, 255, 255))
    surf.blit(txt, (rect.centerx - txt.get_width() // 2, rect.centery - txt.get_height() // 2))


# محاسبه اولیه
vx, vy0, speed, launch_angle, t_hit = calculate_shot(ENTRY_DEG)

t = 0.0
running = True

# دکمه‌های لمسی در مختصات منطقی 900x600
btn_minus = pygame.Rect(20, 520, 150, 60)
btn_plus = pygame.Rect(190, 520, 150, 60)
btn_shoot = pygame.Rect(680, 520, 200, 60)

while running:
    dt = clock.tick(60) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        mx = my = None
        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
        elif event.type == pygame.FINGERDOWN:
            mx, my = event.x * W, event.y * H

        if mx is not None:
            # تبدیل مختصات لمس/ماوس به مختصات منطقی 900x600
            lx = mx * BW / W
            ly = my * BH / H
            pos = (lx, ly)
            if btn_minus.collidepoint(pos):
                ENTRY_DEG = max(35.0, ENTRY_DEG - 5.0)
                vx, vy0, speed, launch_angle, t_hit = calculate_shot(ENTRY_DEG)
                t = 0.0
            elif btn_plus.collidepoint(pos):
                ENTRY_DEG = min(75.0, ENTRY_DEG + 5.0)
                vx, vy0, speed, launch_angle, t_hit = calculate_shot(ENTRY_DEG)
                t = 0.0
            elif btn_shoot.collidepoint(pos):
                t = 0.0
            else:
                # لمس هر جای دیگر صفحه = پرتاب مجدد
                t = 0.0

            t += dt
            if t > t_hit + 1.5:
                t = 0.0

            base.fill((20, 28, 38))
            pygame.draw.line(base, (70, 90, 110), (0, BH - 20), (BW, BH - 20), 3)

            # مسیر پیش‌بینی
            for i in range(0, int(t_hit * 60) + 1, 2):
                px, py = ball_pos(i / 60.0, vx, vy0)
                if 0 <= px < BW and 0 <= py < BH:
                    pygame.draw.circle(base, (70, 160, 230), (int(px), int(py)), 2)

            draw_hoop_back(base)

            bx, by = ball_pos(t, vx, vy0)
            in_hoop_zone = (t >= t_hit - 0.05) and (by < target_y + 100)
            if not in_hoop_zone:
                draw_basketball(base, bx, by, BALL_R)
                draw_hoop_front(base)
            else:
                draw_hoop_front(base)
                draw_basketball(base, bx, by, BALL_R)

            # متن محاسبات
            base.blit(font.render(f"Speed: {speed:.1f} px/s", True, (255, 255, 255)), (20, 15))
            base.blit(font.render(f"Launch Angle: {launch_angle:.2f} deg", True, (255, 230, 120)), (20, 45))
            base.blit(font.render(f"Entry Angle: {ENTRY_DEG:.1f} deg", True, (120, 220, 255)), (20, 75))

            if t >= t_hit and t <= t_hit + 1.3:
                goal_txt = font_big.render("GOAL!", True, (90, 255, 120))
                base.blit(goal_txt, (BW // 2 - goal_txt.get_width() // 2, 25))

            draw_button(base, btn_minus, "Angle -")
            draw_button(base, btn_plus, "Angle +")
            draw_button(base, btn_shoot, "SHOOT", active=True)

            # مقیاس‌دهی و نمایش روی صفحه گوشی
            scaled = pygame.transform.scale(base, (W, H))
            screen.blit(scaled, (0, 0))
            pygame.display.flip()

        pygame.quit()
        sys.exit()