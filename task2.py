
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time
import math
import sys



WINDOW_WIDTH = 500
WINDOW_HEIGHT = 500

catcher_x = 250
catcher_y = 40
catcher_width = 80
catcher_height = 25
catcher_speed = 350

diamond_x = 250
diamond_y = 450
diamond_size = 15

diamond_speed = 120
diamond_acceleration = 12

score = 0
game_over = False
paused = False
cheat_mode = False

catcher_color = (1.0, 1.0, 1.0)
diamond_color = (1.0, 0.3, 0.5)

last_time = time.time()

# Button positions
restart_button = (50, 460)
pause_button = (250, 460)
exit_button = (450, 460)



#Mid point algo

def draw_points(x, y):
    glVertex2f(x, y)


def midpoint_line(x1, y1, x2, y2):

    dx = x2 - x1
    dy = y2 - y1

    x, y = x1, y1

    glBegin(GL_POINTS)

    # Handle all octants
    if abs(dx) >= abs(dy):

        if x1 > x2:
            x1, x2 = x2, x1
            y1, y2 = y2, y1

        dx = x2 - x1
        dy = y2 - y1

        yi = 1 if dy >= 0 else -1
        dy = abs(dy)

        d = 2 * dy - dx
        y = y1

        for x in range(x1, x2 + 1):
            draw_points(x, y)

            if d > 0:
                y += yi
                d -= 2 * dx

            d += 2 * dy

    else:

        if y1 > y2:
            x1, x2 = x2, x1
            y1, y2 = y2, y1

        dx = x2 - x1
        dy = y2 - y1

        xi = 1 if dx >= 0 else -1
        dx = abs(dx)

        d = 2 * dx - dy
        x = x1

        for y in range(y1, y2 + 1):
            draw_points(x, y)

            if d > 0:
                x += xi
                d -= 2 * dy

            d += 2 * dx

    glEnd()


# ================= DRAW DIAMOND =================

def draw_diamond():

    glColor3f(*diamond_color)

    top = (diamond_x, diamond_y + diamond_size)
    right = (diamond_x + diamond_size, diamond_y)
    bottom = (diamond_x, diamond_y - diamond_size)
    left = (diamond_x - diamond_size, diamond_y)

    midpoint_line(*top, *right)
    midpoint_line(*right, *bottom)
    midpoint_line(*bottom, *left)
    midpoint_line(*left, *top)


# ================= DRAW CATCHER =================

def draw_catcher():

    glColor3f(*catcher_color)

    left_x = int(catcher_x - catcher_width / 2)
    right_x = int(catcher_x + catcher_width / 2)

    top_y = catcher_y + catcher_height
    bottom_y = catcher_y

    # Bowl shape: four midpoint lines
    midpoint_line(left_x, top_y, left_x + 12, bottom_y)
    midpoint_line(left_x + 12, bottom_y, right_x - 12, bottom_y)
    midpoint_line(right_x - 12, bottom_y, right_x, top_y)
    midpoint_line(left_x, top_y, right_x, top_y)


# ================= DRAW BUTTONS =================

def draw_restart_button():

    glColor3f(0.0, 1.0, 0.8)

    # Left arrow
    midpoint_line(65, 460, 35, 460)
    midpoint_line(35, 460, 48, 473)
    midpoint_line(35, 460, 48, 447)


def draw_pause_button():

    glColor3f(1.0, 0.65, 0.0)

    if paused:

        # Play icon
        midpoint_line(240, 445, 240, 475)
        midpoint_line(240, 475, 265, 460)
        midpoint_line(265, 460, 240, 445)

    else:

        # Pause icon
        midpoint_line(242, 447, 242, 473)
        midpoint_line(258, 447, 258, 473)


def draw_exit_button():

    glColor3f(1.0, 0.0, 0.0)

    # Cross icon
    midpoint_line(438, 472, 462, 448)
    midpoint_line(438, 448, 462, 472)



def has_collided():

    # Diamond bounding box
    d_left = diamond_x - diamond_size
    d_right = diamond_x + diamond_size
    d_bottom = diamond_y - diamond_size
    d_top = diamond_y + diamond_size

    # Catcher bounding box
    c_left = catcher_x - catcher_width / 2
    c_right = catcher_x + catcher_width / 2
    c_bottom = catcher_y
    c_top = catcher_y + catcher_height

    return (d_left < c_right and d_right > c_left and d_bottom < c_top and d_top > c_bottom)





