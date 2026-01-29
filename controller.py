from PyQt6.QtOpenGL import (QOpenGLBuffer, QOpenGLShader, QOpenGLShaderProgram,
                           QOpenGLTexture)
from PyQt6.QtGui import QMatrix4x4,QVector3D
from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
from PyQt6.QtOpenGLWidgets import QOpenGLWidget
import numpy as np
from lightoptions import light, model, material

class MyGLWidget(QOpenGLWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.rotation = [0, 0]
        self.scale = [1, 1, 1]
        self.viewer = [2, 2, 2]
        self.translate = [0, 0, 0]
        self.num_isolines = 20
        self.radius = 1.0
        self.figure = []
        self.projection = 'Перспективная'
    
    def initializeGL(self):
        glClearColor(0.0, 0.0, 0.0, 1.0)
        self.create_figure(1, -0.9)

    def resizeGL(self, width: int, height: int):
        glViewport(0, 0, width, height)

    def light_settings(self):
        for lights in light.keys():
            for light_params in light[lights].keys():
                glEnable(getattr(OpenGL.GL,lights))
                if light_params == 'GL_SPOT_DIRECTION':
                    x,y,z = light[lights][light_params][:3]
                glLightfv(getattr(OpenGL.GL,lights),getattr(OpenGL.GL,light_params), light[lights][light_params])   
        for model_params in model.keys():
            if type(model[model_params]) == str:
                glLightModeli(getattr(OpenGL.GL, model_params), getattr(OpenGL.GL,model[model_params]))
            else:
                glLightModelfv(getattr(OpenGL.GL, model_params), model[model_params])
        for mat in material.keys():
            for prop in material[mat].keys():
                glMaterialfv(getattr(OpenGL.GL,mat), getattr(OpenGL.GL,prop), material[mat][prop])

    def paintGL(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        if self.projection == 'Перспективная':
            gluPerspective(100, self.width() / self.height(), 0.001, 10000.0)
        else:
            glOrtho(-1,1,-1,1,-1000,10000)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        gluLookAt(self.viewer[0],self.viewer[1],self.viewer[2],0,0,0,0,1,0)
        glBegin(GL_LINES)
        glColor3f(1,0,0)
        glVertex3f(0, 0, 0)
        glVertex3f(5, 0, 0)
        glColor3f(0, 1, 0)
        glVertex3f(0, 0, 0)
        glVertex3f(0, 5, 0)
        glColor3f(0, 0, 1)
        glVertex3f(0, 0, 0)
        glVertex3f(0, 0, 5)
        glEnd()
        glTranslatef(self.translate[0], self.translate[1], self.translate[2])
        glRotatef(self.rotation[0], 1, 0, 0)
        glRotatef(self.rotation[1], 0, 1, 0)
        glScalef(self.scale[0], self.scale[1], self.scale[2])
        glEnable(GL_LIGHTING)
        glPushMatrix()
        glRotatef(-self.rotation[1], 0, 1, 0)
        glRotatef(-self.rotation[0], 1, 0, 0)

        glTranslatef(-self.translate[0], -self.translate[1], -self.translate[2])
        self.light_settings()
        glPopMatrix()
        self.draw_figure2()
        glDisable(GL_LIGHTING)
        self.update()

    def draw_figure2(self):
        glColor3f(1.0,1.0,0.0)
        for i in range(2):
            for j in range(self.num_isolines):
                glColor3f(1.0,1.0,0.0)
                for k in range(self.num_isolines):
                    glBegin(GL_POLYGON)
                    vertex_index1 = int(len(self.figure) / 2) * i + j * self.num_isolines + k 
                    vertex_index2 = int(len(self.figure) / 2) * i + j * self.num_isolines + (k + 1) % self.num_isolines
                    vertex_index3 = int(len(self.figure) / 2) * i + ((j + 1) % self.num_isolines) * self.num_isolines + (k + 1) % self.num_isolines
                    vertex_index4 = int(len(self.figure) / 2) * i + ((j + 1) % self.num_isolines) * self.num_isolines + k 
                    x, y, z = self.figure[vertex_index1]
                    glVertex3f(x, y, z)
                    x, y, z = self.figure[vertex_index2]
                    glVertex3f(x, y, z)
                    x, y, z = self.figure[vertex_index3]
                    glVertex3f(x, y, z)
                    x, y, z = self.figure[vertex_index4]
                    glVertex3f(x, y, z)
                    glEnd()

            glColor3f(1.0,0.0,0.0)
            glBegin(GL_LINES)
            for k in range(self.num_isolines * 2 - 1):
                vertex_index1 = int(len(self.figure) / 2) * i + self.num_isolines ** 2 + k
                vertex_index2 = int(len(self.figure) / 2) * i + self.num_isolines ** 2 + k + 1
                x1, y1, z1 = self.figure[vertex_index1]
                x2, y2, z2 = self.figure[vertex_index2]
                glVertex3f(x1, y1, z1)
                glVertex3f(x2, y2, z2)
            glEnd()

    def draw_figure(self):
        glColor3f(1.0,1.0,0.0)
        for i in range(2):
            for j in range(self.num_isolines):
                glBegin(GL_LINE_LOOP)
                for k in range(self.num_isolines):
                    vertex_index = int(len(self.figure) / 2) * i + j * self.num_isolines + k
                    x, y, z = self.figure[vertex_index]
                    glVertex3f(x, y, z)
                glEnd()

            glBegin(GL_LINES)
            for k in range(self.num_isolines * 2 - 1):
                vertex_index1 = int(len(self.figure) / 2) * i + self.num_isolines ** 2 + k
                vertex_index2 = int(len(self.figure) / 2) * i + self.num_isolines ** 2 + k + 1
                x1, y1, z1 = self.figure[vertex_index1]
                x2, y2, z2 = self.figure[vertex_index2]
                glVertex3f(x1, y1, z1)
                glVertex3f(x2, y2, z2)
            glEnd()

    def create_figure(self,height1, height2):
        self.figure = []
        self.create_conus(height1)
        self.create_conus(height2)
                    
    def create_conus(self,height):
        step = self.radius / self.num_isolines
        for i in range(self.num_isolines):
            current = step * (i + 1)
            for j in range(self.num_isolines):
                angle = 2 * np.pi * j / self.num_isolines
                x = current * np.cos(angle)
                z = current * np.sin(angle)
                self.figure.append([x, height - (height / self.radius) * current , z])
        for i in range(self.num_isolines):
            self.figure.append(self.figure[self.num_isolines * (self.num_isolines -1) + i])
            self.figure.append([0,height,0])