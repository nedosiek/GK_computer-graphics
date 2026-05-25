import sys
import math
import glfw
import numpy as np
import random
from OpenGL.GL import *
from OpenGL.GLU import *


N=30
points = [[[0.0]*3 for _ in range(N)] for _ in range(N)]
normals = [[[0.0]*3 for _ in range(N)] for _ in range(N)]
show_normals = False

#model Phonga
# skladowe koloru materialu
mat_ambient = [1.0, 1.0, 1.0, 1.0]
mat_diffuse = [1.0, 1.0, 1.0, 1.0]
mat_specular = [1.0, 1.0, 1.0, 1.0]
#stopien polyskiwosci materialu
mat_shininess = 20.0

#kolor zrodla swiatla
light_ambient = [0.1, 0.1, 0.0, 1.0]
light_diffuse = [0.8, 0.8, 0.0, 1.0]
light_specular = [1.0, 1.0, 1.0, 1.0]
#zmienna, opisujaca polozenie zrodel swiatla
light_position = [10.0, 0.0, 10.0, 1.0]

#skladowe funkcji strat natezenia
att_constant = 1.0
att_linear = 0.05
att_quadratic = 0.001

select_comp = 1 #0: ambient, 1: diffuse, 2: specular
select_col = 0  #0: red, 1: green, 2: blue

last_change = 0.0
cooldown_time = 0.2

light_theta = 0.0
light_phi = 0.0
light_R = 10.0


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


def calculate_points():
    for i in range(N):
        u = i / (N - 1.0)
        for j in range(N):
            v = j / (N - 1.0)

            xz = (-90 * u ** 5 + 225 * u ** 4 - 270 * u ** 3 + 180 * u ** 2 - 45 * u)
            x = xz * math.cos(math.pi * v)
            y = 160 * u ** 4 - 320 * u ** 3 + 160 * u ** 2 - 5
            z = xz * math.sin(math.pi * v)
            points[i][j] = [x, y, z]

            xzu = (-450*u**4+900*u**3-810*u**2+360*u-45)
            xu = xzu * math.cos(math.pi * v)
            xv = -math.pi*xz*math.sin(math.pi * v)
            yu = 640*u**3-960*u**2+320*u
            yv=0
            zu=xzu*math.sin(math.pi*v)
            zv = math.pi*xz*math.cos(math.pi*v)

            nx = yu*zv-zu*yv
            ny = zu*xv-xu*zv
            nz = xu*yv-yu*xv


            length = math.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
            if length > 0.0:
                nx /= length
                ny /= length
                nz /= length
                if (nx*x+ny*(y+5)+nz*z)<0:
                    nx = -nx
                    ny = -ny
                    nz = -nz

                normals[i][j] = [nx, ny, nz]
            else:
                normals[i][j] = [0,1,0]

            # length = math.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
            # if length > 0.0:
            #     normals[i][j] = [nx/length, ny/length, nz/length]
            # else:
            #     normals[i][j] = [0,1,0]

def draw_egg():
    glBegin(GL_TRIANGLES)
    for i in range(N-1):
        for j in range(N-1):
            glNormal3fv(normals[i][j])
            glVertex3fv(points[i][j])
            glNormal3fv(normals[i+1][j])
            glVertex3fv(points[i+1][j])
            glNormal3fv(normals[i][j+1])
            glVertex3fv(points[i][j+1])

            glNormal3fv(normals[i+1][j+1])
            glVertex3fv(points[i+1][j+1])
            glNormal3fv(normals[i][j+1])
            glVertex3fv(points[i][j+1])
            glNormal3fv(normals[i+1][j])
            glVertex3fv(points[i+1][j])

    glEnd()

def draw_normals():
    glDisable(GL_LIGHTING)
    glColor3f(1.0, 0.0, 1.0)
    glBegin(GL_LINES)
    for i in range(N):
        for j in range(N):
            glVertex3fv(points[i][j])
            glVertex3f(
                points[i][j][0]+normals[i][j][0]*0.5,
                points[i][j][1]+normals[i][j][1]*0.5,
                points[i][j][2]+normals[i][j][2]*0.5
            )
    glEnd()
    glEnable(GL_LIGHTING)

def print_text():
    comps = ["Ambient", "Diffuse", "Specular"]
    col = ["Red", "Green", "Blue"]
    def fmt(l): return f"[{l[0]:.1f}, {l[1]:.1f}, {l[2]:.1f}]"
    print(f"\nZmiana skladowej {comps[select_comp]} | Kolor: {col[select_col]}")
    print(f"Ambient: {fmt(light_ambient)}")
    print(f"Diffuse: {fmt(light_diffuse)}")
    print(f"Specular: {fmt(light_specular)}")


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


