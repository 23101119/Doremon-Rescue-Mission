# ===== BOLT: TOWN RESCUE =====
# A 3D game built with PyOpenGL + GLUT, grown from the "Hello OpenGL" drawing example.
#
# Goal: rescue Nobita, Suneo, Gian and Shizuka, then lead them out through the north gate.
#
# Controls
#   Up / Down arrow .... move forward / back (W / S also work)
#   A / D .............. step left / right
#   Left / Right arrow . turn
#   Space / left click . shoot
#   R / right click .... reload (6 bullets)
#   V .................. first person <-> third person
#   Enter .............. restart
#   Esc ................ quit

import math
import os
import random
import sys

from OpenGL.GL import *     # Core OpenGL functions (drawing, colors, etc.)
from OpenGL.GLUT import *   # GLUT library (window creation, display, loop)
from OpenGL.GLU import *    # OpenGL Utility Library (projection utilities)

# ===== Game settings (change these to tune the game) =====
MAX_LIFE = 5            # hits the hero can take
MAX_BULLETS = 6         # bullets in one load
RELOAD_TIME = 1.5       # seconds
MOVE_SPEED = 9.0        # units per second
SPRINT_MULTIPLIER = 2.0   # Shift movement speed multiplier
TURN_SPEED = 120.0      # degrees per second
DEMON_HEALTH = 2        # Doraemon defeats a demon with 2 successful shots
DEMON_SPEED = 3.0
FIREBALL_SPEED = 13.0
GATE_Z = 45.0           # the town exit
GATE_HALF = 5.0         # half of the gate width

# (x, z, half width, half depth)
HOUSES = [
    (-16, -28, 4, 4), (14, -30, 5, 4), (-12, -6, 5, 5), (16, -4, 4, 6),
    (0, 10, 4, 3), (-18, 22, 4, 5), (15, 24, 5, 4), (-4, 32, 3, 3),
]
TEAM_SPOTS = [(-23, -10), (23, 8), (-9, 39), (24, 40)]
TEAM_NAMES = ["Nobita", "Suneo", "Gian", "Shizuka"]
TEAM_FILES = ["nobila.jpg", "suneo.webp", "jian.webp", "sizuka.jpg"]
TEAM_COLORS = [(0.95, 0.45, 0.7), (1.0, 0.6, 0.1),
               (0.6, 0.45, 0.95), (0.25, 0.75, 0.9)]
DEMON_SPOTS = [(-22, -5), (22, 13), (-5, 39), (4, -8), (7, 34)]

window_w, window_h = 900, 650
keys = set()            # keys that are held down right now
game = {}               # everything that changes during play
member_textures = {}     # character picture textures


# ===== Start / restart =====
def reset_game():
    game.clear()
    game.update(
        x=0.0, z=-44.0, yaw=0.0,
        life=MAX_LIFE, bullets=MAX_BULLETS,
        reload=0.0, cooldown=0.0, safe=0.0, flash=0.0, time=0.0,
        first_person=False, state="play", trail=[(0.0, -44.0)],
        walk_phase=0.0, sprint=False,
        shots=[], fireballs=[],
        team=[{"x": x, "z": z, "free": False, "color": c, "name": n, "image": f}
              for (x, z), c, n, f in zip(TEAM_SPOTS, TEAM_COLORS, TEAM_NAMES, TEAM_FILES)],
        demons=[{"x": x, "z": z, "hp": DEMON_HEALTH, "wait": random.uniform(1.0, 2.5)}
                for x, z in DEMON_SPOTS],
    )


# ===== World rules =====
def forward_vector(yaw):
    a = math.radians(yaw)
    return math.sin(a), math.cos(a)


def inside_house(x, z, margin=0.0):
    return any(abs(x - hx) < hw + margin and abs(z - hz) < hd + margin
               for hx, hz, hw, hd in HOUSES)


