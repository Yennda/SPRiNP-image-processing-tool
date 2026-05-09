"""
Module for rendering and controlling image and figure data. It is based on matplotlib image/figure browser.
"""

import numpy as np
import os

import matplotlib
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.backend_bases import key_press_handler
from matplotlib.widgets import RectangleSelector
from mpl_toolkits.axes_grid1.anchored_artists import AnchoredSizeBar

import cv2
from PIL import Image
from sprinpim.global_var import *
import sprinpim.tools as tl

# Changes the font style of the matplotlib figures
matplotlib.rc('font', family='serif')
matplotlib.rc('font', serif='Palatino Linotype')
matplotlib.rc('text', usetex='false')
# matplotlib.rcParams.update({'font.size': 30}) # uncomment for larger font

matplotlib.rcParams['mathtext.fontset'] = 'custom'
matplotlib.rcParams['mathtext.rm'] = 'Palatino Linotype'
matplotlib.rcParams['mathtext.it'] = 'Palatino Linotype:italic'
matplotlib.rcParams['mathtext.bf'] = 'Palatino Linotype:bold'


class Canvas(FigureCanvasQTAgg):
    """
    Canvas class, it receives events (keyboard, mouse) for the View and runs corresponding methods
    """

    def __init__(self, view, img=True):
        self.view = view
        self.nav_toolbar = None
        self.plot_select_window = None
        self.main_window = None

        self.mask = None
        self.mask_img = None
        self.toggle_selector = None

        if img:
            super(Canvas, self).__init__(view.fig)
            self.mpl_connect('axes_enter_event', self.mouse_enter)
            self.mpl_connect('axes_leave_event', self.mouse_leave)

        else:
            super(Canvas, self).__init__(view.fig_info)
            self.mpl_connect('button_press_event', self.mouse_click_spr)

        self.mpl_connect('key_press_event', self.button_press)
        self.mpl_connect('scroll_event', self.mouse_scroll)

    def next_frame(self, df):
        """
        Calls the corresponding function of View

        Parameters
        ----------
        df : int
            number of frames to jump forward
        """
        self.view.next_frame(df)

    def mouse_click_spr(self, event):
        """
        Handles the mouseclick event in the spr signal figure and calls the next_frame method to jump into selected time

        Parameters
        ----------
        event : Event
        """
        if event.button == 1 and event.inaxes.get_title() != 'Histogram':
            self.next_frame(int(round(event.xdata)) - self.view.f)

    def mouse_enter(self, event):
        """
        Handles the event when cursor enters axis of a channel plot. Then it makes borders of the channel plot thicker.

        Parameters
        ----------
        event : Event
        """
        if event.inaxes is not None:
            for s in SIDES:
                event.inaxes.spines[s].set_linewidth(4)
        self.draw()

    def mouse_leave(self, event):
        """
        Handles the event when cursor leaves axis of a channel plot.
        Then it sets back borders of the channel plot to thin.

        Parameters
        ----------
        event : Event
        """
        if event.inaxes is not None:
            for s in SIDES:
                event.inaxes.spines[s].set_linewidth(2)
        self.draw()

    def mouse_scroll(self, event):
        """
        Handles scrolling event. It through the sequence in time.

        Parameters
        ----------
        event : Event
        """
        if event.button == 'down':
            self.next_frame(1)
        elif event.button == 'up':
            self.next_frame(-1)

    def save_frame(self, axes):
        """
        Saves the current image within the active axis as a .png and .tiff image into '/exports' folder

        Parameters
        ----------
        axes : Axes
        """
        if not os.path.isdir(axes.core_cdg.folder + FOLDER_EXPORTS):
            os.mkdir(axes.core_cdg.folder + FOLDER_EXPORTS)

        # creates the name, appends the right number at the end

        name = '{}/{}_f{:04.0f}'.format(
            axes.core_cdg.folder + FOLDER_EXPORTS,
            axes.core_cdg.file,
            self.view.f
        )

        i = 1
        while os.path.isfile(name + '_{:02d}.png'.format(i)):
            i += 1
        name += '_{:02d}'.format(i)

        img = axes.get_images()[0]
        xlim = [int(i) for i in axes.get_xlim()]
        ylim = [int(i) for i in axes.get_ylim()]

        # gets the current image, including cropping of the image by the zoom
        current = img.get_array()[
                  ylim[1]: ylim[0],
                  xlim[0]: xlim[1]
                  ]
        # condition distinguishing black-and-white from color image
        if len(current.shape) == 3:
            pilimage = Image.fromarray(current, mode="RGB")
            pilimage.save(name + '.png', 'png')
            print('File SAVED @{}'.format(name))
        else:
            current = (current - img.get_clim()[0]) / (img.get_clim()[1] - img.get_clim()[0]) * 255
            current[current > 255] = 255
            current[current < 0] = 0
            current = current.astype(np.uint8)

            pilimage = Image.fromarray(current)
            pilimage.save(name + '.tiff', 'tiff')
            pilimage.convert("L")
            pilimage.save(name + '.png', 'png')

            print('File SAVED @{}'.format(name))

    def save_animation(self, start=0, stop=50, speed=1, gif=True):
        """
        Creates animation and saves it as a gif/video file according to a given starting and end frame and speed up.

        Parameters
        ----------
        start : int
            first frame of the sequence
        stop : int
            last frame of the sequence
        speed : float
            factor dividing the duration of one frame. 1 - no speed up, 2 speed up, 0.5 - slow down
        gif : bool
            False - export as video file, True - export as a gif
        """
        for axes in self.view.axes:
            if not os.path.isdir(axes.core_cdg.folder + FOLDER_EXPORTS):
                os.mkdir(axes.core_cdg.folder + FOLDER_EXPORTS)

            if not gif:
                if not os.path.isdir(axes.core_cdg.folder + FOLDER_EXPORTS + '/tmp'):
                    os.mkdir(axes.core_cdg.folder + FOLDER_EXPORTS + '/tmp')

            self.view.next_frame(- self.view.f)
            self.view.next_frame(start)
            sequence = []

            for i in range(stop - start):
                print('\r\t{}/ {}'.format(i + 1, stop - start), end='')

                self.view.next_frame(1)

                img = axes.get_images()[0]
                xlim = [int(i) for i in axes.get_xlim()]
                ylim = [int(i) for i in axes.get_ylim()]

                current = img.get_array()[
                          ylim[1]: ylim[0],
                          xlim[0]: xlim[1]
                          ]

                current = (current - img.get_clim()[0]) / (img.get_clim()[1] - img.get_clim()[0]) * 255
                current[current > 255] = 255
                current[current < 0] = 0

                pilimage = Image.fromarray(current.astype(np.uint8))

                name = '{}/{}'.format(
                    axes.core_cdg.folder + FOLDER_EXPORTS + '/tmp',
                    axes.core_cdg.file,
                )

                if not gif:
                    pilimage.save(name + '_{:04d}.png'.format(i), 'png')

                sequence.append(pilimage.convert("P"))

            print('\n')

            name_gif = '{}/gif_{}'.format(
                axes.core_cdg.folder + FOLDER_EXPORTS,
                axes.core_cdg.file
            )

            i = 1
            while os.path.isfile(name_gif + '_{:02d}.gif'.format(i)):
                i += 1
            name_gif += '_{:02d}'.format(i)

            duration = np.median(axes.core_cdg._time_info[:, 1]) / speed

            if gif:
                sequence[0].save(name_gif + '.gif', save_all=True, append_images=sequence[1:], optimize=False,
                                 duration=duration * 1000, loop=0)
                axes.core_cdg.print('File SAVED @{}.gif'.format(name_gif))

            else:
                name_vid = '{}/vid_{}'.format(
                    axes.core_cdg.folder + FOLDER_EXPORTS,
                    axes.core_cdg.file
                )
                i = 1
                while os.path.isfile(name_vid + '_{:02d}.avi'.format(i)):
                    i += 1
                name_vid += '_{:02d}'.format(i)

                images = [img for img in os.listdir(axes.core_cdg.folder + FOLDER_EXPORTS + '/tmp') if img.endswith(".png")]
                frame = cv2.imread(os.path.join(axes.core_cdg.folder + FOLDER_EXPORTS + '/tmp', images[0]))
                height, width, layers = frame.shape

                video = cv2.VideoWriter(name_vid + '.avi', cv2.VideoWriter_fourcc(*'XVID'), 1 / duration,
                                        (width, height))

                for image in images:
                    video.write(cv2.imread(os.path.join(axes.core_cdg.folder + FOLDER_EXPORTS + '/tmp', image)))
                    os.remove(os.path.join(axes.core_cdg.folder + FOLDER_EXPORTS + '/tmp', image))

                cv2.destroyAllWindows()
                video.release()

                axes.core_cdg.print('File SAVED @{}.avi'.format(name_vid))

    def select_area(self, axes, view_type):
        """
        Creates the selector rectangle in the view and saves the marked area in the corresponding mask.

        Parameters
        ----------
        axes : Axes
        view_type : str
            type of the view such as 'diff', 'ommit', ... Indicates the mask the method should work with.
        """
        # TODO improve the effectivity. After multiple runs of this method, the application slows down.
        if self.mask is None:

            self.mask = np.zeros(axes.core_cdg.shape_img)
            if view_type == 'fourier':
                self.view.change_type_labels(axes, 'four_d')
                self.set_range(axes)

                if axes.core_cdg._mask_fourier is not None:
                    self.mask = axes.core_cdg._mask_fourier * 1

            elif view_type == 'ommit':
                if axes.core_cdg._mask_ommit is not None:
                    self.mask = axes.core_cdg._mask_ommit * 1

            elif view_type == 'np':
                self.view.change_type_labels(axes, 'diff')
                self.set_range(axes)

            self.mask_img = axes.imshow(
                self.mask,
                cmap='Blues',
                zorder=1,
                alpha=0.3,
                vmin=0,
                vmax=1
            )

            # if axes.toggle_selector is None:
            def toggle_selector(event):
                pass

            axes.toggle_selector = toggle_selector
            axes.toggle_selector.RS = RectangleSelector(
                axes,
                lambda eclick, erelease: self.handle_select_area(
                    axes,
                    view_type,
                    eclick,
                    erelease
                ),
                drawtype='box', useblit=True,
                button=[1, 3],  # don't use middle button
                minspanx=5,
                minspany=5,
                spancoords='pixels',
                interactive=True
            )
            self.mpl_connect('key_press_event', axes.toggle_selector)

            # else:
            #     axes.toggle_selector.RS.set_active(True)

        else:

            if view_type == 'fourier':
                if len(self.mask.nonzero()[0]) == 0:
                    axes.core_cdg._mask_fourier = None

                axes.core_cdg._mask_fourier = self.mask == 1
                self.view.change_type_labels(axes, 'diff')
                self.set_range(axes)

            elif view_type == 'ommit':
                if len(self.mask.nonzero()[0]) == 0:
                    axes.core_cdg._mask_ommit = None
                axes.core_cdg._mask_ommit = self.mask == 1

            self.mask = None
            self.mask_img.remove()
            axes.toggle_selector.RS.set_active(False)
            axes.toggle_selector.RS.set_visible(False)
            del axes.toggle_selector.RS
        self.next_frame(0)
        self.draw()

    def handle_select_area(self, axes, view_type, eclick, erelease):
        """
        Handles change of the selector rectangle

        Parameters
        ----------
        axes : Axes
        view_type : str
            type of the view such as 'diff', 'ommit', ... Indicates the mask the method should work with.
        eclick
        erelease
        """
        corner_1 = [tl.true_coordinate(b) for b in (eclick.xdata, eclick.ydata)]
        corner_2 = [tl.true_coordinate(e) for e in (erelease.xdata, erelease.ydata)]

        if view_type == 'np':
            span_x = np.array([
                corner_1[0] + 1 - 2,
                corner_2[0] + 2
            ])
            span_y = np.array([
                corner_1[1] + 1 - 2,
                corner_2[1] + 2
            ])
            idea3d = np.zeros((span_y[1] - span_y[0], span_x[1] - span_x[0], 2 * axes.core_cdg.k))

            for i in range(2 * axes.core_cdg.k):
                idea3d[:, :, i] = axes.core_cdg.frame(self.view.f + axes.core_cdg.k - i)[
                                  span_y[0]: span_y[1],
                                  span_x[0]: span_x[1]]

            print('Idea norm: {}'.format(np.sum(np.abs(idea3d))))

            axes.core_cdg.idea3d = idea3d / np.sum(np.abs(idea3d))
            print('Pattern chosen')

            axes.core_cdg.save_idea()

        else:
            self.mask[corner_1[1]:corner_2[1], corner_1[0]:corner_2[0]] = 1

            self.mask_img.set_array(
                self.mask
            )

            self.draw()

    def set_range(self, axes):
        """
        Sets range of a specific axes.

        Parameters
        ----------
        axes : Axes
        """
        img = axes.get_images()[0]
        img.set_clim(axes.core_cdg.range)
        for txt, c in zip(self.view.text, self.view.core_list):
            # txt.set_text('rng = {:.4f}'.format(c.range[1]))
            self.view.print('rng = {:.4f}'.format(c.range[1]))

    def button_press(self, event):
        """
        Handles keyboard pressing events

        Parameters
        ----------
        event : Event
        """
        key_press_handler(event, self, self.toolbar)

        if event.key == '9':
            # jumps forward by 100 frames
            self.next_frame(100)
        elif event.key == '7':
            # jumps backward by 100 frames
            self.next_frame(-100)
        elif event.key == '6':
            # jumps forward by 10 frames
            self.next_frame(10)
        elif event.key == '4':
            # jumps backward by 10 frames
            self.next_frame(-10)
        elif event.key == '3':
            # jumps forward by 1 frame
            self.next_frame(1)
        elif event.key == '1':
            # jumps backward by 1 frame
            self.next_frame(-1)
        elif event.key == 'f':
            # turns on/of filters or threshold
            self.main_window.filters_checkbox.click()
            self.main_window.filter_threshold_checkbox.click()

        if event.canvas.figure is self.view.fig and event.inaxes is not None:
            # if event occurs in active axes it will affect only the active axes
            core_list = [event.inaxes.core_cdg]
            axes_list = [event.inaxes]

            if event.key == 'a':
                self.save_frame(event.inaxes)
            elif event.key == 'd':
                self.view.core_list[0].defects_removal()

        else:
            core_list = self.view.core_list
            axes_list = self.view.axes

        for axes, core in zip(axes_list, core_list):

            if event.key == '5':
                # decrease of the contrast
                core.range = [i * 1.2 for i in core.range]
                # print('core: {}, range: {}'.format(core.file, core.range))
                self.set_range(axes)

            elif event.key == '8':
                # increase of the contrast
                core.range = [i / 1.2 for i in core.range]
                # print('core: {}, range: {}'.format(core.file, core.range))
                self.set_range(axes)

            # the following elifs switch view to specific image types
            elif event.key == 'ctrl+1':
                self.view.change_type_labels(axes, 'raw')
                self.set_range(axes)
                self.next_frame(0)

            elif event.key == 'ctrl+2':
                self.view.change_type_labels(axes, 'int')
                self.set_range(axes)
                self.next_frame(0)

            elif event.key == 'ctrl+3':
                self.view.change_type_labels(axes, 'diff')
                self.set_range(axes)
                self.next_frame(0)

            elif event.key == 'ctrl+5':
                self.view.change_type_labels(axes, 'diff')
                self.set_range(axes)
                self.next_frame(0)
                self.main_window.filters_checkbox.click()

            elif event.key == 'ctrl+6':
                self.view.change_type_labels(axes, 'corr')
                self.set_range(axes)
                self.next_frame(0)
                self.main_window.filters_checkbox.click()

            elif event.key == 'alt+1':
                self.view.change_type_labels(axes, 'four_r')
                self.set_range(axes)
                self.next_frame(0)

            elif event.key == 'alt+2':
                self.view.change_type_labels(axes, 'four_i')
                self.set_range(axes)
                self.next_frame(0)

            elif event.key == 'alt+3':
                self.view.change_type_labels(axes, 'four_d')
                self.set_range(axes)
                self.next_frame(0)

            elif event.key == 'alt+4':
                self.view.change_type_labels(axes, 'mask')
                self.set_range(axes)
                self.next_frame(0)

            elif event.key == 'alt+5':
                self.view.change_type_labels(axes, 'mask_defects')
                self.set_range(axes)
                self.next_frame(0)

            elif event.key == 'alt+6':
                self.view.change_type_labels(axes, 'mask_spots')
                self.set_range(axes)
                self.next_frame(0)

            elif event.key == 'ctrl+4':
                self.view.change_type_labels(axes, 'corr')
                self.set_range(axes)
                self.next_frame(0)

            elif event.key == 'i':
                # takes the current frame as reference for the integral image
                core.ref_frame = self.view.f
                self.next_frame(0)

        self.draw()


