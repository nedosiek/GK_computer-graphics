import sys
import numpy as np
import math
import glfw
from OpenGL.GL import *
from OpenGL.GLU import *
from PIL import Image

viewer = [0.0, 0.0, 10.0]
theta = 0.0
phi = 0.0
pix2angle = 1.0
left_mouse_button_pressed = 0
mouse_x_pos_old = 0
mouse_y_pos_old = 0
delta_x = 0
delta_y = 0

show_wall = True
current = 0

image1_data = None
image2_data = None

N = 30
vertices = [[[0.0]*3 for _ in range(N)] for _ in range(N)]
coordinates = [[[0.0]*2 for _ in range(N)] for _ in range(N)]

def calculate_vertices():
    global vertices, N, coordinates
    for i in range(N):
        u = i/(N-1.0)
        for j in range(N):
            v = j/(N-1.0)

            xz = (-90*u**5+225*u**4-270*u**3+180*u**2-45*u)
            x = xz*math.cos(math.pi*v)
            y = 160*u**4-320*u**3+160*u**2-5
            z = xz*math.sin(math.pi*v)

            vertices[i][j] = [x,y,z]

            coordinates[i][j] = [u, 1.0-v]


def draw_egg():
    #CCW - counter clockwise - przeciw zegara
    global coordinates, vertices
    glBegin(GL_TRIANGLES)
    for i in range(N-1):
        for j in range(N-1):

            # Ai,j   Bi,j+1
            # Ci+1,j Di+1,j+1
            if i<(N-1)/2:
                #A-C-B
                glTexCoord2fv(coordinates[i][j])
                glVertex3fv(vertices[i][j])
                glTexCoord2fv(coordinates[i+1][j])
                glVertex3fv(vertices[i+1][j])
                glTexCoord2fv(coordinates[i][j+1])
                glVertex3fv(vertices[i][j+1])

                # B-C-D
                glTexCoord2fv(coordinates[i][j+1])
                glVertex3fv(vertices[i][j+1])
                glTexCoord2fv(coordinates[i+1][j])
                glVertex3fv(vertices[i+1][j])
                glTexCoord2fv(coordinates[i+1][j+1])
                glVertex3fv(vertices[i+1][j+1])
            else:
                glTexCoord2fv(coordinates[i][j])
                glVertex3fv(vertices[i][j])
                glTexCoord2fv(coordinates[i][j+1])
                glVertex3fv(vertices[i][j+1])
                glTexCoord2fv(coordinates[i+1][j])
                glVertex3fv(vertices[i+1][j])


                glTexCoord2fv(coordinates[i][j+1])
                glVertex3fv(vertices[i][j+1])
                glTexCoord2fv(coordinates[i+1][j+1])
                glVertex3fv(vertices[i+1][j+1])
                glTexCoord2fv(coordinates[i+1][j])
                glVertex3fv(vertices[i+1][j])


    glEnd()

# wyjscie przy ESC
def keyboard_key_callback(window, key, scancode, action, mods):
    global show_wall, current

    if key == glfw.KEY_ESCAPE:
        glfw.set_window_should_close(window, True)
    if key == glfw.KEY_SPACE and action == glfw.PRESS:
        show_wall = not show_wall
    if key == glfw.KEY_T and action == glfw.PRESS:
        if image1_data is None or image2_data is None: return
        current = 1 - current
        img = image1_data if current ==0 else image2_data

        glTexImage2D(
            GL_TEXTURE_2D, 0, 3, img.size[0], img.size[1],
            0, GL_RGB, GL_UNSIGNED_BYTE, img.tobytes("raw", "RGB", 0, -1)
        )


#obliczenie roznicy polozen myszy
def mouse_motion_callback(window, x_pos, y_pos):
    global mouse_x_pos_old, delta_x, delta_y, mouse_y_pos_old
    delta_x = x_pos - mouse_x_pos_old
    mouse_x_pos_old = x_pos
    delta_y = y_pos - mouse_y_pos_old
    mouse_y_pos_old = y_pos

#czy lewy przycisk wcisniety
def mouse_button_callback(window, button, action, mods):
    global left_mouse_button_pressed, right_mouse_button_pressed
    if button == glfw.MOUSE_BUTTON_LEFT:
        left_mouse_button_pressed = 1 if action == glfw.PRESS else 0
    if button == glfw.MOUSE_BUTTON_RIGHT:
        right_mouse_button_pressed = 1 if action == glfw.PRESS else 0



def render(time):
    global theta, phi
    glClear(GL_DEPTH_BUFFER_BIT|GL_COLOR_BUFFER_BIT)
    glLoadIdentity()

    gluLookAt(viewer[0], viewer[1], viewer[2],
              0.0, 0.0, 0.0, 0.0, 1.0, 0.0)
    if left_mouse_button_pressed:
        theta += delta_x * pix2angle
        phi += delta_y * pix2angle

    glRotate(theta, 0.0, 1.0, 0.0)
    glRotate(phi, 0.0, 0.0, 1.0)

    draw_egg()
    glFlush()


def update_viewport(window, width, height):
    global pix2angle
    if height == 0:
        height = 1
    if width == 0:
        width = 1
    aspect_ratio = width / float(height)

    pix2angle = 360.0/width

    glMatrixMode(GL_PROJECTION)
    glViewport(0, 0, width, height)
    glLoadIdentity()

    gluPerspective(70.0, aspect_ratio, 0.1, 300.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

def startup():
    global image1_data, image2_data
    update_viewport(None, 400, 400)
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glEnable(GL_DEPTH_TEST)

    glEnable(GL_TEXTURE_2D)
    glEnable(GL_CULL_FACE)

    glTexEnvi(GL_TEXTURE_ENV, GL_TEXTURE_ENV_MODE, GL_MODULATE)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    image1 = Image.open("../dihowski.tga")
    image2 = Image.open("kot.tga.png")

    image1_data = image1
    image2_data = image2

    glTexImage2D(
        GL_TEXTURE_2D, 0, 3, image1.size[0], image1.size[1],
        0, GL_RGB, GL_UNSIGNED_BYTE, image1.tobytes("raw", "RGB", 0, -1)
    )
    print("Nacisnij T aby przełączyć")

    calculate_vertices()



def shutdown():
    pass

def main():
    if not glfw.init():
        sys.exit(-1)

    window = glfw.create_window(400, 400, __file__, None, None)
    if not window:
        glfw.terminate()
        sys.exit(-1)

    glfw.make_context_current(window)
    glfw.swap_interval(1)

    glfw.set_key_callback(window, keyboard_key_callback)
    glfw.set_cursor_pos_callback(window, mouse_motion_callback)
    glfw.set_mouse_button_callback(window, mouse_button_callback)
    glfw.set_framebuffer_size_callback(window, update_viewport)

    startup()
    while not glfw.window_should_close(window):
        render(glfw.get_time())
        glfw.swap_buffers(window)
        glfw.poll_events()
    shutdown()
    glfw.terminate()

if __name__ == '__main__':
    main()