def can_stand(x, z, radius=0.8):
    if inside_house(x, z, radius) or not -29 <= x <= 29 or not -49 <= z <= 62:
        return False
    # the north wall can only be crossed through the gate
    if abs(z - GATE_Z) < radius + 0.5 and abs(x) > GATE_HALF - radius:
        return False
    return True


def slide(obj, dx, dz):
    """Move on each axis separately, so things slide along walls."""
    if can_stand(obj["x"] + dx, obj["z"]):
        obj["x"] += dx
    if can_stand(obj["x"], obj["z"] + dz):
        obj["z"] += dz


def can_see(x1, z1, x2, z2):
    steps = int(math.hypot(x2 - x1, z2 - z1)) + 1
    return not any(inside_house(x1 + (x2 - x1) * i / steps, z1 + (z2 - z1) * i / steps)
                   for i in range(steps + 1))


# ===== Actions =====
def shoot():
    if game["state"] != "play" or game["reload"] > 0 or game["cooldown"] > 0:
        return
    if game["bullets"] == 0:
        return                      # the HUD tells the player to reload
    game["bullets"] -= 1
    game["cooldown"] = 0.25
    fx, fz = forward_vector(game["yaw"])
    x, z = game["x"], game["z"]
    # In first person the bullet starts at the crosshair; in third person at the gun
    side = 0.0 if game["first_person"] else 0.6
    game["shots"].append({"x": x - fz * side, "z": z + fx * side,
                          "vx": fx * 40, "vz": fz * 40, "life": 1.2})


def reload_gun():
    if game["state"] == "play" and game["reload"] <= 0 and game["bullets"] < MAX_BULLETS:
        game["reload"] = RELOAD_TIME


# ===== Update (called about 60 times a second) =====
def update(dt):
    if game["state"] != "play":
        return
    game["time"] += dt
    for name in ("cooldown", "safe", "flash"):
        game[name] = max(0.0, game[name] - dt)
    if game["reload"] > 0:
        game["reload"] -= dt
        if game["reload"] <= 0:
            game["bullets"] = MAX_BULLETS

    # --- hero movement ---
    game["yaw"] += TURN_SPEED * dt * (("left" in keys) - ("right" in keys))
    fx, fz = forward_vector(game["yaw"])
    ahead = ("w" in keys or "up" in keys) - ("s" in keys or "down" in keys)
    side = ("d" in keys) - ("a" in keys)
    dx, dz = fx * ahead - fz * side, fz * ahead + fx * side
    length = math.hypot(dx, dz)
    if length:
        speed = MOVE_SPEED * (SPRINT_MULTIPLIER if game.get("sprint", False) else 1.0)
        slide(game, dx / length * speed * dt, dz / length * speed * dt)
        game["walk_phase"] += dt * (12.0 if game.get("sprint", False) else 8.0)

    update_team(dt)
    update_demons(dt)
    update_bullets(dt)

    free_team = [m for m in game["team"] if m["free"]]
    if (len(free_team) == len(game["team"]) and game["z"] > GATE_Z + 2
            and all(m["z"] > GATE_Z for m in free_team)):
        game["state"] = "won"


def update_team(dt):
    # Remember where the hero walked, so the team can follow without hitting houses
    trail = game["trail"]
    last_x, last_z = trail[-1]
    if math.hypot(game["x"] - last_x, game["z"] - last_z) > 0.4:
        trail.append((game["x"], game["z"]))
        del trail[:-60]

    for m in game["team"]:
        if not m["free"] and math.hypot(m["x"] - game["x"], m["z"] - game["z"]) < 2.5:
            m["free"] = True

    followers = [m for m in game["team"] if m["free"]]
    for i, m in enumerate(followers):
        tx, tz = trail[max(0, len(trail) - 1 - (i + 1) * 5)]
        dist = math.hypot(tx - m["x"], tz - m["z"])
        if dist > 0.1:
            step = min(dist, MOVE_SPEED * 1.2 * dt)
            m["x"] += (tx - m["x"]) / dist * step
            m["z"] += (tz - m["z"]) / dist * step


