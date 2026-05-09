"""
Module containing functions for generation of specific PyQt widgets.
"""
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from PyQt5 import QtCore

min_value_width = 50
min_label_width = 150


def value_label(text):
    """
    Returns a label for displaying a value with a specified text

    Parameters
    ----------
    text : str
        text to display on the label. It was intended to be a numbe such as '0', '56', ...

    Returns
    -------
    QLabel
    """
    label = QLabel(text)
    label.setMinimumWidth(min_value_width)
    label.setAlignment(QtCore.Qt.AlignRight)
    return label


def slider(mn, mx, step, value, fn):
    """
    Returns a slider of specified properties

    Parameters
    ----------
    mn : int
        minimal value
    mx : int
        maximal value
    step : int
        step size
    value : int
        a value to be displayed
    fn : Callable[]
        event handler on change

    Returns
    -------
    QSlider

    """
    slider = QSlider(Qt.Horizontal)
    slider.setMinimum(mn)
    slider.setMaximum(mx)
    slider.setSingleStep(step)
    slider.setValue(value)
    slider.valueChanged.connect(fn)
    return slider


def checkbox_filter(name, checked, fn):
    """
    Returns a checkbox for filters in Filter menu

    Parameters
    ----------
    name : str
        name of the filter such as 'Gaussian'
    checked : bool
    fn : Callable[]
        event handler on change

    Returns
    -------
    QCheckBox
    """
    checkbox = QCheckBox(name)
    checkbox.setChecked(checked)
    checkbox.setMinimumWidth(min_label_width)
    checkbox.stateChanged.connect(fn)
    return checkbox


def button(icon, name, font, disabled, fn):
    """
    Returns a button.

    Parameters
    ----------
    icon : str
        name of the .png file in sprinpim/icons folder
    name : str
        Name of the button to be displayed
    font : QFont
        Font for the displayed text
    disabled : bool
    fn : Callable[]
        event handler on change

    Returns
    -------
    QPushButton

    """
    if icon == None:
        button = QPushButton(name)
    else:
        button = QPushButton(QIcon('sprinpim/icons/{}.png'.format(icon)), name)
    button.setFont(font)
    button.setDisabled(disabled)
    button.clicked.connect(fn)
    return button


def layout_slider(label, slider, info):
    """
    Returns a layout of slider, label and label displaying the value

    Parameters
    ----------
    label : Qlabel
    slider : QSlider
    info : Qlabel

    Returns
    -------
    QHBoxLayout
    """
    layout = QHBoxLayout()
    layout.addWidget(label)
    layout.addWidget(slider)
    layout.addWidget(info)
    return layout


def combo_box():
    """
    Returns a Combobox for the selection of image type

    Returns
    -------
    QComboBox
    """
    cb = QComboBox()
    items = [
        'raw',
        'int',
        'diff',
        'corr',
        'four_r',
        'four_i',
        'four_d',
        'mask',
        'defects',
        'spots'
    ]
    for item in items:
        cb.addItem(item)
    cb.setCurrentText('diff')

    return cb
