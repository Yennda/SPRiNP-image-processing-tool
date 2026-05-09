"""
Module containing small handy functions.
"""
import numpy as np
import os
import random


def frame_times(file_content):
    """
    Creates array containing the time of the frame and its duration for all frames

    Parameters
    ----------
    file_content : list
        list of rows in the .tsv info file

    Returns
    -------
    np.array
        [[time, duration], ... ] for every frame
    """
    time0 = int(file_content[1].split()[0])
    time_info = []
    time_last = time0

    for line in file_content[1:]:
        time_actual = int(line.split()[0])
        time_info.append([
            (time_actual - time0) / 1e7,
            (time_actual - time_last) / 1e7
        ])
        time_last = time_actual

    return np.array(time_info)


def SecToMin(sec):
    """
    Converts seconds to minutes and seconds

    Parameters
    ----------
    sec : time in seconds

    Returns
    -------
    time
    """
    return '{:.0f}:{:.1f}'.format(sec // 60, sec % 60)


def BoolFromCheckBox(checkbox):
    """
    Reads the state of the checkbox and returns True/False according to its state

    Parameters
    ----------
    checkbox : QCheckBox

    Returns
    -------
    bool
        True/False according to the state of the checkbox
    """
    if checkbox.checkState() == 0:
        return False
    else:
        return True


def read_file_info(path):
    """
    Reads the .tsv file related to image data specified by the path

    Parameters
    ----------
    path : str  
        path - folder and file name of the info file

    Returns
    -------
    tuple
        information about the image data
        (width, height, time of acquiring the frame, averaging, number of frames, exposition time in seconds)

    """
    with open(path + '.tsv') as f:
        next(f)
        lines = f.readlines()
    t0, width, height, __, ets, avg, ___ = lines[0].split('\t')
    t2, *_ = lines[1].split('\t')

    return int(width), int(height), (int(t2) - int(t0)) / 1e7, int(avg), int(len(lines)), float(ets)


def fourier_filter_threshold(img, level):
    """
    Fouriere filter, spatial frequencies of the intensity hgher than the level are set to 0.

    Parameters
    ----------
    img : np.array
    level : float

    Returns
    -------
    np.array
        Image with applied fourier filter
    """
    f = np.fft.rfftn(img)
    f[f > np.exp(level / 20)] = 0

    # f[:25, :25] = 0
    # f[-25:, -25:] = 0
    return np.real(np.fft.irfftn(f))


def true_coordinate(x):
    """
    returns the true coordinate in the image from the coordinate in the figure

    Parameters
    ----------
    x : float
        coordinate in the figure

    Returns
    -------
    int
        coordinate in the image

    """
    return int((x + 0.5) // 1)


def random_color():
    """
    Generates random color in rgb format, each channel has a value in the interval (0, 1)

    Returns
    -------
    tuple
        color in rgb format
    """
    return (
        random.random(),
        random.random(),
        random.random()
    )


def random_color_int():
    """
    Generates random color in rgb format, each channel has a value in the interval (0, 255)

    Returns
    -------
    tuple
        color in rgb format
    """
    return (
        random.randint(0, 255),
        random.randint(0, 255),
        random.randint(0, 255)
    )


def generate_random_color():
    """
    Generates random color in rgb hexadecimal format

    Returns
    -------
    str
        color in rgb format
    """
    r, g, b = 255, 255, 255
    while (r + g + b) > 2 * 255:

        r = random.randint(0, 255)
        g = random.randint(0, 255)
        b = random.randint(0, 255)
    return '#{:02x}{:02x}{:02x}'.format(r, g, b)


def generate_random_color_light():
    """
    Generates light random color in rgb format, each channel has a value in the interval (0, 255)

    Returns
    -------
    str
        color in rgb format
    """
    r, g, b = 0, 0, 0
    while (r + g + b) > 2.8 * 255 or (r + g + b) < 2.5 * 255:
        r = random.randint(0, 255)
        g = random.randint(0, 255)
        b = random.randint(0, 255)
    return '#{:02x}{:02x}{:02x}'.format(r, g, b)


def upper_lim(x, limit):
    """
    If the value is lower than the limit, it returns the value, if larger, it returns the limit

    Parameters
    ----------
    x : float
    limit : float

    Returns
    -------
    float
    """
    if x <= limit:
        return x
    else:
        return limit


def lower_lim(x, limit):
    """
    If the value is larger than the limit, it returns the value, if smaller, it returns the limit

    Parameters
    ----------
    x : float
    limit : float

    Returns
    -------
    float
    """
    if x >= limit:
        return x
    else:
        return limit


def before_save_file(path):
    """
    Dialog before overwriting an existing file

    Parameters
    ----------
    path : str
        path of the file

    Returns
    -------
    bool
        True - overwrite the file, False do Not overwrite the file
    """
    if os.path.isfile(path):
        print('=' * 80)

        print(
            'Old data in {} will be overwriten.'
            'Type "y" as yes or "n"'
            'as no bellow in the command line.'.format(path))

        print('=' * 80)
        result = input()

        if result == 'y':
            os.remove(path)

            return True

        return False

    return True