def update_demons(dt):
    for d in game["demons"]:
        dx, dz = game["x"] - d["x"], game["z"] - d["z"]
        dist = math.hypot(dx, dz)
        if dist > 22 or not can_see(d["x"], d["z"], game["x"], game["z"]):
            continue
        if dist > 7:
            slide(d, dx / dist * DEMON_SPEED * dt, dz / dist * DEMON_SPEED * dt)
        d["wait"] -= dt
        if d["wait"] <= 0:
            d["wait"] = random.uniform(1.8, 3.0)
            game["fireballs"].append({"x": d["x"], "z": d["z"], "life": 3.0,
                                      "vx": dx / dist * FIREBALL_SPEED,
                                      "vz": dz / dist * FIREBALL_SPEED})


def update_bullets(dt):
    for shot in game["shots"][:]:
        # Move in two small steps so a fast bullet cannot jump over a demon
        for _ in range(2):
            shot["x"] += shot["vx"] * dt / 2
            shot["z"] += shot["vz"] * dt / 2
            hit = next((d for d in game["demons"]
                        if math.hypot(d["x"] - shot["x"], d["z"] - shot["z"]) < 1.3), None)
            if hit:
                hit["hp"] -= 1
                if hit["hp"] <= 0:
                    game["demons"].remove(hit)
            if hit or inside_house(shot["x"], shot["z"]):
                shot["life"] = 0
                break
        shot["life"] -= dt
        if shot["life"] <= 0:
            game["shots"].remove(shot)

    for ball in game["fireballs"][:]:
        ball["x"] += ball["vx"] * dt
        ball["z"] += ball["vz"] * dt
        ball["life"] -= dt
        if math.hypot(ball["x"] - game["x"], ball["z"] - game["z"]) < 1.0:
            ball["life"] = 0
            if game["safe"] <= 0:           # short protection after each hit
                game["life"] -= 1
                game["safe"] = 1.0
                game["flash"] = 0.3
                if game["life"] <= 0:
                    game["state"] = "lost"
        if ball["life"] <= 0 or inside_house(ball["x"], ball["z"]):
            game["fireballs"].remove(ball)


# ===== Basic shapes (grown from your draw_square / draw_triangle) =====
def draw_square(p1, p2, p3, p4, normal=(0, 1, 0)):
    glBegin(GL_QUADS)
    glNormal3f(*normal)
    for p in (p1, p2, p3, p4):
        glVertex3f(*p)
    glEnd()


def draw_triangle(p1, p2, p3, normal=(0, 0, 1)):
    glBegin(GL_TRIANGLES)
    glNormal3f(*normal)
    for p in (p1, p2, p3):
        glVertex3f(*p)
    glEnd()


def box(x, y, z, sx, sy, sz, color):
    glColor3f(*color)
    glPushMatrix()
    glTranslatef(x, y, z)
    glScalef(sx, sy, sz)
    glutSolidCube(1.0)
    glPopMatrix()


def ball(x, y, z, radius, color):
    glColor3f(*color)
    glPushMatrix()
    glTranslatef(x, y, z)
    glutSolidSphere(radius, 14, 12)
    glPopMatrix()


# ===== Town =====
def draw_house(x, z, hw, hd):
    h = 5.0
    box(x, h / 2, z, hw * 2, h, hd * 2, (0.8, 0.2, 0.15))              # red walls
    top = (x, h + 3.0, z)
    a, b = (x - hw - .4, h, z - hd - .4), (x + hw + .4, h, z - hd - .4)
    c, d = (x + hw + .4, h, z + hd + .4), (x - hw - .4, h, z + hd + .4)
    glColor3f(1.0, 0.85, 0.0)                                          # yellow roof
    draw_triangle(a, b, top, (0, .7, -.7))
    draw_triangle(b, c, top, (.7, .7, 0))
    draw_triangle(c, d, top, (0, .7, .7))
    draw_triangle(d, a, top, (-.7, .7, 0))
    box(x, 1.5, z - hd, 2.0, 3.0, 0.15, (0.1, 0.2, 0.9))               # blue doors
    box(x, 1.5, z + hd, 2.0, 3.0, 0.15, (0.1, 0.2, 0.9))