def new_diamond():

    global diamond_x, diamond_y, diamond_color

    diamond_x = random.randint(30, 470)
    diamond_y = 450

 # Bright random colors
    colors =
    [

        (1.0, 0.2, 0.2), (0.2, 1.0, 0.3), (0.2, 0.6, 1.0), (1.0, 0.8, 0.1),(1.0, 0.2, 1.0),(0.1, 1.0, 1.0)

    ]

    diamond_color = random.choice(colors)


# ================= RESTART GAME =================

def restart_game():

    global score, game_over, paused
    global catcher_color, diamond_speed, catcher_x
    global cheat_mode

    score = 0
    game_over = False
    paused = False
    cheat_mode = False

    diamond_speed = 120
    catcher_x = 250

    catcher_color = (1.0, 1.0, 1.0)

    new_diamond()

    print("Starting Over")
    print("Score: 0")





def end_game():

    global game_over, catcher_color

    game_over = True
    catcher_color = (1.0, 0.0, 0.0)

    print("Game Over! Final Score:", score)



def keyboard_listener(key, x, y):

    global cheat_mode

    if key == b'c' or key == b'C':

        if not game_over and not paused:
            cheat_mode = not cheat_mode

            if cheat_mode:
                print("Cheat Mode Activated")
            else:
                print("Cheat Mode Deactivated")

    glutPostRedisplay()

#keyboard theke catcher controler

def special_key_listener(key, x, y):

    global catcher_x

    if game_over or paused or cheat_mode:
        return

    if key == GLUT_KEY_LEFT:
        catcher_x -= 25

    elif key == GLUT_KEY_RIGHT:
        catcher_x += 25

    #  catcher inside in my scren
    catcher_x = max(catcher_width / 2,  min(WINDOW_WIDTH - catcher_width / 2, catcher_x))

    glutPostRedisplay()


# ================= MOUSE CONTROLS =================

def mouse_listener(button, state, x, y):

    global paused

    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:

        # Convert mouse coordinates
        mouse_x = x
        mouse_y = WINDOW_HEIGHT - y

        # Restart button
        if 20 <= mouse_x <= 80 and 435 <= mouse_y <= 485:
            restart_game()

        # Pause / Play button
        elif 220 <= mouse_x <= 280 and 435 <= mouse_y <= 485:

            if not game_over:
                paused = not paused

                if paused:
                    print("Game Paused")
                else:
                    print("Game Resumed")

        # Exit button
        elif 420 <= mouse_x <= 480 and 435 <= mouse_y <= 485:

            print("Goodbye! Final Score:", score)
            glutLeaveMainLoop()

    glutPostRedisplay()



def animate():

    global diamond_y, diamond_speed
    global catcher_x, last_time

    current_time = time.time()

    delta_time = current_time - last_time
    last_time = current_time

    # Prevent unusually large frame jumps
    delta_time = min(delta_time, 0.05)

    if game_over or paused:
        glutPostRedisplay()
        return

    # Cheat mode: smoothly follow diamond
    if cheat_mode:

        difference = diamond_x - catcher_x

        movement = catcher_speed * delta_time

        if abs(difference) <= movement:
            catcher_x = diamond_x

        elif difference > 0:
            catcher_x += movement

        else:
            catcher_x -= movement

        catcher_x = max(
            catcher_width / 2,
            min(WINDOW_WIDTH - catcher_width / 2, catcher_x)
        )

    # Move diamond downward
    diamond_y -= diamond_speed * delta_time

    # Check collision
    if has_collided():

        global score

        score += 1

        print("Score:", score)

        # Increase difficulty
        diamond_speed += diamond_acceleration

        new_diamond()

    # Check missed diamond
    elif diamond_y + diamond_size < catcher_y:

        end_game()

    glutPostRedisplay()


# ================= DISPLAY =================

def display():

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

    glLoadIdentity()

    setup_projection()

    # Background
    glClearColor(0.02, 0.02, 0.08, 1.0)

    # Draw buttons
    draw_restart_button()
    draw_pause_button()

    draw_exit_button()

    # Draw catcher

    draw_catcher()

    # Draw diamond only when game is active
    if not game_over:
        draw_diamond()

    glutSwapBuffers()


def setup_projection():

    glViewport(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()

    glOrtho(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT, 0, 1)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()



def main():

    global last_time

    glutInit()

    glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE)

    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)

    glutInitWindowPosition(100, 100)

    glutCreateWindow(b"Catch the Diamonds!")

    glClearColor(0.02, 0.02, 0.08, 1.0)

    glPointSize(2)

    glutDisplayFunc(display)

    glutIdleFunc(animate)

    glutKeyboardFunc(keyboard_listener)

    glutSpecialFunc(special_key_listener)

    glutMouseFunc(mouse_listener)

    last_time = time.time()

    restart_game()

    glutMainLoop()


if __name__ == "__main__":
    main()
