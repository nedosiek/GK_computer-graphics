import sys
import math
import glfw
import random
from OpenGL.GL import *
from OpenGL.GLU import *

N=30
vertices = [[[0.0]*3 for _ in range(N)] for _ in range(N)]
colors = [[[0.0]*3 for _ in range(N)] for _ in range(N)]

def calculate_vertices():
    global vertices, N, colors
    for i in range(N):
        u = i/(N-1.0)
        for j in range(N):
            v = j/(N-1.0)

            xz = (-90*u**5+225*u**4-270*u**3+180*u**2-45*u)
            x = xz*math.cos(math.pi*v)
            y = 160*u**4-320*u**3+160*u**2-5
            z = xz*math.sin(math.pi*v)

            vertices[i][j] = [x,y,z]
            colors[i][j] = [random.random(),random.random(),random.random()]


def startup():
    update_viewport(None, 400, 400)
    glClearColor(0.0, 0.0, 0.0, 1.0)
    #bufor glebi
    glEnable(GL_DEPTH_TEST)
    calculate_vertices()

def shutdown():
    pass

def render(time):
    #czyszczenie bufora koloru
    glClear(GL_DEPTH_BUFFER_BIT|GL_COLOR_BUFFER_BIT)

    glLoadIdentity()
    #funkcja spin z przeliczeniem czasu na kat
    angle = time*180/math.pi
    spin(angle)
    #rysowanie osi ukladu
    axes()

    glBegin(GL_TRIANGLES)
    for i in range(N-1):
        for j in range(N-1):
            # lewy dol, prawy dol, lewy gora
            glColor3fv(colors[i][j])
            glVertex3fv(vertices[i][j])

            glColor3fv(colors[i+1][j])
            glVertex3fv(vertices[i+1][j])

            glColor3fv(colors[i][j+1])
            glVertex3fv(vertices[i][j+1])

            #prawy dol, lewy gora, prawy gora
            glColor3fv(colors[i+1][j])
            glVertex3fv(vertices[i+1][j])

            glColor3fv(colors[i][j+1])
            glVertex3fv(vertices[i][j+1])

            glColor3fv(colors[i+1][j+1])
            glVertex3fv(vertices[i+1][j+1])

    glEnd()

    glFlush()

#uproszczony uklad wspolrzednych
def axes():
    glBegin(GL_LINES)

#red X
    glColor3f(1.0, 0.0, 0.0)
    glVertex3f(-5.0, 0.0, 0.0)
    glVertex3f(5.0, 0.0, 0.0)
#green Y
    glColor3f(0.0, 1.0, 0.0)
    glVertex3f(0.0, -5.0, 0.0)
    glVertex3f(0.0, 5.0, 0.0)
#blue Z
    glColor3f(0.0, 0.0, 1.0)
    glVertex3f(0.0, 0.0, -5.0)
    glVertex3f(0.0, 0.0, 5.0)

    glEnd()

#animacja obrotu
def spin(angle):
    glRotate(angle, 1.0, 0.0, 0.0)
    glRotate(angle, 0.0, 1.0, 0.0)
    glRotate(angle, 0.0, 0.0, 1.0)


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
        glOrtho(-7.5, 7.5, -7.5/aspect_ratio, 7.5/aspect_ratio, 7.5, -7.5)
    else:
        glOrtho(-7.5*aspect_ratio, 7.5*aspect_ratio, -7.5, 7.5, 7.5, -7.5)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

def main():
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
        render(glfw.get_time())
        glfw.swap_buffers(window)
        glfw.wait_events()
    shutdown()

    glfw.terminate()

if __name__ == '__main__':
    main()