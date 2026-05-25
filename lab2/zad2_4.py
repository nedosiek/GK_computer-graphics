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

def single_quad(x, y, a, b):
    glColor3f(0.0, 0.412, 0.58)

    glBegin(GL_TRIANGLES)

    glVertex2f(x, y)
    glVertex2f(x, y+b)
    glVertex2f(x+a, y)

    glVertex2f(x, y+b)
    glVertex2f(x+a, y+b)
    glVertex2f(x+a, y)

    glEnd()

def draw(x, y, a, b, st):
    if st <= 0:
        single_quad(x, y, a, b)
        return

    a_new = a/3.0
    b_new = b/3.0

    for i in range(3):
        for j in range(3):
            if i==1 and j==1:
                continue

            x_new = x + j*a_new
            y_new = y + i*b_new

            draw(x_new, y_new, a_new, b_new, st-1)


def render(time, st):
    glClear(GL_COLOR_BUFFER_BIT)

    x = -90
    y = -90
    a = 180
    b = 180
    draw(x, y, a, b, st)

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
    st = int(input("Podaj poziom rekurencji: "))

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
        render(glfw.get_time(), st)
        glfw.swap_buffers(window)
        glfw.wait_events()
    shutdown()

if __name__ == '__main__':
    main()