# wyjscie przy ESC
def keyboard_key_callback(window, key, scancode, action, mods):
    global mode, show_normals, select_comp, select_col, light_ambient, light_diffuse, light_specular, last_change

    current_time = glfw.get_time()

    # przelaczanie klawiszem M
    if key == glfw.KEY_1: select_comp = 0
    elif key == glfw.KEY_2: select_comp = 1
    elif key == glfw.KEY_3: select_comp = 2

    elif key == glfw.KEY_R: select_col = 0
    elif key == glfw.KEY_G: select_col = 1
    elif key == glfw.KEY_B: select_col = 2

    elif key == glfw.KEY_N and action == glfw.PRESS:
        show_normals = not show_normals

    elif key == glfw.KEY_UP or key == glfw.KEY_DOWN:
        if current_time - last_change < cooldown_time:
            return

        change = 0.1 if key == glfw.KEY_UP else -0.1
        target = [light_ambient, light_diffuse, light_specular][select_comp]
        target[select_col] = max(0.0, min(1.0, target[select_col]+change))
        last_change = current_time
        print_text()
    elif key == glfw.KEY_ESCAPE:
        glfw.set_window_should_close(window, True)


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
    if button == glfw.MOUSE_BUTTON_LEFT:
        left_mouse_button_pressed = 1 if action == glfw.PRESS else 0
    if button == glfw.MOUSE_BUTTON_RIGHT:
        right_mouse_button_pressed = 1 if action == glfw.PRESS else 0




def render(time):
    global light_theta, light_phi, light_R
    glClear(GL_DEPTH_BUFFER_BIT|GL_COLOR_BUFFER_BIT)
    glLoadIdentity()

    gluLookAt(viewer[0], viewer[1], viewer[2],
              0.0, 0.0, 0.0, 0.0, 1.0, 0.0)
    if left_mouse_button_pressed:
        light_theta += delta_x * pix2angle
        light_phi += delta_y * pix2angle

    if right_mouse_button_pressed:
        light_R += delta_y*0.1
        if light_R<2.0: light_R = 2.0

    rad_theta = light_theta*math.pi/180.0
    rad_phi = light_phi*math.pi/180.0

    x_s = light_R*math.cos(rad_theta)*math.cos(rad_phi)
    y_s = light_R*math.sin(rad_phi)
    z_s = light_R*math.sin(rad_theta)*math.cos(rad_phi)

    glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse)
    glLightfv(GL_LIGHT0, GL_SPECULAR, light_specular)
    glLightfv(GL_LIGHT0, GL_POSITION, [x_s, y_s, z_s, 1.0])

    draw_egg()

    if show_normals:
        draw_normals()

    glPushMatrix()
    glTranslatef(x_s, y_s, z_s)

    glDisable(GL_LIGHTING)
    glColor3f(1.0, 1.0, 1.0)
    q = gluNewQuadric()
    gluQuadricDrawStyle(q, GLU_LINE)
    gluSphere(q, 0.2, 6, 5)
    gluDeleteQuadric(q)
    glEnable(GL_LIGHTING)

    glPopMatrix()

    axes()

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

    calculate_points()

    glMaterialfv(GL_FRONT, GL_AMBIENT, mat_ambient)
    glMaterialfv(GL_FRONT, GL_DIFFUSE, mat_diffuse)
    glMaterialfv(GL_FRONT, GL_SPECULAR, mat_specular)
    glMaterialf(GL_FRONT, GL_SHININESS, mat_shininess)

    glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse)
    glLightfv(GL_LIGHT0, GL_SPECULAR, light_specular)
    # glLightfv(GL_LIGHT0, GL_POSITION, light_position)
    # glLightf(GL_LIGHT0, GL_CONSTANT_ATTENUATION, att_constant)
    # glLightf(GL_LIGHT0, GL_LINEAR_ATTENUATION, att_linear)
    # glLightf(GL_LIGHT0, GL_QUADRATIC_ATTENUATION, att_quadratic)

    glShadeModel(GL_SMOOTH)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0) #konkretne zrodlo swiatla
    print("Sterowanie: 1 - ambient, 2 - diffuse, 3 - specular | RGB- kolory | Up/Down - zmiana")
    print_text()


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