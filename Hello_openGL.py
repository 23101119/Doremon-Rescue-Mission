# ===== OpenGL 2D Point Drawing Example =====
# This program displays a single yellow point using PyOpenGL + GLUT.

from OpenGL.GL import *     # Core OpenGL functions (drawing, colors, etc.)
from OpenGL.GLUT import *   # GLUT library (window creation, display, loop)
from OpenGL.GLU import *    # OpenGL Utility Library (projection utilities)

# --- Global coordinates of the point ---
x, y = 10, 100


# ===== Function to draw a single point =====
# def draw_points(x, y):
#     glPointSize(500)          # Set pixel size of the point (default = 1)
#     glBegin(GL_POINTS)      # Start drawing points
#     glVertex2f(x, y)        # Specify the (x, y) coordinate of the point
#     glEnd()                 # Finish drawing

# def draw_line(x1, y1, x2, y2):
#     glBegin(GL_LINES)
#     glVertex2f(x1, y1)
#     glVertex2f(x2, y2)
#     glEnd()

# def draw_triangle(x1, y1, x2, y2, x3, y3):
#     glBegin(GL_TRIANGLES)
#     glVertex2f(x1, y1)
#     glVertex2f(x2, y2)
#     glVertex2f(x3, y3)
#     glEnd()


# def draw_square(x1, y1, x2, y2):
#     glBegin(GL_QUADS)
#     glVertex2f(x1, y1)
#     glVertex2f(x2, y1)
#     glVertex2f(x2, y2)
#     glVertex2f(x1, y2)
#     glEnd()


def draw_square(x1, y1, x2, y2):
    glBegin(GL_QUADS)

    glVertex2f(x1, y1)
    glVertex2f(x2, y1)
    glVertex2f(x2, y2)
    glVertex2f(x1, y2)

    glEnd()

def draw_triangle(x1, y1, x2, y2, x3, y3):
    glBegin(GL_TRIANGLES)    

    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glVertex2f(x3, y3)

    glEnd()

# ===== Set up 2D coordinate system =====
def setup_projection():
    glViewport(0, 0, 500, 500)     # Define the portion of the window to render to
    glMatrixMode(GL_PROJECTION)    # Switch to the projection matrix
    glLoadIdentity()               # Reset the projection matrix
    glOrtho(0.0, 500, 0.0, 500, 0.0, 1.0)  # Define a 2D orthographic projection
    glMatrixMode(GL_MODELVIEW)     # Switch back to the modelview matrix


# ===== Display callback =====
def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)  # Clear screen and depth buffer
    glLoadIdentity()                                    # Reset transformations
    setup_projection()                                  # Set up coordinate system
    glColor3f(1.0, 0.0, 0.0)                            # Set color (R, G, B) → Yellow
    # draw_points(x, y)                                   # Draw the point
    # draw_line(100, 400, 400, 400)                      # Draw a line
    # draw_triangle(100, 100, 200, 100, 150, 200)                  # Draw a triangle


    draw_square(200, 300, 900, 800)                    # Draw a square

    glColor3f(1.0, 1.0, 0.0)
    
    draw_triangle(100, 800, 1000, 800, 550, 900)
    #ghash puss
    glColor3f(0.0, 0.9, 0.4)


    a = 0 
    b = 70
    c = 140
    for _ in range(20):
        draw_triangle(a, 780, c, 780, b, 1000)

        a += 140
        b += 140
        c += 140 

    #dorja
    glColor3f(0.0, 0.0, 1.0)
    draw_square(350, 300, 700, 600)


 
    glutSwapBuffers()                                   # Swap buffers (double buffering)


# ===== Main entry point =====
def main():
    glutInit()                               # Initialize GLUT
    glutInitDisplayMode(GLUT_RGBA)           # Set display mode: RGBA color
    glutInitWindowSize(500, 500)             # Set window size (width, height)
    glutInitWindowPosition(0, 0)             # Set window position (top-left corner)
    glutCreateWindow(b"hello shuvo")     # Create window with a title
    glutDisplayFunc(display)                 # Register display callback
    glutMainLoop()                           # Start the main event-processing loop


# ===== Run the program =====
if __name__ == "__main__":
    main()