def draw_town():
    glColor3f(0.35, 0.6, 0.3)                                          # ground
    draw_square((-60, 0, -70), (-60, 0, 90), (60, 0, 90), (60, 0, -70))
    glColor3f(0.45, 0.42, 0.4)                                         # road to the gate
    draw_square((-4, .02, -50), (-4, .02, 62), (4, .02, 62), (4, .02, -50))

    for house in HOUSES:
        draw_house(*house)

    # grass spikes along both sides
    glColor3f(0.0, 0.9, 0.4)
    for z in range(-48, 62, 3):
        for x in (-31, 31):
            draw_triangle((x, 0, z - 1), (x, 0, z + 1), (x, 2.2, z), (1, 0, 0))

    wall = (0.5, 0.5, 0.55)
    width = 30 - GATE_HALF
    for sign in (-1, 1):
        box(sign * (GATE_HALF + width / 2), 2, GATE_Z, width, 4, 1, wall)
        box(sign * (GATE_HALF + .5), 3.5, GATE_Z, 1.2, 7, 1.6, wall)   # gate posts
    box(0, 7.2, GATE_Z, GATE_HALF * 2 + 2.4, .8, 1.6, (0.1, 0.8, 0.3))  # exit sign


# ===== Characters (all face +z, and their right hand is on the -x side) =====
def draw_gun():
    box(0, 0, 0.35, .25, .28, .9, (0.2, 0.2, 0.22))        # body
    box(0, .04, 0.95, .14, .14, .4, (0.4, 0.4, 0.45))      # barrel
    box(0, -.28, 0.1, .18, .35, .22, (0.15, 0.1, 0.08))    # grip