class View(object):
    """
    View function drawing and handling the plots.
    """

    def __init__(self, main_window):
        self.main_window = main_window

        self.core_list = []
        self._f = 0
        self.orientation = True
        self.length = 0
        self.locations = []

        self.fig_info = None
        self.axes_info = None
        self.fig = None
        self.axes = None
        self.text = []
        self.chosen_plot_indices = None
        self.axes_plot_list = None

        self.idea3d = None

        self.img_shown = []
        self.canvas_img = None
        self.canvas_plot = None

        self.plots = [
            {
                'key': 'spr_signal',
                'title': 'spr signal',
                'xlabel': 'Frame',
                'ylabel': 'R [a.u.]'
            },
            {
                'key': 'intensity_raw',
                'title': 'Raw intensity per px',
                'xlabel': 'Frame',
                'ylabel': 'I/area [a.u./px]'
            },
            {
                'key': 'histogram',
                'title': 'Histogram',
                'xlabel': 'Value',
                'ylabel': 'Count'
            },
            {
                'key': 'nps_pos',
                'title': 'Counts of NPs',
                'xlabel': 'Frame',
                'ylabel': 'Count'
            }
        ]

    def add_core(self, core):
        """
        Adds a core to the view.

        Parameters
        ----------
        core : Core
        """
        self.core_list.append(core)
        if self.length > len(core) or self.length == 0:
            self.length = len(core)

    def next_frame(self, df):
        """
        Jumps in time by a number of frames. It refreshes the image in the view, title,
        draws circles on the positions of particlesU

        Parameters
        ----------
        df : int
            number of frames to jump forward in time
        """
        self.f = df
        for location in self.locations:
            y = location.get_y()
            location.xy = [self.f, y]

        self.fig.suptitle(self.frame_info())

        for i, core in enumerate(self.core_list):
            self.img_shown[i].set_array(core.frame(self.f))

            if self.chosen_plot_indices is not None:
                if 2 in self.chosen_plot_indices:
                    axes = self.axes_plot_list[self.chosen_plot_indices.index(2)]

                    axes.cla()
                    axes.set_title(self.plots[2]['title'])
                    axes.set_xlabel(self.plots[2]['xlabel'])
                    axes.set_ylabel(self.plots[2]['ylabel'])
                    for j, core in enumerate(self.core_list):
                        values, counts = core.histogram()
                        axes.bar(
                            values,
                            counts,
                            width=values[1] - values[0],
                            color=COLORS[j],
                            alpha=0.5,
                            label='Channel {}.'.format(j)
                        )

            if core.show_nps:
                positions, colors = core.frame_np(self.f)

                [p.remove() for p in reversed(self.axes[i].patches)]

                for (p, c) in zip(reversed(positions), reversed(colors)):
                    circle = mpatches.Circle(
                        p,
                        5,
                        color=c,
                        fill=False,
                        alpha=0.7,
                        lw=2)
                    self.axes[i].add_patch(circle)

        self.canvas_img.draw()
        if self.canvas_plot is not None:
            self.canvas_plot.draw()

        self.main_window.RefreshNPInfo()

    @property
    def f(self):
        """
        Returns the index of the current frame

        Returns
        -------
        int
            Index of the current frame
        """
        return self._f

    @f.setter
    def f(self, df):
        """
        Increases the value of the current frame by df.

        Parameters
        ----------
        df : int
            number of rames to jump in time forward
        """
        self._f = (self._f + df) % self.length

    def frame_info(self):
        """
        Returns the string to be displayed as a title of the plot containing information about the time of current frame

        Returns
        -------
        str
            string to be displayed as a title of the plot containing information about the time of current frame
        """
        return '{}/{} |  t = {:.1f} s | dt = {:.2f} s | Global time = {:.1f} min'.format(
            self.f,
            self.length,
            self.core_list[0]._time_info[self.f, 0],
            self.core_list[0]._time_info[self.f, 1],
            self.core_list[0]._time_info[self.f, 0] / 60 + self.core_list[0].zero_time
        )

    def change_type_labels(self, axes, view_type):
        """
        Changes the labels of the plots according to a selected image type.

        Parameters
        ----------
        axes : Axes
        view_type : str
            type of the view such as 'diff', 'ommit', ... Indicates the mask the method should work with.

        Returns
        -------

        """
        if axes is not None:
            axes.core_cdg.type = view_type

            if self.orientation:
                axes.set_ylabel('Channel {}. | {}'.format(axes.core_cdg.file[-1:], axes.core_cdg.type))
            else:
                axes.set_xlabel('Channel {}. | {}'.format(axes.core_cdg.file[-1:], axes.core_cdg.type))
        else:
            for core, axes in zip(self.core_list, self.axes):
                core.type = view_type

                if self.orientation:
                    axes.set_ylabel('Channel {}. | {}'.format(axes.core_cdg.file[-1:], axes.core_cdg.type))
                else:
                    axes.set_xlabel('Channel {}. | {}'.format(axes.core_cdg.file[-1:], axes.core_cdg.type))
                    axes.set_xlabel('Channel {}. | {}'.format(axes.core_cdg.file[-1:], axes.core_cdg.type))

    def set_range(self):
        """
        Sets the range, of the image

        """
        for axes in self.axes:
            img = axes.get_images()[0]
            img.set_clim(axes.core_cdg.range)
            for txt, c in zip(self.text, self.core_list):
                txt.set_text('rng = {:.4f}'.format(c.range[1]))

    def show_img(self):
        """
        Creates the plot with images.

        Returns
        -------
        Canvas
        """

        if len(self.core_list) == 1:
            self.fig, axes = plt.subplots()
            self.fig.patch.set_edgecolor('white')

            self.axes = [axes]

        else:
            if self.orientation:
                self.fig, self.axes = plt.subplots(ncols=len(self.core_list), nrows=1)
            else:
                self.fig, self.axes = plt.subplots(nrows=len(self.core_list), ncols=1)

            self.fig.patch.set_facecolor('white')

        self.fig.suptitle(self.frame_info())

        for i, core in enumerate(self.core_list):
            self.img_shown.append(
                self.axes[i].imshow(
                    core.frame(self.f),
                    cmap='gray',
                    zorder=0,
                    vmin=core.range[0],
                    vmax=core.range[1]
                )
            )
            self.axes[i].core_cdg = core
            self.axes[i].toggle_selector = None

            fontprops = fm.FontProperties(size=20)
            show_scalebar = AnchoredSizeBar(self.axes[i].transData,
                                            34, '100 $\mu m$', 'lower right',
                                            pad=0.1,
                                            color='black',
                                            frameon=False,
                                            size_vertical=1,
                                            fontproperties=fontprops)
            self.axes[i].add_artist(show_scalebar)

            axis_font = {'size': '14'}

            if self.orientation:
                self.axes[i].set_ylabel('Channel {}. | {}'.format(core.file[-1:], core.type), **axis_font)
            else:
                self.axes[i].set_xlabel('Channel {}. | {}'.format(core.file[-1:], core.type), **axis_font)

            for s in SIDES:
                self.axes[i].spines[s].set_color(COLORS[i])
                self.axes[i].spines[s].set_linewidth(2)

        self.canvas_img = Canvas(self)

        return self.canvas_img

    def show_plots(self, chosen_plots):
        """
        Creates the plot with figures.

        Returns
        -------
        Canvas
        """

        def add_time_bar(ax):
            """
            Draws a bar to a figure to a position based on the current frame.

            Parameters
            ----------
            ax : Axes
            """
            rectangle_height = np.abs(
                ax.get_ylim()[1] -
                ax.get_ylim()[0]
            )
            location = mpatches.Rectangle(
                (self.f, ax.get_ylim()[0]),
                1,
                rectangle_height,
                color=gray
            )
            self.locations.append(location)
            ax.add_patch(location)

        # if np_container contains particles, it plots the figure of np counts
        if self.core_list[0].np_container != []:
            chosen_plots[3] = True

        self.chosen_plot_indices = [i for i in range(len(chosen_plots)) if chosen_plots[i]]
        number_of_plots = len(self.chosen_plot_indices)

        if number_of_plots == 1:
            self.fig_info, self.axes_info = plt.subplots(figsize=(10, 3))
            self.axes_plot_list = [self.axes_info]
        elif number_of_plots == 2:
            self.fig_info, self.axes_info = plt.subplots(2, 1, figsize=(10, 3))
            self.axes_plot_list = self.axes_info[:]
        elif number_of_plots == 3:
            self.fig_info, self.axes_info = plt.subplots(3, 1, figsize=(10, 3))
            self.axes_plot_list = self.axes_info[:]
        elif number_of_plots == 4:
            self.fig_info, self.axes_info = plt.subplots(2, 2, figsize=(10, 3))
            self.axes_plot_list = list(self.axes_info[0, :]) + list(self.axes_info[1, :])

        self.fig_info.suptitle('info')
        self.fig_info.patch.set_facecolor('white')

        for k, axes in enumerate(self.axes_plot_list):
            i = self.chosen_plot_indices[k]

            axes.set_title(self.plots[i]['title'])
            axes.set_xlabel(self.plots[i]['xlabel'])
            axes.set_ylabel(self.plots[i]['ylabel'])
            axes_diff = axes.twinx()

            for j, core in enumerate(self.core_list):
                if self.plots[i]['key'] == 'spr_signal':
                    if core.graphs['spr_signal'] is not None:
                        axes.plot(
                            core.graphs['spr_signal'] - core.graphs['spr_signal'][0] + 1,
                            linewidth=1,
                            color=COLORS[j],
                            alpha=0.5,
                            label='Channel {}.'.format(j)
                        )
                        add_time_bar(axes)

                elif self.plots[i]['key'] == 'histogram':
                    values, counts = core.histogram()
                    axes.bar(
                        values,
                        counts,
                        color=COLORS[j],
                        alpha=0.5,
                        label='Channel {}.'.format(j)
                    )

                elif self.plots[i]['key'] == 'nps_pos':
                    if not core.show_nps:
                        continue

                    nps_add_pos = np.array([sum(core.graphs['nps_pos'][:i]) for i in range(len(core))])
                    # nps_add_neg = np.array([-1 * sum(core.graphs['nps_neg'][:i]) for i in range(len(core))])

                    if len(core) > 3 * 50:
                        width = len(core) // 50
                        frames = np.arange(0, 50) * width
                        nps_diff_pos = [np.sum(core.graphs['nps_pos'][i * width:(i + 1) * width]) for i
                                        in range(50)]
                    else:
                        width = 1
                        frames = np.arange(0, len(core))
                        nps_diff_pos = core.graphs['nps_pos']

                    axes_diff.bar(
                        frames,
                        nps_diff_pos,
                        width=width * 0.8,
                        color=COLORS[j],
                        alpha=0.5,
                        label='Channel {}.'.format(j)
                    )

                    axes.plot(
                        nps_add_pos,
                        linewidth=2,
                        color=COLORS[j],
                        alpha=0.5,
                        label='Channel {}.'.format(j)
                    )

                    if 'nps_pos_org' in core.graphs.keys():
                        nps_add_pos_org = np.array([sum(core.graphs['nps_pos_org'][:i]) for i in range(len(core))])
                        axes.plot(
                            nps_add_pos_org,
                            linewidth=2,
                            color=COLORS[j],
                            alpha=0.5,
                            ls='--',
                            label='Channel {}.'.format(j)
                        )

                        nps_add_pos_exc = np.array(
                            [sum((core.graphs['nps_pos_org'] - core.graphs['nps_pos'])[:i]) for i in range(len(core))])
                        axes.plot(
                            nps_add_pos_exc,
                            linewidth=2,
                            color=COLORS[j],
                            alpha=0.5,
                            ls='dashdot',
                            label='Channel {}.'.format(j)
                        )

                    if core._data_corr_std is not None:
                        corr_std = []
                        avg = np.average(core._data_corr_std[core.k * 3:])
                        for cs in core._data_corr_std[core.k * 3:]:
                            if cs / avg > 1:
                                corr_std.append((cs / avg) ** core.threshold_adaptive)
                            else:
                                corr_std.append(1)

                        axes_threshold = axes.twinx()
                        axes_threshold.set_yticks([])

                        axes_threshold.plot(
                            np.arange(core.k * 3, len(core)),
                            corr_std,
                            linewidth=2,
                            ls='dotted',
                            color=COLORS[j],
                            alpha=0.5,
                            label='Channel {}.'.format(j)
                        )

                    add_time_bar(axes)
                else:
                    axes.plot(
                        core.graphs[self.plots[i]['key']],
                        linewidth=1,
                        color=COLORS[j],
                        alpha=0.5,
                        label='Channel {}.'.format(j)
                    )

                    add_time_bar(axes)

        self.canvas_plot = Canvas(self, False)

        return self.canvas_plot
