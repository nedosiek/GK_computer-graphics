import sys
import glfw
from OpenGL.GL import *
from OpenGL.GLU import *
from PIL import Image

viewer = [0.0, 0.0, 10.0]
theta = 0.0
pix2angle = 1.0
left_mouse_button_pressed = 0
mouse_x_pos_old = 0
delta_x = 0

show_wall = True
current = 0

image1_data = None
image2_data = None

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

#czy lewy przycisk wcisniety
def mouse_button_callback(window, button, action, mods):
    global left_mouse_button_pressed
    if button == glfw.MOUSE_BUTTON_LEFT:
        left_mouse_button_pressed = 1 if action == glfw.PRESS else 0



def render(time):
    global theta
    glClear(GL_DEPTH_BUFFER_BIT|GL_COLOR_BUFFER_BIT)
    glLoadIdentity()

    gluLookAt(viewer[0], viewer[1], viewer[2],
              0.0, 0.0, 0.0, 0.0, 1.0, 0.0)
    if left_mouse_button_pressed:
        theta += delta_x * pix2angle

    glRotate(theta, 0.0, 1.0, 0.0)
    #glRotate(30.0, 1.0, 0.0, 0.0)

    glBegin(GL_TRIANGLES)
    gora = [0.0, 0.0, 5.0] #czub
    ld = [-5.0, -5.0, 0.0] # lewy dol
    pd = [5.0, -5.0, 0.0]  # prawy dol
    lg = [-5.0, 5.0, 0.0]  # lewy gora
    pg = [5.0, 5.0, 0.0]   # prawy gora

    uv = [0.5, 0.5] #srodek tekstury - czubek

    # dolna sciana
    glTexCoord2f(0.0, 0.0)
    glVertex3fv(ld)
    glTexCoord2f(1.0, 0.0)
    glVertex3fv(pd)
    glTexCoord2f(uv[0], uv[1])
    glVertex3fv(gora)

    #prawa sciana
    glTexCoord2f(1.0, 0.0)
    glVertex3fv(pd)
    glTexCoord2f(1.0, 1.0)
    glVertex3fv(pg)
    glTexCoord2f(uv[0], uv[1])
    glVertex3fv(gora)

    # lewa sciana
    glTexCoord2f(0.0, 1.0)
    glVertex3fv(lg)
    glTexCoord2f(0.0, 0.0)
    glVertex3fv(ld)
    glTexCoord2f(uv[0], uv[1])
    glVertex3fv(gora)

    #gowna sciana
    if show_wall:
        glTexCoord2f(1.0, 1.0)
        glVertex3fv(pg)
        glTexCoord2f(0.0, 1.0)
        glVertex3fv(lg)
        glTexCoord2f(uv[0], uv[1])
        glVertex3fv(gora)

    # dol
    glTexCoord2f(1.0, 0.0)
    glVertex3fv(ld)
    glTexCoord2f(1.0, 1.0)
    glVertex3fv(lg)
    glTexCoord2f(.0, 1.0)
    glVertex3fv(pg)

    glTexCoord2f(1.0, 0.0)
    glVertex3fv(ld)
    glTexCoord2f(0.0, 1.0)
    glVertex3fv(pg)
    glTexCoord2f(0.0, 0.0)
    glVertex3fv(pd)




    glEnd()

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