def draw_hero():
    """Doraemon-style character with distinct front and back details."""
    blue = (0.02, 0.48, 0.78)
    blue_light = (0.04, 0.57, 0.88)
    white = (0.98, 0.97, 0.93)
    red = (0.88, 0.08, 0.12)
    mouth = (0.48, 0.035, 0.10)
    yellow = (1.0, 0.72, 0.05)
    black = (0.025, 0.02, 0.025)

    walking = any(k in keys for k in ("w", "s", "a", "d", "up", "down"))
    swing = math.sin(game.get("walk_phase", 0.0)) * 28.0 if walking else 0.0

    # Rounded blue body and white belly (front side).
    ball(0, 1.18, 0, .72, blue)
    ball(0, 1.16, .48, .48, white)

    # White belly pocket outline and curved pocket opening.
    glColor3f(0.28, 0.28, 0.28)
    glLineWidth(2)
    glBegin(GL_LINE_STRIP)
    for i in range(17):
        x = -.34 + i * .68 / 16
        y = .98 - .12 * (1 - (x / .34) ** 2)
        glVertex3f(x, y, .875)
    glEnd()

    # Large round head.
    ball(0, 2.35, 0, .83, blue)

    # Face: broad white muzzle/cheeks, open smiling mouth, eyes and nose.
    ball(0, 2.20, .48, .62, white)
    ball(-.34, 2.25, .55, .39, white)
    ball(.34, 2.25, .55, .39, white)

    # Open mouth and lower tongue, positioned in front of the muzzle.
    glColor3f(*mouth)
    glPushMatrix()
    glTranslatef(0, 1.99, .91)
    glScalef(.43, .43, .09)
    glutSolidSphere(1, 24, 16)
    glPopMatrix()
    ball(0, 1.72, 1.005, .19, (0.85, 0.30, 0.22))

    # Eyes: white ovals with black pupils.
    for ex in (-.20, .20):
        glPushMatrix()
        glTranslatef(ex, 2.69, .61)
        glScalef(.19, .27, .12)
        glColor3f(*white)
        glutSolidSphere(1, 20, 16)
        glPopMatrix()
        ball(ex + .035, 2.66, .725, .075, black)
        ball(ex + .055, 2.70, .785, .025, white)

    # Red nose and its small highlight.
    ball(0, 2.39, 1.12, .13, red)
    ball(-.035, 2.44, 1.225, .035, (1.0, .55, .55))

    # Whiskers on both cheeks.
    glColor3f(.18, .16, .16)
    glLineWidth(2)
    glBegin(GL_LINES)
    for side in (-1, 1):
        for yy, dy in ((2.40, .08), (2.25, 0.0), (2.10, -.08)):
            glVertex3f(side * .38, yy, .91)
            glVertex3f(side * .78, yy + dy, .79)
    glEnd()

    # Red collar around the neck and yellow bell.
    glPushMatrix()
    glTranslatef(0, 1.77, 0)
    glRotatef(90, 1, 0, 0)
    glColor3f(*red)
    glutSolidTorus(.075, .55, 12, 28)
    glPopMatrix()
    ball(0, 1.66, .61, .17, yellow)
    ball(0, 1.58, .735, .035, black)

    # White round hands, blue arms, and animated short legs.
    for side in (-1, 1):
        glPushMatrix()
        glTranslatef(side * .69, 1.34, .02)
        glRotatef(-swing * side * .35, 1, 0, 0)
        ball(0, .05, 0, .27, blue)
        ball(side * .12, -.16, .10, .30, white)
        glPopMatrix()

    for side in (-1, 1):
        glPushMatrix()
        glTranslatef(side * .28, .53, 0)
        glRotatef(swing * side, 1, 0, 0)
        box(0, -.12, 0, .27, .42, .30, blue)
        ball(0, -.32, .13, .23, white)
        glPopMatrix()

    # Back details: a plain blue back, red collar and small red tail.
    # These are placed behind the body, so they are visible from the rear.
    ball(0, 1.18, -.67, .14, red)


def draw_member(m):
    """Draw the supplied character picture as a camera-facing billboard."""
    texture = member_textures.get(m["name"])
    glPushMatrix()
    glTranslatef(m["x"], 0, m["z"])
    # The camera follows Doraemon, so turn the picture toward the camera.
    glRotatef(game["yaw"] + 180, 0, 1, 0)

    if texture:
        width, height = texture["width"], 3.8
        glDisable(GL_LIGHTING)
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, texture["id"])
        glColor4f(1, 1, 1, 1)
        if texture["has_alpha"]:
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glBegin(GL_QUADS)
        glTexCoord2f(0, 0); glVertex3f(-width / 2, 0, 0)
        glTexCoord2f(1, 0); glVertex3f(width / 2, 0, 0)
        glTexCoord2f(1, 1); glVertex3f(width / 2, height, 0)
        glTexCoord2f(0, 1); glVertex3f(-width / 2, height, 0)
        glEnd()
        if texture["has_alpha"]:
            glDisable(GL_BLEND)
        glDisable(GL_TEXTURE_2D)
        glEnable(GL_LIGHTING)
    else:
        # Fallback drawing if a picture cannot be loaded.
        color = m["color"]
        box(0, .8, 0, .8, 1.1, .6, color)
        ball(0, 1.75, 0, .42, (0.95, 0.75, 0.6))

    if not m["free"]:
        # A bobbing marker shows who still needs rescuing.
        glColor3f(*m["color"])
        ball(0, 4.35 + math.sin(game["time"] * 4) * .25, 0, .25, m["color"])
        box(0, 5.0, 0, .07, 1.0, .07, m["color"])
    glPopMatrix()


