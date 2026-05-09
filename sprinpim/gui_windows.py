"""
Module containing classes for PyQT windows.
"""

from PyQt5.QtWidgets import *
from PyQt5.Qt import QVBoxLayout, QIcon
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from PyQt5 import QtCore, QtWidgets

from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar


class OKDialog(QDialog):
    """
    Class overwriting QDialog. It displays a dialog widnow with a specified message and OK button.
    """

    def __init__(self, title, message, *args, **kwargs):
        super(OKDialog, self).__init__(*args, **kwargs)

        self.setWindowTitle(title)

        QBtn = QDialogButtonBox.Ok

        self.buttonBox = QDialogButtonBox(QBtn)
        self.buttonBox.accepted.connect(self.accept)

        self.layout = QVBoxLayout()

        label_err = QLabel(message)
        label_err.setWordWrap(True)
        # label_err.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(label_err)

        self.layout.addWidget(self.buttonBox)
        self.setLayout(self.layout)
        self.exec_()

    def accept(self):
        """
        Event handler that closes the window after pressing OK
        """
        self.close()


class PlotWindow(QtWidgets.QMainWindow):
    """
    Class creating a separate window for matplotlib figures - image data and figures.
    """

    def __init__(self, canvas, color, *args, **kwargs):
        super(PlotWindow, self).__init__(*args, **kwargs)
        self.setWindowTitle(canvas.view.core_list[0].folder + '/' + canvas.view.core_list[0].file[:-2])

        toolbar = NavigationToolbar(canvas, self)
        canvas.nav_toolbar = toolbar

        layout = QtWidgets.QVBoxLayout()

        layout.addWidget(toolbar)

        line = QFrame()
        line.setFixedHeight(2)  # thickness of the line
        line.setMaximumHeight(3)
        line.setStyleSheet("background-color: {};".format(color))
        layout.addWidget(line)

        layout.addWidget(canvas)

        widget = QtWidgets.QWidget()
        widget.setLayout(layout)
        self.setCentralWidget(widget)

        self.show()
