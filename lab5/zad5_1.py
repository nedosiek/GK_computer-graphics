import sys
import math
import glfw
import random
from OpenGL.GL import *
from OpenGL.GLU import *

#model Phonga
# skladowe koloru materialu
mat_ambient = [1.0, 1.0, 1.0, 1.0]
mat_diffuse = [1.0, 1.0, 1.0, 1.0]
mat_specular = [1.0, 1.0, 1.0, 1.0]
#stopien polyskiwosci materialu
mat_shininess = 20.0

#kolor zrodla swiatla
light0_ambient = [0.1, 0.1, 0.0, 1.0]
light0_diffuse = [0.8, 0.8, 0.0, 1.0]
light0_specular = [1.0, 1.0, 1.0, 1.0]
#zmienna, opisujaca polozenie zrodel swiatla
light0_position = [10.0, 0.0, 10.0, 1.0]

light1_ambient = [0.1, 0.0, 0.1, 1.0]
light1_diffuse = [0.0, 0.0, 0.8, 1.0]
light1_specular = [1.0, 1.0, 1.0, 1.0]
light1_position = [-10.0, 0.0, 0.0, 1.0]

#skladowe funkcji strat natezenia
att_constant = 1.0
att_linear = 0.05
att_quadratic = 0.001

select_comp = 1 #0: ambient, 1: diffuse, 2: specular
select_col = 0  #0: red, 1: green, 2: blue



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




#obliczenie roznicy polozen myszy
def mouse_motion_callback(window, x_pos, y_pos):
    global mouse_x_pos_old, delta_x, delta_y, mouse_y_pos_old
    #os X
    delta_x = x_pos - mouse_x_pos_old
    mouse_x_pos_old = x_pos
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




def render(time):
    global theta, phi
    glClear(GL_DEPTH_BUFFER_BIT|GL_COLOR_BUFFER_BIT)
    glLoadIdentity()

    gluLookAt(viewer[0], viewer[1], viewer[2],
              0.0, 0.0, 0.0, 0.0, 1.0, 0.0)
    if left_mouse_button_pressed:
        theta += delta_x * pix2angle
        phi += delta_y * pix2angle

    glRotatef(theta, 0.0, 1.0, 0.0)
    glRotatef(phi, 0.0, 0.0, 1.0)

    quadric = gluNewQuadric()
    gluQuadricDrawStyle(quadric, GLU_FILL)
    gluSphere(quadric, 3.0, 30, 30)
    gluDeleteQuadric(quadric)

    axes()
    #example_object()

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

    glMaterialfv(GL_FRONT, GL_AMBIENT, mat_ambient)
    glMaterialfv(GL_FRONT, GL_DIFFUSE, mat_diffuse)
    glMaterialfv(GL_FRONT, GL_SPECULAR, mat_specular)
    glMaterialf(GL_FRONT, GL_SHININESS, mat_shininess)

    glLightfv(GL_LIGHT0, GL_AMBIENT, light0_ambient)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light0_diffuse)
    glLightfv(GL_LIGHT0, GL_SPECULAR, light0_specular)
    glLightfv(GL_LIGHT0, GL_POSITION, light0_position)
    glLightf(GL_LIGHT0, GL_CONSTANT_ATTENUATION, att_constant)
    glLightf(GL_LIGHT0, GL_LINEAR_ATTENUATION, att_linear)
    glLightf(GL_LIGHT0, GL_QUADRATIC_ATTENUATION, att_quadratic)

    glLightfv(GL_LIGHT1, GL_AMBIENT, light1_ambient)
    glLightfv(GL_LIGHT1, GL_DIFFUSE, light1_diffuse)
    glLightfv(GL_LIGHT1, GL_SPECULAR, light1_specular)
    glLightfv(GL_LIGHT1, GL_POSITION, light1_position)
    glLightf(GL_LIGHT1, GL_CONSTANT_ATTENUATION, att_constant)
    glLightf(GL_LIGHT1, GL_LINEAR_ATTENUATION, att_linear)
    glLightf(GL_LIGHT1, GL_QUADRATIC_ATTENUATION, att_quadratic)

    glShadeModel(GL_SMOOTH)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0) #konkretne zrodlo swiatla
    glEnable(GL_LIGHT1)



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