def draw_demon(d):
    glPushMatrix()
    glTranslatef(d["x"], 0, d["z"])
    glRotatef(math.degrees(math.atan2(game["x"] - d["x"], game["z"] - d["z"])), 0, 1, 0)
    body, horn = (0.45, 0.05, 0.35), (0.95, 0.9, 0.75)
    ball(0, 1.3, 0, 1.0, body)
    ball(0, 2.5, 0, .65, body)
    for x in (-.25, .25):
        ball(x, 2.6, .58, .13, (1.0, 0.9, 0.0))
    for x in (-.4, .4):
        glColor3f(*horn)
        glPushMatrix()
        glTranslatef(x, 2.9, 0)
        glRotatef(-90, 1, 0, 0)
        glutSolidCone(.18, .7, 8, 2)
        glPopMatrix()
    for i in range(d["hp"]):                               # demon's health
        ball((i - 1) * .4, 4.1, 0, .13, (1.0, 0.1, 0.1))
    glPopMatrix()


# ===== Camera =====
def setup_camera():
    glViewport(0, 0, window_w, window_h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(65, window_w / window_h, 0.1, 250)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    fx, fz = forward_vector(game["yaw"])
    x, z = game["x"], game["z"]
    if game["first_person"]:
        gluLookAt(x, 2.3, z, x + fx, 2.3, z + fz, 0, 1, 0)
    else:
        back = 1.0
        while back < 8.0 and not inside_house(x - fx * (back + .5), z - fz * (back + .5), .3):
            back += 0.5                                    # pull in if a house is behind
        gluLookAt(x - fx * back, 3.5 + back * .25, z - fz * back,
                  x + fx * 4, 1.5, z + fz * 4, 0, 1, 0)

    glLightfv(GL_LIGHT0, GL_POSITION, (0.4, 1.0, -0.6, 0.0))


def draw_first_person_gun():
    """Right arm and gun, drawn in front of the camera."""
    glClear(GL_DEPTH_BUFFER_BIT)                           # so walls never cover the gun
    glLoadIdentity()
    dip = -0.35 if game["reload"] > 0 else 0.0             # gun lowers while reloading
    kick = game["cooldown"] * 0.4                          # recoil
    glPushMatrix()
    glTranslatef(0.55, -0.45 + dip, -1.6 + kick)
    glRotatef(180, 0, 1, 0)
    draw_gun()
    box(-.02, -.35, -.3, .25, .25, .9, (0.12, 0.25, 0.25))  # arm
    box(0, -.22, .05, .28, .24, .3, (0.15, 0.7, 0.55))      # hand
    glPopMatrix()


# ===== HUD: drawn in 2D, on top of both views =====
def rect(x, y, w, h, color):
    glColor3f(*color)
    draw_square((x, y, 0), (x + w, y, 0), (x + w, y + h, 0), (x, y + h, 0))


def draw_heart(x, y, size, color):
    """Draw a filled heart icon in the 2D HUD."""
    glColor3f(*color)
    glBegin(GL_POLYGON)
    for i in range(40):
        t = 2.0 * math.pi * i / 40.0
        hx = 16 * math.sin(t) ** 3
        hy = 13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t)
        glVertex2f(x + size * hx / 32.0, y + size * hy / 32.0)
    glEnd()


def draw_bullet_icon(x, y, width, height, color):
    """Draw one small upright bullet shape for the ammunition counter."""
    glColor3f(*color)
    glBegin(GL_POLYGON)
    glVertex2f(x, y)
    glVertex2f(x + width, y)
    glVertex2f(x + width, y + height * 0.62)
    # Rounded bullet tip.
    for i in range(9):
        angle = math.pi * i / 8
        px = x + width / 2 + (width / 2) * math.cos(angle)
        py = y + height * 0.62 + (height * 0.38) * math.sin(angle)
        glVertex2f(px, py)
    glEnd()


