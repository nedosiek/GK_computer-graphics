import sys
import math
import glfw
import random
from OpenGL.GL import *
from OpenGL.GLU import *

phi = 0.0 #kat obrotu wokol x
mouse_y_pos_old = 0 # poprzednie Y
delta_y = 0.0 # roznica polozen myszy w pionie

scale = 1.0 #wspolczynnik skalowania obiektu
right_mouse_button_pressed = 0 #stan prawego przycisku

R = 10.0 # promien - prawy przycisk

mode = 0 # obracanie obiektu, 1: poruszanie kamera
obj_theta = 0.0 #kat obrotu
obj_phi = 0.0

# informacje o polozeniu obserwatora
viewer = [0.0, 0.0, 10.0]

#wartosc katu obrotu
theta = 90.0

#czynnik skalujacy - maksymalny ruch mysza = 360 stopni
pix2angle = 1.0

# stan przycisku myszy
left_mouse_button_pressed = 0

# ostatnie polozenie w poziomie
mouse_x_pos_old = 0

# roznica polozen myszy
delta_x = 0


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


def example_object():
    glColor3f(1.0, 1.0, 1.0)
    glBegin(GL_TRIANGLES)
    glVertex3f(0.0, 1.0, 0.0)
    glVertex3f(-1.0, -1.0, 0.0)
    glVertex3f(1.0, -1.0, 0.0)
    glEnd()

# wyjscie przy ESC
def keyboard_key_callback(window, key, scancode, action, mods):
    global mode
    if key == glfw.KEY_ESCAPE and action == glfw.PRESS:
        glfw.set_window_should_close(window, True)

    # przelaczanie klawiszem M
    if key == glfw.KEY_M and action == glfw.PRESS:
        mode = 1-mode
        print(f"Tryb: {'Kamera' if mode == 1 else 'Obiekt'}")

#obliczenie roznicy polozen myszy
def mouse_motion_callback(window, x_pos, y_pos):
    global mouse_x_pos_old, delta_x, delta_y, mouse_y_pos_old
    #os X
    # delta_x = x_pos - mouse_x_pos_old
    # mouse_x_pos_old = x_pos
    #os Y
    delta_y = y_pos - mouse_y_pos_old
    mouse_y_pos_old = y_pos

#czy lewy przycisk wcisniety
def mouse_button_callback(window, button, action, mods):
    global left_mouse_button_pressed, right_mouse_button_pressed
    if button == glfw.MOUSE_BUTTON_LEFT and action == glfw.PRESS:
        left_mouse_button_pressed = 1
    else:
        left_mouse_button_pressed = 0

    if button == glfw.MOUSE_BUTTON_RIGHT and action == glfw.PRESS:
        right_mouse_button_pressed = 1
    else:
        right_mouse_button_pressed = 0




def render(time):
    global theta, phi, R, obj_phi, obj_theta, scale
    glClear(GL_DEPTH_BUFFER_BIT|GL_COLOR_BUFFER_BIT)
    glLoadIdentity()

    if mode==1:
        if left_mouse_button_pressed:
            theta += delta_x*pix2angle
            phi += delta_y*pix2angle

        if right_mouse_button_pressed:
            R += delta_y*0.1
            if R < 2.0: R = 2.0
            if R> 50.0: R = 50.0

        theta%=360
        phi%=360

        #jesli pod obiektem odwracamy gore
        up_y = 1.0
        if 90<phi<270:
            up_y = -1.0

        rad_theta = theta*math.pi/180.0
        rad_phi = phi * math.pi / 180.0

        x_eye = R*math.cos(rad_theta)*math.cos(rad_phi)
        y_eye = R*math.sin(rad_phi)
        z_eye = R*math.sin(rad_theta)*math.cos(rad_phi)


        gluLookAt(x_eye, y_eye, z_eye, 0.0, 0.0, 0.0, 0.0, up_y, 0.0)

    else:
        gluLookAt(0.0, 0.0, 10.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0)
        if left_mouse_button_pressed:
            obj_phi += delta_y*pix2angle

        if right_mouse_button_pressed:
            scale += delta_y*0.01
            if scale < 0.01: scale = 0.01

        #glRotatef(obj_theta, 0.0, 1.0, 0.0)
        glRotatef(obj_phi, 1.0, 0.0, 0.0)
        glScalef(scale, scale, scale)

    axes()
    example_object()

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
    update_viewport(None, 400, 400)
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glEnable(GL_DEPTH_TEST)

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