import sys

import random
import glfw
from OpenGL.GL import *
from OpenGL.GLU import *

def startup():
    update_viewport(None, 400, 400)
    glClearColor(0.5, 0.5, 0.5, 1.0)

def shutdown():
    pass

def help_function(x, y, a, b, d, r_c, g_c, b_c):
    glColor3f(r_c, g_c, b_c)

    glBegin(GL_TRIANGLES)

    glVertex2f(x, y)
    glVertex2f(x, y+b+d*100)
    glVertex2f(x+a, y)

    glVertex2f(x, y+b+d*100)
    glVertex2f(x+a, y)
    glVertex2f(x+a, y+b)

    glEnd()


def render(time, x, y, a, b, d, r_c, g_c, b_c):
    glClear(GL_COLOR_BUFFER_BIT)

    help_function(x, y, a, b, d, r_c, g_c, b_c)

    glFlush()

def update_viewport(window, width, height):
    if height == 0:
        height = 1
    if width == 0:
        width = 1
    aspect_ratio = width / float(height)

    glMatrixMode(GL_PROJECTION)
    glViewport(0, 0, width, height)
    glLoadIdentity()

    if width <= height:
        glOrtho(-100.0, 100.0, -100.0/aspect_ratio, 100.0/aspect_ratio, 1.0, -1.0)
    else:
        glOrtho(-100.0*aspect_ratio, 100*aspect_ratio, -100.0, 100.0, 1.0, -1.0)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

def main():
    x = float(input("Wprowadz polozenie dolnego lewego wierzolka na x: "))
    y = float(input("Wprowadz polozenie dolnego lewego wierzolka na y: "))
    a = float(input("Wprowadz rozmiaru boku a (os x): "))
    b = float(input("Wprowadz rozmiaru boku b (os y): "))

    d = 0.0
    help = random.random()
    if help >= 0.5:
        d = random.uniform(0, 0.1)
    print(d, help)

    r_c = random.random()
    g_c = random.random()
    b_c = random.random()

    if not glfw.init():
        sys.exit(-1)

    window = glfw.create_window(400, 400, __file__, None, None)
    if not window:
        glfw.terminate()
        sys.exit(-1)

    glfw.make_context_current(window)
    glfw.set_framebuffer_size_callback(window, update_viewport)
    glfw.swap_interval(1)

    startup()
    while not glfw.window_should_close(window):
        render(glfw.get_time(), x, y, a, b, d, r_c, g_c, b_c)
        glfw.swap_buffers(window)
        glfw.wait_events()
    shutdown()

if __name__ == '__main__':
    main()