def text(x, y, message, color=(1, 1, 1)):
    glColor3f(*color)
    glRasterPos2f(x, y)
    for ch in message:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(ch))


def draw_hud():
    glDisable(GL_DEPTH_TEST)
    glDisable(GL_LIGHTING)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0, window_w, 0, window_h, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    top = window_h

    # --- top left: heart-shaped life, remaining bullets, team ---
    rect(8, top - 132, 330, 124, (0.05, 0.05, 0.1))
    text(18, top - 31, "LIFE")
    for i in range(MAX_LIFE):
        draw_heart(90 + i * 34, top - 42, 25,
                   (0.95, 0.12, 0.22) if i < game["life"] else (0.28, 0.28, 0.3))

    text(18, top - 78, "BULLETS")
    for i in range(MAX_BULLETS):
        bullet_color = (1.0, 0.78, 0.12) if i < game["bullets"] else (0.25, 0.25, 0.28)
        draw_bullet_icon(105 + i * 30, top - 94, 13, 25, bullet_color)

    saved = sum(m["free"] for m in game["team"])
    text(18, top - 119, f"TEAM  {saved} / {len(game['team'])}")

    text(12, 14, "Arrows/WASD move   Shift + move: sprint   Space shoot   R reload   V view")

    if game["first_person"]:                               # crosshair
        rect(window_w / 2 - 10, window_h / 2 - 1, 20, 2, (1, 1, 1))
        rect(window_w / 2 - 1, window_h / 2 - 10, 2, 20, (1, 1, 1))

    if game["flash"] > 0:                                  # red border when hit
        red = (1.0, 0.0, 0.0)
        for r in ((0, 0, window_w, 14), (0, top - 14, window_w, 14),
                  (0, 0, 14, top), (window_w - 14, 0, 14, top)):
            rect(*r, red)

    middle = window_w / 2
    if game["state"] == "play":
        if game["reload"] > 0:
            text(middle - 55, 90, "Reloading...", (1, 0.9, 0.3))
        elif game["bullets"] == 0:
            text(middle - 70, 90, "Press R to reload", (1, 0.4, 0.3))
        elif saved == len(game["team"]):
            text(middle - 150, 90, "Team complete! Go out through the green gate.")
        elif game["time"] < 6:
            text(middle - 170, 90, "Find Nobita, Suneo, Gian and Shizuka under the markers.")
    else:
        won = game["state"] == "won"
        rect(middle - 170, window_h / 2 - 40, 340, 90, (0.05, 0.05, 0.1))
        text(middle - 110, window_h / 2 + 15,
             "YOU SAVED YOUR TEAM!" if won else "BOLT IS DOWN",
             (0.3, 1.0, 0.4) if won else (1.0, 0.3, 0.3))
        text(middle - 100, window_h / 2 - 20, "Press Enter to play again")

    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)


# ===== Display callback =====
def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)     # Clear screen and depth buffer
    setup_camera()
    draw_town()
    for m in game["team"]:
        draw_member(m)
    for d in game["demons"]:
        draw_demon(d)
    for shot in game["shots"]:
        ball(shot["x"], 1.9, shot["z"], .15, (1.0, 0.9, 0.2))
    for fire in game["fireballs"]:
        ball(fire["x"], 1.6, fire["z"], .4, (1.0, 0.35, 0.0))

    if game["first_person"]:
        draw_first_person_gun()
    else:
        glPushMatrix()
        glTranslatef(game["x"], 0, game["z"])
        glRotatef(game["yaw"], 0, 1, 0)
        draw_hero()
        glPopMatrix()

    draw_hud()
    glutSwapBuffers()                                      # Swap buffers (double buffering)


# ===== Input =====
def key_down(key, mx, my):
    key = key.lower()
    if key == b"\x1b":
        os._exit(0)
    elif key == b"\r":
        reset_game()
    elif key == b" ":
        shoot()
    elif key == b"r":
        reload_gun()
    elif key == b"v":
        game["first_person"] = not game["first_person"]
    else:
        keys.add(key.decode(errors="ignore"))
        game["sprint"] = bool(glutGetModifiers() & GLUT_ACTIVE_SHIFT)


