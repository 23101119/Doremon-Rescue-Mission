# ===== OpenGL 2D Point Drawing Example =====
# This program displays a single yellow point using PyOpenGL + GLUT.

from OpenGL.GL import *     # Core OpenGL functions (drawing, colors, etc.)
from OpenGL.GLUT import *   # GLUT library (window creation, display, loop)
from OpenGL.GLU import *    # OpenGL Utility Library (projection utilities)

# --- Global coordinates of the point ---
x, y = 250, 250


# ===== Function to draw a single point =====
def draw_points(x, y):
    glPointSize(5)          # Set pixel size of the point (default = 1)
    glBegin(GL_POINTS)      # Start drawing points
    glVertex2f(x, y)        # Specify the (x, y) coordinate of the point
    glEnd()                 # Finish drawing

def draw_line(x1, y1, x2, y2):
    glBegin(GL_LINES)

    # glPointSize(20)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)

    glEnd()

def draw_triangle(x1, y1, x2, y2, x3, y3):

    glBegin(GL_TRIANGLES)

    glColor3f(0.0, 0.76, 0.0001)
    glVertex2f(x1, y1)

    glColor3f(0.0, 0.22, 0.01)
    glVertex2f(x2, y2)

    glColor3f(0.0, 0.76, 0.0001)
    glVertex2f(x3, y3)

    glEnd()

def triangle(x1, y1, x2, y2, x3, y3):
    glBegin(GL_TRIANGLES)

    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glVertex2f(x3, y3)

    glEnd()

#ghor bari
def draw_box(x1, y1, x2, y2):

    glBegin(GL_QUADS)

    glVertex2f(x1, y1)    
    glVertex2f(x1, y2)
    glVertex2f(x2, y2)
    glVertex2f(x2, y1)

    glEnd()

    glColor3f(0.0, 0.0, 0.0)
    draw_line(x1, y1, x1, y2)
    draw_line(x1, y2, x2, y2)
    draw_line(x2, y2, x2, y1)
    draw_line(x2, y1, x1, y1)    


# ===== Set up 2D coordinate system =====
def setup_projection():
    glViewport(0, 0, 1900, 1200)     # Define the portion of the window to render to
    glMatrixMode(GL_PROJECTION)    # Switch to the projection matrix
    glLoadIdentity()               # Reset the projection matrix
    glOrtho(0.0, 1900, 0.0, 1200, 0.0, 1.0)  # Define a 2D orthographic projection
    glMatrixMode(GL_MODELVIEW)     # Switch back to the modelview matrix


# ===== Display callback =====
def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)  # Clear screen and depth buffer
    glLoadIdentity()                                    # Reset transformations
    setup_projection()                                  # Set up coordinate system
    glColor3f(0.0, 0.39, 0.223)                            # Set color (R, G, B) → Yellow
    # draw_points(x, y)                                   # Draw the point

    #yellowsh bordar
    glColor3f(0.82, 0.4672, 0.1)
    draw_box(0,0, 1400, 540)
    glutSwapBuffers()

    #ysky black to white to black
    r, g, b = 0.0, 0.0, 0.0
    Flag = True
    while Flag == True:
        r += 0.1
        g += 0.1
        b += 0.1
        if r > 0.9:
            Flag = False
        glColor3f(r, g, b)
        draw_box(0, 540, 1400, 1400)
        glutSwapBuffers()


    # draw_line(200, 600, 1200, 600)
    
    a = -10
    b = 50
    c = 100
    for _ in range(20):
        draw_triangle(a, 400, b, 525, c, 400)

        a += 100
        b += 100
        c += 100

    # draw_triangle()

    #tiner chal
    glColor3f(0.0, 0.0, 0.89)
    triangle(370, 560, 900, 560, 635, 640)


    glColor3f(.97, 0.97, 0.97)
    draw_box(410, 300, 860, 560)
    
    


    #dorja
    glColor3f(0.0, 0.0, 1.0)
    draw_box(590, 300, 680, 460)
    glutSwapBuffers()                                   # Swap buffers (double buffering)

    #janala
    glColor3f(0.0, 0.0, 0.91)
    draw_box(445, 410, 530, 480)
    glColor3f(0.0, 0.0, 0.91)
    draw_box(740, 410, 825, 480)
    glutSwapBuffers()    



# ===== Main entry point =====
def main():
    glutInit()                               # Initialize GLUT
    glutInitDisplayMode(GLUT_RGBA)           # Set display mode: RGBA color
    glutInitWindowSize(1900, 1200)             # Set window size (width, height)
    glutInitWindowPosition(0, 0)             # Set window position (top-left corner)
    glutCreateWindow(b"OpenGL 2D Point")     # Create window with a title
    glutDisplayFunc(display)                 # Register display callback
    glutMainLoop()                           # Start the main event-processing loop


# ===== Run the program =====
if __name__ == "__main__":
    main()