def key_up(key, mx, my):
    keys.discard(key.lower().decode(errors="ignore"))
    game["sprint"] = bool(glutGetModifiers() & GLUT_ACTIVE_SHIFT)


ARROWS = {GLUT_KEY_LEFT: "left", GLUT_KEY_RIGHT: "right",
          GLUT_KEY_UP: "up", GLUT_KEY_DOWN: "down"}


def special_down(key, mx, my):
    if key in ARROWS:
        keys.add(ARROWS[key])
        game["sprint"] = bool(glutGetModifiers() & GLUT_ACTIVE_SHIFT)


def special_up(key, mx, my):
    keys.discard(ARROWS.get(key))
    game["sprint"] = bool(glutGetModifiers() & GLUT_ACTIVE_SHIFT)


def mouse(button, state, mx, my):
    if state == GLUT_DOWN and button == GLUT_LEFT_BUTTON:
        shoot()
    elif state == GLUT_DOWN and button == GLUT_RIGHT_BUTTON:
        reload_gun()


def reshape(w, h):
    global window_w, window_h
    window_w, window_h = max(w, 1), max(h, 1)


last_tick = 0


def timer(_):
    global last_tick
    now = glutGet(GLUT_ELAPSED_TIME)
    update(min((now - last_tick) / 1000.0, 0.05))
    last_tick = now
    glutPostRedisplay()
    glutTimerFunc(16, timer, 0)


def load_team_textures():
    """Load the four supplied character pictures from the same folder as this script."""
    try:
        from PIL import Image
    except ImportError:
        print("Pillow is not installed. Run: pip install pillow")
        return

    folder = os.path.dirname(os.path.abspath(__file__))
    for name, filename in zip(TEAM_NAMES, TEAM_FILES):
        path = os.path.join(folder, filename)
        try:
            image = Image.open(path).convert("RGBA")
            original_w, original_h = image.size
            # Keep each character at a similar height while preserving its proportions.
            aspect = original_w / float(original_h)
            image = image.transpose(Image.FLIP_TOP_BOTTOM)
            image_data = image.tobytes()

            texture_id = glGenTextures(1)
            glBindTexture(GL_TEXTURE_2D, texture_id)
            glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP)
            glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, image.width, image.height,
                         0, GL_RGBA, GL_UNSIGNED_BYTE, image_data)

            member_textures[name] = {
                "id": texture_id,
                "width": max(1.0, 3.8 * aspect),
                "has_alpha": image.getextrema()[3][0] < 255
            }
            print(f"Loaded {name}: {filename}")
        except Exception as error:
            print(f"Could not load {filename}: {error}")


def setup_opengl():
    glClearColor(0.55, 0.75, 0.95, 1.0)                    # sky
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_COLOR_MATERIAL)
    glEnable(GL_NORMALIZE)
    glLightModelfv(GL_LIGHT_MODEL_AMBIENT, (0.45, 0.45, 0.45, 1.0))
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (0.7, 0.7, 0.7, 1.0))


# ===== Main entry point =====
def main():
    glutInit(sys.argv)
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(window_w, window_h)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Doraemon: Team Rescue")
    setup_opengl()
    load_team_textures()
    reset_game()
    glutDisplayFunc(display)
    glutReshapeFunc(reshape)
    glutKeyboardFunc(key_down)
    glutKeyboardUpFunc(key_up)
    glutSpecialFunc(special_down)
    glutSpecialUpFunc(special_up)
    glutMouseFunc(mouse)
    glutIgnoreKeyRepeat(1)
    glutTimerFunc(16, timer, 0)
    glutMainLoop()


# ===== Run the program =====
if __name__ == "__main__":
    main()
