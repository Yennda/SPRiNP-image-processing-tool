"""
Core module contains the backend of the application. It contains dat and performs operations on this data.
"""

import os
import time
import copy
import numpy as np
import scipy.signal
from scipy import ndimage
from scipy.ndimage import gaussian_filter

from sprinpim.global_var import *
import sprinpim.tools as tl


class Core(object):
    """
    Class containing data and performing computations for one channel. It generates images for the view.

        Attributes
        ----------
        folder : str
            Path to the folder with the data files, such as 'D:/SPRUP_data_Jenda_D/24-05-23-DG657B2-5-9/'
        file : str
            Name of the file without the file extension
        k : int
            Number of frames being averaged. Used in calculation of the integral and differential image.
        type : str
            Tag of the image format used in the view. The values can be:
            raw, diff, mask, mask_defects, mask_spots, int, corr, four_r, four_i, four_d
        apply_filters : bool
            True - filters are applied, False - filters are NOT applied
        filters_container : dict
            Dictionary containing Callables of filter functions. The keys provide a short description and
            the alphabetical order of the keys is the order of applying the filters.
            Therefore, the name can be something like 'a_wiener'.
        threshold : bool
            True - the threshold is applied on the image, False - threshold is not applied
        threshold_value : float
            The value of the threshold. Values exceeding the threshold are set to 1, values bellow are set to 0
        threshold_adaptive : bool
            If True, adaptive threshold is applied. The threshold value is than bound with
            the standard deviation of the signal. Use carrefully, or preferably do not use.
        normalized_intensity_diff : bool
            normalization of the differential image to the intensity of the raw image. Since it was implemented,
            it is used automatically. It is not used with the old data, when loading their exported parameters.
        np_container : list
            List containing all the detected particles as Particle objects.
        nps_in_frame : list
            Contains number of lists corresponding with the number of frames.
            Each list contains ids of particles present in that frame
        show_nps : bool
            True - show particles in the plot, False - do Not show them.
        graphs : dict
            Contating values of signals used for plotting of graphs, such as spr signal, intensity, ...
        spr_time :  np.array
            Array of times of frames in seconds.
        zero_time : float
            the global time, when the image data acquisition began. In minutes.
        reference : np.array
            frame used as a reference for integral image
        idea3d : np. array
            sequence of frames containing the selected pattern for the correlation.
        autocorrelation_max : float
            maximum of the autocorrelation function of the selected pattern for the correlation.
        ref_frame : int
            index of the frame that is used as a reference for the integral image
        """

    def __init__(self, folder, file):
        """

        Parameters
        ----------
        folder : str
            Path to the folder with the data files, such as 'D:/SPRUP_data_Jenda_D/24-05-23-DG657B2-5-9/'
        file : str
            Name of the file without the file extension
        k : int
            Number of frames being averaged. Used in calculation of the integral and differential image.
        type : str
            Tag of the image format used in the view. The values can be:
            raw, diff, mask, mask_defects, mask_spots, int, corr, four_r, four_i, four_d
        apply_filters : bool
            True - filters are applied, False - filters are NOT applied
        filters_container : dict
            Dictionary containing Callables of filter functions. The keys provide a short description and
            the alphabetical order of the keys is the order of applying the filters.
            Therefore, the name can be something like 'a_wiener'.
        threshold : bool
            True - the threshold is applied on the image, False - threshold is not applied
        threshold_value : float
            The value of the threshold. Values exceeding the threshold are set to 1, values bellow are set to 0
        threshold_adaptive : bool
            If True, adaptive threshold is applied. The threshold value is than bound with
            the standard deviation of the signal. Use carrefully, or preferably do not use.
        normalized_intensity_diff : bool
            normalization of the differential image to the intensity of the raw image. Since it was implemented,
            it is used automatically. It is not used with the old data, when loading their exported parameters.
        np_container : list
            List containing all the detected particles as Particle objects.
        nps_in_frame : list
            Contains number of lists corresponding with the number of frames.
            Each list contains ids of particles present in that frame
        show_nps : bool
            True - show particles in the plot, False - do Not show them.
        graphs : dict
            Contating values of signals used for plotting of graphs, such as spr signal, intensity, ...
        spr_time :  np.array
            Array of times of frames in seconds.
        zero_time : float
            the global time, when the image data acquisition began. In minutes.
        reference : np.array
            frame used as a reference for integral image
        idea3d : np. array
            sequence of frames containing the selected pattern for the correlation.
        autocorrelation_max : float
            maximum of the autocorrelation function of the selected pattern for the correlation.
        ref_frame : int
            index of the frame that is used as a reference for the integral image
        _show: bool
             if True the string will be printed on the screen
        """
        # path to the file
        self.folder = folder
        self.file = file

        self._data_raw = None
        self._data_mask = None
        self._data_corr = None
        self._data_diff_std = None
        self._data_corr_std = None
        self._data_bg = None

        self._mask_fourier = None
        self._mask_ommit = None
        self._mask_defects = None
        self._mask_spots = None
        self._mask_nps_regions = None
        self.excluded_nps_area = 0

        self._time_info = None
        self._ref_frame = 0
        self._range = {
            'diff': INIT_RANGE,
            'raw': [0, 1],
            'mask': [0, 1.1],
            'defects': [0, 1.1],
            'spots': [0, 1],
            'int': INIT_RANGE,
            'corr': INIT_CORR,
            'four_r': INIT_FOUR,
            'four_d': INIT_FOUR,
            'four_i': INIT_FOUR
        }
        self._video_stats = None
        self._show = True

        self.k = 1
        self._downsample_k = 1
        self.type = 'diff'
        self._f = int()
        # self.fourier_level = 30
        self.apply_filters = True
        self.filters_container = dict()

        self.threshold = False
        self.threshold_value = 0
        self.threshold_adaptive = False
        self.normalized_intensity_diff = True

        # np_counting
        # self.stack_frames = []
        # self.dist = 4
        self.np_container = []
        self.nps_in_frame = []
        self.show_nps = False

        self.graphs = dict()
        self.spr_time = None
        self.zero_time = None
        self.reference = None

        self.idea3d = None
        self.autocorrelation_max = None

        # methods for loading the data
        self._load_data()
        self.load_idea()
        self.ref_frame = 10

    def _load_data(self):
        """
        Loads the dimensions of the image data, raw image data and spr data from files and saves it in class attributes.
        """
        self._video_stats = self._load_stats()
        self._data_raw = self._load_video()
        self.spr_time, self.graphs['spr_signal'] = self._load_spr()
        self._synchronize()

    def crop(self):
        """
        Crops the raw data according to limits specified in global_var.py
        """

        if self._data_raw.shape[0] < self._data_raw.shape[1]:
            self._data_raw = self._data_raw[SMIN: SMAX, LMIN: LMAX, :]
        else:
            self._data_raw = self._data_raw[LMIN: LMAX, SMIN: SMAX, :]

        self.print('intensity: {}'.format(np.average(np.sum(self._data_raw, axis=(0, 1)))))
        self.print('average px: {}'.format(np.average(self._data_raw)))
        self.print('average px x area: {}'.format(np.average(self._data_raw) * self.area))

    def _load_stats(self):
        """
        Load dimensions of the image data from the .tsv file included with the image data .bin file

        Returns
        -------
        tuple
            A tuple of ints including
                duration of the image sequence in numbers of frames
                width of the image
                length of the image
        """
        suffix = '.tsv'
        with open(self.folder + self.file + suffix, mode='r') as fid:
            file_content = fid.readlines()

        self._time_info = tl.frame_times(file_content)
        stats = file_content[1].split()
        video_length = len(file_content) - 1
        video_width = int(stats[1])
        video_height = int(stats[2])

        return video_width, video_height, video_length

    def _load_video(self):
        """
        Loads the binary data from the file and reshapes it according to dimensions loaded from the .tsv file into the
        form of sequence of images of the dimensions specified by self.__video_stats

        Returns
        -------
        np.ndarray
            sequence of images of the dimensions [height, width, length]
        """
        if FOLDER_SAVED in self.folder:
            self.print(self.folder)
            video = np.load(self.folder + self.file + '.npy')
            self.folder = self.folder.replace(FOLDER_SAVED, '')
            self.print(self.folder)

            return video

        with open(self.folder + self.file + '.bin', mode='rb') as fid:
            video = np.fromfile(fid, dtype=np.float64)
            fid.close()

        video = np.reshape(video, (self._video_stats[0],
                                   self._video_stats[1],
                                   self._video_stats[2]), order='F')

        return np.swapaxes(video, 0, 1)

    def _load_spr(self):
        """
        Loads spr data from the file with the same name structure as the raw data file starting with the keyword 'spr'

        Returns
        -------
        tuple
            A tuple of a two np.arrays of time and signal values
        """
        try:
            with open(self.folder + self.file.replace(NAME_RAW, NAME_LOCAL_SPR) + '.tsv', 'r') as spr:
                contents = spr.readlines()
            time = []
            signal = []

            for line in contents[:]:
                line_split = line.split('\t')
                time.append(float(line_split[0]))
                signal.append(float(line_split[1]))

            return np.array(time), np.array(signal)
        except FileNotFoundError:
            self.print('SPR file not found. Ploting of SPR is disabled. ')
            return self._time_info[:, 0], None

    def downsample(self, k):
        """
        Averages every k frames into one. It processes all the sequential data in the class.

        Parameters
        ----------
        k : int
            number of averaged frames
        """
        if k == 0:
            return

        data_raw = []
        time_info = []
        for f in range(0, len(self), k):
            data_raw.append(
                np.average(self._data_raw[:, :, f: f + k], axis=2))  # also median can be used instead of average
            time_info.append(np.average(self._time_info[f: f + k, :], axis=0))

        if self.spr_time is not None:
            spr_time = []
            for f in range(0, len(self), k):
                spr_time.append(np.average(self.spr_time[f: f + k]))
            self.spr_time = np.array(spr_time)

        for key in self.graphs:
            if self.graphs[key] is not None:
                signal = []
                for f in range(0, len(self), k):
                    signal.append(np.average(self.graphs[key][f: f + k]))
                self.graphs[key] = np.array(signal)

        self._data_raw = np.array(data_raw).swapaxes(0, 2).swapaxes(0, 1)
        self._time_info = np.array(time_info)
        self._time_info[:, 1] *= k
        self._downsample_k = k

    def _synchronize(self):
        """
        loads the file NAME_GLOBAL_SPR if present and finds the beginning time of the processed data within the whole
        measurement which is represented by the  NAME_GLOBAL_SPR file.
        """
        for name_global_spr in [NAME_GLOBAL_SPR, 'spr_integral']:  # spr_integral is an old name of the NAME_GLOBAL_SPR
            try:
                with open(self.folder + name_global_spr + self.file[-2:] + '.tsv', 'r') as spr:
                    contents = spr.readlines()

                    # converts the file into the signal
                    self.zero_time = 0
                    gtime = []
                    signal = []

                    for line in contents[:-1]:
                        line_split = line.split('\t')
                        gtime.append(float(line_split[0]))
                        signal.append(np.round(float(line_split[1]), 7))

                    avg = 10

                    for j in range(avg):
                        beginning = [
                            np.round(np.average(self.graphs['spr_signal'][avg + j: j + 2 * avg]), 7),
                            np.round(np.average(self.graphs['spr_signal'][j + 2 * avg: j + 3 * avg]), 7)
                        ]
                        # iterates through the global signal and if two consecutive values equal, the zero_time is found
                        for i in range(len(signal)):
                            if signal[i:i + 2] == beginning:
                                self.zero_time = gtime[i]
                                return

            except FileNotFoundError:
                self.zero_time = 0

                # raise Exception('Could not match global and local SPR signals.')

    def __len__(self):
        """
        Length of the raw image data sequence

        Returns
        -------
        int
            length of the sequence
        """
        return self._data_raw.shape[2]

    @property
    def shape(self):
        """
        Returns the shape of the raw image data sequence

        Returns
        -------
        tuple
            shape of the raw image data sequence
        """
        return self._data_raw.shape

    @property
    def area(self):
        """
        Returns the area of the image in pixels

        Returns
        -------
        float
            area of the image in pixels
        """
        return self._data_raw.shape[0] * self._data_raw.shape[1]

    @property
    def shape_img(self):
        """
        Returns the shape of the image

        Returns
        -------
        tuple
            shape of the image
        """
        return self._data_raw.shape[:2]

    @property
    def ref_frame(self):
        """
        Index of the frame used for the referencing of the integral image

        Returns
        -------
        int
            Index of the frame used for the referencing of the integral image
        """
        return self._ref_frame

    @ref_frame.setter
    def ref_frame(self, f):
        """
        Sets the reference frame index for the integral image

        Parameters
        ----------
        f : int
            index of the reference frame
        """
        if f > self.k:
            self._ref_frame = f // self.k * self.k
        else:
            self._ref_frame = self.k

        self.reference = np.sum(
            self._data_raw[:, :, self.ref_frame - self.k: self.ref_frame],
            axis=2
        ) / self.k

    @property
    def active_area(self):
        """
        Returns the active area used for the detection of particles in pixels

        Returns
        -------
        float
            active area sin pixels
        """
        if self._mask_ommit is not None:
            return -np.sum(self._mask_ommit * 1 - 1) - self.excluded_nps_area
        else:
            return self.area - self.excluded_nps_area

    @property
    def range(self):
        """
        Range of the min and max value displayed in the current view
        val1 black, val2 white

        Returns
        -------
        list
            Range of the min and max value displayed in the current view
            val1 black, val2 white
        """
        return self._range[self.type]

    @range.setter
    def range(self, r):
        """
        Sets  the range of the min and max value displayed in the current view
        val1 black, val2 white

        Parameters
        ----------
        r : list
            list of the lower and upper limits of the displayed interval
        """
        self._range[self.type] = r

    def print(self, string):
        """
        Prints a string with the name and number of the source core

        Parameters
        ----------
        string : str
            string to be printed
        """
        if self._show:
            print('core {}: {}'.format(self.file[-1], string))

    def transpose(self):
        """
        Transposes the image of the raw data. Use only after the loading of the raw data.
        """
        self._data_raw = np.swapaxes(self._data_raw, 0, 1)

    def intensity(self, f):
        """
        Returns the intensity of the raw data frame specified by its index f

        Parameters
        ----------
        f : int
            Index of the frame

        Returns
        -------
        float
            Intensity of the frame
        """
        type_buffer = self.type
        self.type = 'raw'
        intensity = np.sum(self.frame(f))
        self.type = type_buffer
        return intensity

    def export_data(self, start, stop, name=None):
        """
        Exports the sequence from the view as a numpy array with a specified first and last frame

        Parameters
        ----------
        start : int
            first frame of the sequence
        stop : int
            last frame of the sequence
        name : str
            name of the exported file
        """
        if not os.path.isdir(self.folder + FOLDER_SAVED):
            os.mkdir(self.folder + FOLDER_SAVED)

        if name == None:
            name = self.file

        file_name = self.folder + FOLDER_SAVED + '/' + name

        data = np.zeros(self.shape)
        for f in range(start, stop):
            data[:, :, f] = self.frame(f)

        if tl.before_save_file(file_name) or name == self.file:
            np.save(file_name + '.npy', data)

            self.print('Data exported')

        else:
            self.print('Could not export the data')

    def export_csv(self, name=None, adsorption=True, folder=None):
        """
        Exports the numbers of detected nanoparticles in frames as a .csv file

        Parameters
        ----------
        name : str
            name of the exported file
        adsorption : bool
            True positive values, False negative values will be used
        """
        if folder == None:
            folder = FOLDER_SAVED

        if not os.path.isdir(self.folder + folder):
            os.mkdir(self.folder + folder)

        if name == None:
            name = self.file

        if adsorption:
            posneg = 1
        else:
            posneg = -1

        file_name = self.folder + folder + '/' + name

        corr_std = [0 for i in range(self.k * 3)]
        if self._data_corr_std is None:
            self._data_corr_std = [1 for i in range(len(self))]
        avg = np.average(self._data_corr_std[self.k * 3:])
        for cs in self._data_corr_std[self.k * 3:]:
            if cs / avg > 1:
                corr_std.append((cs / avg) ** self.threshold_adaptive)
            else:
                corr_std.append(1)

        with open(file_name + '.csv', mode='w') as f:
            nps_add = [sum(self.graphs['nps_pos'][:i]) for i in range(len(self))]

            if self.spr_time is None:
                itime = self._time_info[:, 0]
            else:
                itime = self.spr_time

            for i in range(len(self)):
                f.write('{}, {}, {}, {}, {}, {}, {}, {}, {}, {}\n'.format(
                    i,
                    itime[i],
                    itime[i] + self.zero_time,
                    posneg * self.graphs['nps_pos'][i],
                    posneg * nps_add[i],
                    posneg * self.graphs['nps_pos'][i] / self.active_area / PX ** 2,
                    posneg * nps_add[i] / self.active_area / PX ** 2,
                    corr_std[i],
                    self.active_area,
                    self.active_area * PX ** 2
                ))

        with open(file_name + '_log.txt', mode='w') as f:
            f.write(
                '0 frame, 1 time [s], 2 global time [min], 3 NPs adsorbed in frame, ' +
                '4 sum of adsorbed NPs, 5 NPs adsorbed in frame [/mm2], 6 sum of adsorbed NPs [/mm2], ' +
                '7 threshold, 8 area [px], 9 area [mm2]'
            )

        self.print('Data exported')

    def export_np_csv(self, name=None, folder=None):
        """
        Exports the positions, first frame and duration of the occurrence
        for all the detected particles in the .csv file

        Parameters
        ----------
        name : str
            name of the exported file
        """
        if folder == None:
            folder = FOLDER_SAVED

        if not os.path.isdir(self.folder + folder):
            os.mkdir(self.folder + folder)

        if name == None:
            name = self.file

        file_name = self.folder + folder + '/nps_' + name

        with open(file_name + '.csv', mode='w') as f:
            for npp in self.np_container:
                if npp.color == green:
                    f.write(
                        '{}, {}, {}, {}\n'.format(
                            npp.positions[0][0],
                            npp.positions[0][1],
                            npp.first_frame * self._downsample_k,
                            len(npp.positions)
                        ))

        with open(file_name + '_log.txt', mode='w') as f:
            f.write('x, y, first_frame, duration [frames]')

            self.print('Data exported')

    def nps_filtering(self):
        """
        Imports nanoparticles from the .csv file containing positions, first frame and duration of the occurrence

        Parameters
        ----------
        name : str
            name of the imported file
        filtering : bool
            if True, applies filtering on the particles
        """
        # if name is None:
        #     name = self.file
        #
        # file_name = self.folder + FOLDER_SAVED + '/nps_' + name
        # try:
        #     with open(file_name + '.csv', 'r') as csv:
        #         contents = csv.readlines()
        #
        #     self.np_container = []
        #     self.nps_in_frame = [[] for i in range(len(self))]
        #     self.graphs['nps_pos'] = np.array([0] * len(self))
        #     self._data_mask = np.zeros(self.shape)
        #
        #     for i, line in enumerate(contents):
        #         line_split = line.split(', ')
        #
        #         first_frame = int(np.round(int(line_split[2]) / self._downsample_k))
        #         duration = int(np.round(int(line_split[3])))
        #         positions = [np.array([float(line_split[0]), float(line_split[1])])] * duration
        #         try:
        #             self._data_mask[int(positions[0][0]), int(positions[0][1]), first_frame:] += 1
        #         except IndexError:
        #             print('Creation of mask with NP positions failed.')
        #
        #         nnp = Particle(
        #             i,
        #             first_frame,
        #             positions,
        #             positive=True
        #         )
        #         nnp.color = green
        #
        #         self.graphs['nps_pos'][first_frame] += 1
        #
        #         for j in range(duration):
        #             if first_frame + j < len(self):
        #                 self.nps_in_frame[first_frame + j].append(i)
        #
        #         self.np_container.append(nnp)
        #
        #     self.show_nps = True
        #     self.print('NPs succesfully imported.')
        #
        #     mask = self._data_mask[:, :, -1]
        #     mask[mask > 0] = 1
        #     self.print('Area occuppied by NPs: {}'.format(np.sum(mask)))
        #
        # except FileNotFoundError:
        #     self.print('"{}"  not found. Diseable ploting of SPR. '.format(file_name))
        #     return None, None
        #
        # if self._data_mask is not None:
        #     self._data_mask / np.max(self._data_mask)
        #     self._range['mask'] = [0, np.max(self._data_mask)]

        # Filtering excludes particles that occur in the signal multiple times around the same spots. Such behaviour
        # indicates, that the particle is bound weakly (contrary to specifically bound particles), thus contributes to
        # noise and not to the signal

        time0 = time.time()

        nps_same = set()
        self._mask_spots = np.zeros((self.shape[0], self.shape[1], self.shape[2], 3), np.uint8)

        positions = np.array([npp.positions[0] for npp in self.np_container])
        inds = np.argsort(positions[:, 0])

        np_container_filtering = [self.np_container[i] for i in inds]

        positions = positions[inds, :]
        spot_list = dict()

        # iteration over all particles and gathering them into spots, if their distance is equal or lower than 1
        for i, npp in enumerate(np_container_filtering):
            print('\r\t{}/ {}'.format(i, len(positions)), end='')
            for j, npq in enumerate(np_container_filtering[i + 1:]):
                if npq.positions[0][0] > npp.positions[0][0] + 2:
                    continue
                dist = np.linalg.norm(npp.positions[0] - npq.positions[0])
                if dist <= 1:
                    if npp.spot is None:
                        npp.spot = npp.p_id
                        npq.spot = npp.p_id
                        spot_list[npp.p_id] = set([npp.p_id, npq.p_id])
                    else:
                        if npq.spot is not None:
                            if npp.spot != npq.spot:
                                key_spot_to_del = npq.spot
                                for np_id in spot_list[npq.spot]:
                                    self.np_container[np_id].spot = npp.spot

                                spot_list[npp.spot] = spot_list[npp.spot].union(spot_list[key_spot_to_del])
                                spot_list.pop(key_spot_to_del)
                        else:
                            npq.spot = npp.spot
                            spot_list[npp.spot].add(npq.p_id)

                    nps_same.add(j + i + 1)
                    nps_same.add(i)

        spot_weak = []
        event_count_list = []
        count_non_specific = 0

        for s_id, s in spot_list.items():
            color = tl.random_color_int()
            first_frames = []
            for i in s:
                npp = self.np_container[i]
                self._mask_spots[
                    int(npp.positions[0][0]),
                    int(npp.positions[0][1]),
                    npp.first_frame:,
                    :
                ] = [color] * (len(self) - npp.first_frame)
                first_frames.append(npp.first_frame)

            event_count = len(s)

            # if the identified spot of multiple detected particles contains more than 4 particles,
            # they are excluded from the counting
            if event_count > 4:
                spot_weak.append(s_id)
                count_non_specific += len(s)
                event_count_list.append(event_count)

        print('\n')

        self.graphs['nps_pos_org'] = copy.copy(self.graphs['nps_pos'])

        mask = np.zeros(self.shape_img)
        for s_id in spot_weak:
            for np_id in spot_list[s_id]:
                npp = self.np_container[np_id]
                npp.color = yellow
                mask[int(npp.positions[0][0]), int(npp.positions[0][1])] = 1
                self.graphs['nps_pos'][npp.first_frame] -= 1

        self.excluded_nps_area = np.sum(mask)

        # self.print('# total: {}'.format(len(self.np_container)))
        # self.print('# non-specific: {}'.format(count_non_specific))
        # self.print('# specific: {}'.format(len(self.np_container) - count_non_specific))
        # print('-' * 40)
        # self.print('# excluded areas: {}'.format(len(spot_weak)))
        # self.print('avg. of counts in excluded area: {:.2f}'.format(np.average(event_count_list)))
        # self.print('max. of counts in excluded area: {}'.format(np.max(event_count_list)))
        # print('-' * 40)
        # self.print('excluded area: {} px i.e. {:.2f} %'.format(np.sum(mask), np.sum(mask) / self.area * 100))
        # print('--elapsed time--\n\t{:.2f} s'.format(time.time() - time0))

    def import_np_csv(self, name=None, filtering=False):
        """
        Imports nanoparticles from the .csv file containing positions, first frame and duration of the occurrence

        Parameters
        ----------
        name : str
            name of the imported file
        filtering : bool
            if True, applies filtering on the particles
        """
        if name is None:
            name = self.file

        file_name = self.folder + FOLDER_SAVED + '/nps_' + name
        try:
            with open(file_name + '.csv', 'r') as csv:
                contents = csv.readlines()

            self.np_container = []
            self.nps_in_frame = [[] for i in range(len(self))]
            self.graphs['nps_pos'] = np.array([0] * len(self))
            self._data_mask = np.zeros(self.shape)

            for i, line in enumerate(contents):
                line_split = line.split(', ')

                first_frame = int(np.round(int(line_split[2]) / self._downsample_k))
                duration = int(np.round(int(line_split[3])))
                positions = [np.array([float(line_split[0]), float(line_split[1])])] * duration
                try:
                    self._data_mask[int(positions[0][0]), int(positions[0][1]), first_frame:] += 1
                except IndexError:
                    print('Creation of mask with NP positions failed.')

                nnp = Particle(
                    i,
                    first_frame,
                    positions,
                    positive=True
                )
                nnp.color = green

                self.graphs['nps_pos'][first_frame] += 1

                for j in range(duration):
                    if first_frame + j < len(self):
                        self.nps_in_frame[first_frame + j].append(i)

                self.np_container.append(nnp)

            self.show_nps = True
            self.print('NPs succesfully imported.')

            mask = self._data_mask[:, :, -1]
            mask[mask > 0] = 1
            self.print('Area occuppied by NPs: {}'.format(np.sum(mask)))

        except FileNotFoundError:
            self.print('"{}"  not found. Diseable ploting of SPR. '.format(file_name))
            return None, None

        if self._data_mask is not None:
            self._data_mask / np.max(self._data_mask)
            self._range['mask'] = [0, np.max(self._data_mask)]

        # Filtering excludes particles that occur in the signal multiple times around the same spots. Such behaviour
        # indicates, that the particle is bound weakly (contrary to specifically bound particles), thus contributes to
        # noise and not to the signal
        if filtering:
            self.print('Excluding weakly bound NPs'.format(file_name))

            time0 = time.time()

            nps_same = set()
            self._mask_spots = np.zeros((self.shape[0], self.shape[1], self.shape[2], 3), np.uint8)

            positions = np.array([npp.positions[0] for npp in self.np_container])
            inds = np.argsort(positions[:, 0])

            np_container_filtering = [self.np_container[i] for i in inds]

            positions = positions[inds, :]
            spot_list = dict()

            # iteration over all particles and gathering them into spots, if their distance is equal or lower than 1
            for i, npp in enumerate(np_container_filtering):
                print('\r\t{}/ {}'.format(i, len(positions)), end='')
                for j, npq in enumerate(np_container_filtering[i + 1:]):
                    if npq.positions[0][0] > npp.positions[0][0] + 2:
                        continue
                    dist = np.linalg.norm(npp.positions[0] - npq.positions[0])
                    if dist <= 1:
                        if npp.spot is None:
                            npp.spot = npp.p_id
                            npq.spot = npp.p_id
                            spot_list[npp.p_id] = set([npp.p_id, npq.p_id])
                        else:
                            if npq.spot is not None:
                                if npp.spot != npq.spot:
                                    key_spot_to_del = npq.spot
                                    for np_id in spot_list[npq.spot]:
                                        self.np_container[np_id].spot = npp.spot

                                    spot_list[npp.spot] = spot_list[npp.spot].union(spot_list[key_spot_to_del])
                                    spot_list.pop(key_spot_to_del)
                            else:
                                npq.spot = npp.spot
                                spot_list[npp.spot].add(npq.p_id)

                        nps_same.add(j + i + 1)
                        nps_same.add(i)

            spot_weak = []
            event_count_list = []
            count_non_specific = 0

            for s_id, s in spot_list.items():
                color = tl.random_color_int()
                first_frames = []
                for i in s:
                    npp = self.np_container[i]
                    self._mask_spots[
                        int(npp.positions[0][0]),
                        int(npp.positions[0][1]),
                        npp.first_frame:,
                        :
                    ] = [color] * (len(self) - npp.first_frame)
                    first_frames.append(npp.first_frame)

                event_count = len(s)

                # if the identified spot of multiple detected particles contains more than 4 particles,
                # they are excluded from the counting
                if event_count > 4:
                    spot_weak.append(s_id)
                    count_non_specific += len(s)
                    event_count_list.append(event_count)

            print('\n')

            self.graphs['nps_pos_org'] = copy.copy(self.graphs['nps_pos'])

            mask = np.zeros(self.shape_img)
            for s_id in spot_weak:
                for np_id in spot_list[s_id]:
                    npp = self.np_container[np_id]
                    npp.color = yellow
                    mask[int(npp.positions[0][0]), int(npp.positions[0][1])] = 1
                    self.graphs['nps_pos'][npp.first_frame] -= 1

            self.excluded_nps_area = np.sum(mask)

            self.print('# total: {}'.format(len(self.np_container)))
            self.print('# non-specific: {}'.format(count_non_specific))
            self.print('# specific: {}'.format(len(self.np_container) - count_non_specific))
            print('-' * 40)
            self.print('# excluded areas: {}'.format(len(spot_weak)))
            self.print('avg. of counts in excluded area: {:.2f}'.format(np.average(event_count_list)))
            self.print('max. of counts in excluded area: {}'.format(np.max(event_count_list)))
            print('-' * 40)
            self.print('excluded area: {} px i.e. {:.2f} %'.format(np.sum(mask), np.sum(mask) / self.area * 100))
            print('--elapsed time--\n\t{:.2f} s'.format(time.time() - time0))

            # fig = plt.figure()
            # axes = fig.add_axes([0.1, 0.1, 1, 1])
            # axes.grid(linestyle='--')
            # plt.show()
            # n, bins, patches = axes.hist(event_count_list, 20, alpha=0.5)

    def defects_removal(self, level):
        """
        Creates the mask of all pixels, a value o which exceeds the level. It operated on the differential image.
        The mask is then used for the removal of defects which have high intensity such as bubbles,
        defetcts on the surface, etc.

        Parameters
        ----------
        level : float
        """
        k_buffer = self.k
        type_buffer = self.type

        self.type = 'diff'
        self.k = 1

        mask_defects = np.zeros(self.shape)
        self._mask_defects = None

        background = np.average(np.abs(self._data_raw[:, :, :-1] - self._data_raw[:, :, 1:]))
        self.print('background: {}'.format(background))

        for f in range(len(self)):
            print('\r\t{}/ {}'.format(f, len(self)), end='')

            mask_defects[:, :, f] = (np.abs(self.frame(f)) < background * level) * 1
            # the mask is blured to include also edges
            mask_defects[:, :, f] = (gaussian_filter(mask_defects[:, :, f], 2) > 0.8) * 1
        print('\n')

        self._mask_defects = mask_defects

        self.type = type_buffer
        self.k = k_buffer

    def noise_analysis(self, avg):
        """
        It estimates roughly the shot noise from the intensity and compares it with the
        calculated noise (std of the pixel values)

        Parameters
        ----------
        avg : int
            number of averaging of frames in time (camera averaging x downsample)
        """
        intensity = np.average(self._data_raw) * PX_DEPTH
        std = np.average(np.std(self._data_raw, axis=2)) * PX_DEPTH
        shot_noise = (1 / intensity / avg) ** 0.5
        noise = std / intensity

        self.print('intensity px: {}'.format(intensity * avg))
        self.print('shot_noise: {}'.format(shot_noise))
        self.print('noise: {}'.format(noise))
        self.print('{:.1f} % of shot noise'.format(noise / shot_noise * 100))

    def np_analysis(self, start, stop):
        """
        Analysis the intensity of detected particles, background, SNR, etc and saves it in the .csv file.
        """
        if not self.np_container:
            raise Exception('No detected NPs yet')

        list_results = []
        step = 1
        size = self.idea3d.shape[:2]
        self._mask_nps_regions = np.ones_like(self._data_raw)

        # if the number of detected particles is higher than 5000, it reduces
        # the number of analysed particles to be around 5000
        if len(self.np_container) > 5000:
            step = len(self.np_container) // 5000
        else:
            step = 1

        # calculation of noise
        self.print('Analysing background noise')
        for i, npp in enumerate(self.np_container):
            print('\r\t{}/ {}'.format(i, len(self.np_container)), end='')

            fc = (npp.first_frame + npp.last_frame) // 2
            sx = slice(
                int(tl.lower_lim(npp.position(fc)[1] - size[0], 0)),
                int(tl.upper_lim(npp.position(fc)[1] + size[0], self.shape_img[0]))
            )
            sy = slice(
                int(tl.lower_lim(npp.position(fc)[0] - size[1], 0)),
                int(tl.upper_lim(npp.position(fc)[0] + size[1], self.shape_img[1]))
            )
            st = slice(
                npp.first_frame - 2,
                npp.last_frame + 2
            )

            self._mask_nps_regions[sx, sy, st] = 0

        background_int = []

        # for f in range(self.k * 2, len(self)):
        if start == 0:
            start = 2 * self.k
        for f in range(start, stop):
            print('\r\t{}/ {}'.format(f, len(self)), end='')
            mask = self._mask_nps_regions[:, :, f]
            background_int.append(np.average(np.fabs(self.frame(f)[mask == 1])))

        intensity_bg_px = np.average(background_int)
        print('\n')

        # analysis of NPs
        self.print('Analysing detected nanoparticles')
        size = [j // 2 for j in self.idea3d.shape[:2]]
        # size = [j // 3*2 for j in self.idea3d.shape[:2]]

        file_name = self.folder + FOLDER_SAVED + '/np_analysis_all_' + self.file
        with open(file_name + '.csv', mode='w') as f_nps:

            for i, npp in enumerate(self.np_container[::step]):
                if npp.color == red:
                    continue

                print('\r\t{}/ {}'.format(i, len(self.np_container[::step])), end='')

                fc = (npp.first_frame + npp.last_frame) // 2
                sx = slice(
                    int(tl.lower_lim(npp.position(fc)[1] - size[0], 0)),
                    int(tl.upper_lim(npp.position(fc)[1] + size[0], self.shape_img[0]))
                )
                sy = slice(
                    int(tl.lower_lim(npp.position(fc)[0] - size[1], 0)),
                    int(tl.upper_lim(npp.position(fc)[0] + size[1], self.shape_img[1]))
                )

                area = (sx.stop - sx.start) * (sy.stop - sy.start)

                # surroundings = np.fabs(self.frame(fc)[sx, sy])
                # if not os.path.isdir(self.folder + FOLDER_NP_IMAGES):
                #     os.mkdir(self.folder + FOLDER_NP_IMAGES)
                # img_to_save = (surroundings - np.min(surroundings)) / (np.max(surroundings) - np.min(surroundings)) * 255
                # img_to_save[img_to_save > 255] = 255
                # img_to_save[img_to_save < 0] = 0
                # pilimage = Image.fromarray(img_to_save.astype(np.uint8))
                # pilimage.save(self.folder + FOLDER_NP_IMAGES + '/np_{:04d}_.png'.format(i), 'png')

                intensity = np.sum(np.fabs(self.frame(fc)[sx, sy])) - area * intensity_bg_px
                intensity_px = intensity / area
                max_intensity = np.max(np.fabs(self.frame(fc)[sx, sy]))
                snr = intensity_px / intensity_bg_px

                # pxs = np.sum(np.fabs(self.frame(fc)[sx, sy]) > 2 * intensity_bg_px)
                # print('\n')
                # print(pxs)

                result = [area, intensity, intensity_px, intensity_bg_px, max_intensity, snr]

                if type(result) is list:
                    f_nps.write(
                        '{}, {}, {}, {}, {}, {} \n'.format(
                            result[0],
                            result[1],
                            result[2],
                            result[3],
                            result[4],
                            result[5]
                        )
                    )

                list_results.append(result)
            print('\n')

        with open(file_name + '_log.txt', mode='w') as f:
            f.write(
                'area [px], intensity, intensity_px, intensity_bg_px, max, snr [intensity_px/ intensity_bg_px]'
            )

        results = np.matrix(list_results)

        max_int = np.max(results[:, 1])
        min_int = np.min(results[:, 1])
        for result, npp in zip(results[:, 1], self.np_container[::step]):
            try:
                r = int((result - min_int) / max_int * 255)
                npp.color = '#{:02x}{:02x}{:02x}'.format(255, r, r)
            except ValueError:
                npp.color = black

            if result < 0:
                npp.color = COLORS[1]
                # fc = (npp.first_frame + npp.last_frame) // 2
                # sx = slice(
                #     int(tl.lower_lim(npp.position(fc)[1] - size[0], 0)),
                #     int(tl.upper_lim(npp.position(fc)[1] + size[0], self.shape_img[0]))
                # )
                # sy = slice(
                #     int(tl.lower_lim(npp.position(fc)[0] - size[1], 0)),
                #     int(tl.upper_lim(npp.position(fc)[0] + size[1], self.shape_img[1]))
                # )
                # surroundings = self.frame(fc)[sx, sy]
                # if not os.path.isdir(self.folder + FOLDER_NP_IMAGES):
                #     os.mkdir(self.folder + FOLDER_NP_IMAGES)
                # img_to_save = (surroundings - np.min(surroundings)) / (np.max(surroundings) - np.min(surroundings)) * 255
                # img_to_save[img_to_save > 255] = 255
                # img_to_save[img_to_save < 0] = 0
                # pilimage = Image.fromarray(img_to_save.astype(np.uint8))
                # pilimage.save(self.folder + FOLDER_NP_IMAGES + '/np_{:04d}_.png'.format(i), 'png')

        self.print('area: {:.1f} +- {:.1f}'.format(np.average(results[:, 0]), np.std(results[:, 0])))
        self.print('intensity: {:.5f} +- {:.5f}'.format(np.average(results[:, 1]), np.std(results[:, 1])))
        self.print('intensity/px: {:.5f} +- {:.5f}'.format(np.average(results[:, 2]), np.std(results[:, 2])))
        self.print('intensity_bg/px: {:.5f} +- {:.5f}'.format(np.average(results[:, 3]), np.std(results[:, 3])))
        self.print('max: {:.3f} +- {:.3f}'.format(np.average(results[:, 4]), np.std(results[:, 4])))
        self.print('SNR: {:.1f} +- {:.1f}'.format(np.average(results[:, 5]), np.std(results[:, 5])))

        if not os.path.isdir(self.folder + FOLDER_SAVED):
            os.mkdir(self.folder + FOLDER_SAVED)

        file_name = self.folder + FOLDER_SAVED + '/np_analysis_' + self.file

        with open(file_name + '.csv', mode='w') as f:
            f.write(
                'area, intensity, intensity_px, intensity_bg_px, max, snr, success/count\n'
            )
            f.write(
                '{}, {}, {}, {}, {}, {}, {}\n'.format(
                    np.average(results[:, 0]),
                    np.average(results[:, 1]),
                    np.average(results[:, 2]),
                    np.average(results[:, 3]),
                    np.average(results[:, 4]),
                    np.average(results[:, 5]),
                    len(list_results)
                )
            )

            f.write(
                '{}, {}, {}, {}, {}, {}, {}\n'.format(
                    np.std(results[:, 0]),
                    np.std(results[:, 1]),
                    np.std(results[:, 2]),
                    np.std(results[:, 3]),
                    np.std(results[:, 4]),
                    np.std(results[:, 5]),
                    '-'
                )
            )
        self.print('Analysis saved as: {}'.format(file_name + '.csv'))

    def save_idea(self, name=None):
        """
        Saves the pattern selected for the correlation (called 'idea') as numpy file

        Parameters
        ----------
        name : str
            name of the imported file

        """
        if not os.path.isdir(self.folder + FOLDER_IDEAS):
            os.mkdir(self.folder + FOLDER_IDEAS)

        if name == None:
            name = self.file

        file_name = self.folder + FOLDER_IDEAS + '/' + name

        if tl.before_save_file(file_name) or name == self.file:
            np.save(file_name + '.npy', self.idea3d)

            self.print('Pattern saved')

            self.autocorrelation_max = np.max(scipy.signal.correlate(
                self.idea3d,
                self.idea3d,
                mode='same'
            ) * 1e5)

            self._data_avg = np.average(self._data_raw)


        else:
            self.print('Could not save the pattern.')

    def load_idea(self, name=None):
        """
        Loads the pattern for the correlation (called 'idea') from the numpy file

        Parameters
        ----------
        name : str
            name of the imported file

        """
        if name == None:
            name = self.file

        file_name = self.folder + FOLDER_IDEAS + '/' + name
        try:
            self.idea3d = np.load(file_name + '.npy')

            self.autocorrelation_max = np.max(scipy.signal.correlate(
                self.idea3d,
                self.idea3d,
                mode='same'
            ) * 1e5)

            # self.print('Autocorrelation max: {}'.format(self.autocorrelation_max))
            # self.print('RAW avg: {}'.format(np.average(self._data_raw)))
            self._data_avg = np.average(self._data_raw)

            return True
        except FileNotFoundError:
            return False

    def save_masks(self):
        """
        Saves masks for fourier filtering and for ommiting of selected regions as numpy files
        """
        if not os.path.isdir(self.folder + FOLDER_IDEAS):
            os.mkdir(self.folder + FOLDER_IDEAS)

        file_name = self.folder + FOLDER_IDEAS + '/'

        for name, mask in zip(['mask_fourier_', 'mask_ommit_'], [self._mask_fourier, self._mask_ommit]):
            if tl.before_save_file(file_name + name) or name == self.file + name:
                np.save(file_name + name + self.file + '.npy', mask)
                self.print('Mask {} saved'.format(name))
            else:
                self.print('Could not save the mask.')

    def load_masks(self):
        """
        Loads masks for fourier filtering and for ommiting of selected regions from numpy files

        Returns
        -------
        bool
            True/False according to a success
        """
        file_name = self.folder + FOLDER_IDEAS + '/'
        try:
            self._mask_ommit = np.load(file_name + 'mask_ommit_' + self.file + '.npy', allow_pickle=True)
            self._mask_fourier = np.load(file_name + 'mask_fourier_' + self.file + '.npy', allow_pickle=True)

            # just a quick fix. Needs to be fixed properly
            if self._mask_fourier.shape != self.shape_img:
                self._mask_fourier = None

            if self._mask_ommit.shape != self.shape_img:
                self._mask_ommit = None

            self.print('Masks loaded')
            return True
        except FileNotFoundError:
            self.print('Masks not loaded')
            return False

    def frame_diff(self, f):
        """
        Calculates differential image for a specific frame.

        Parameters
        ----------
        f : int
            index of the frame

        Returns
        -------
        np.array
            differentail image corresponding to a specified frame
        """

        current = np.median(
            self._data_raw[:, :, f - self.k + 1: f + 1],
            axis=2
        )
        previous = np.median(
            self._data_raw[:, :, f - 2 * self.k: f - self.k],
            axis=2
        )

        if self._mask_defects is None:
            if self.normalized_intensity_diff:
                return np.ones(self.shape_img) - previous / current
            else:
                return (current - previous) / current

        else:
            mask_pre = np.sum(
                self._mask_defects[:, :, f - 2 * self.k + 1: f + 1],
                axis=2
            ) / self.k / 2

            mask = (mask_pre == 1) * 1

            #
            if self.normalized_intensity_diff:
                return (np.ones(self.shape_img) - previous / current) * mask
            else:
                return (current - previous) * mask

    def frame(self, f):
        """
        Generates and returns the image from the raw data according to the selected view and index of the frame

        Parameters
        ----------
        f : int
            index of the frame

        Returns
        -------
        np.array

        """
        self._f = f
        no_postpro = ['raw', 'four_d', 'four_i', 'mask', 'corr']
        if self.type == 'diff':
            # differential image: median(k frames) - median(k preceeding frames)
            image = self.frame_diff(f)
            if f < 2 * self.k:
                return np.zeros(self.shape_img)

        elif self.type == 'int':
            # integral image: average(k frames) - reference
            current = np.average(
                self._data_raw[:, :, f // self.k * self.k - self.k: f // self.k * self.k],
                axis=2
            )
            image = current - self.reference

        elif self.type == 'raw':
            # rawimage
            image = self._data_raw[:, :, f]

        elif self.type == 'mask':
            # mask of positions of detected particles
            if self._data_mask is None:
                image = np.zeros(self.shape_img)
            else:
                image = self._data_mask[:, :, f]

        elif self.type == 'mask_defects':
            # mask of excluded defects
            if self._mask_defects is None:
                image = np.zeros(self.shape_img)

            else:
                image = self._mask_defects[:, :, f]

        elif self.type == 'mask_spots':
            # mask of filtered spots containing weakly bound particles
            if self._mask_spots is None:
                image = np.zeros(self.shape_img)
            else:
                image = self._mask_spots[:, :, f, :]

        elif self.type == 'four_r':
            # fourier raw image
            image_pre = self._data_raw[:, :, f]
            image_ft = np.real(20 * np.log(np.abs(np.fft.rfft2(image_pre))))
            image = np.concatenate((image_ft, image_ft[::-1, ::-1]), axis=1)

        elif self.type == 'four_i':
            # fourier of integral image
            current = np.average(
                self._data_raw[:, :, f // self.k * self.k - self.k: f // self.k * self.k],
                axis=2
            )
            image_pre = current - self.reference
            image_ft = np.real(20 * np.log(np.abs(np.fft.rfft2(image_pre))))
            image = np.concatenate((image_ft, image_ft[::-1, ::-1]), axis=1)

        elif self.type == 'four_d':
            # fourier of differential image
            image_pre = self.frame_diff(f)
            image_ft = np.real(20 * np.log(np.abs(np.fft.rfft2(image_pre))))

            image = np.concatenate((image_ft, image_ft[::-1, ::-1]), axis=1)

        elif self.type == 'corr':
            # correlation of the differential image with the selected pattern (idea). Rather slow, preferablz do not use
            if self.idea3d is None:
                image = np.zeros(self.shape_img[0])
                self.print('No selected NP patter for file {}'.format(self.file))
                return image

            if self._data_corr is not None:
                image = self._data_corr[:, :, f]

            else:
                sequence_diff = np.zeros((self.shape_img[0], self.shape_img[1], 4 * self.k))
                for i in range(4 * self.k):
                    diff_image = self.frame_diff(f + 2 * self.k - i)
                    if self.apply_filters and len(self.filters_container) != 0:
                        for p in self.filters_container.values():
                            diff_image = p(diff_image)

                    sequence_diff[:, :, i] = diff_image

                out = scipy.signal.correlate(
                    sequence_diff,
                    self.idea3d,
                    mode='same'
                ) * 1e5

                image = out[:, :, 2 * self.k]

        # further processing of the image, applying filters...
        if self.type not in no_postpro:
            if self._mask_fourier is not None and self.apply_filters:
                f = np.fft.fft2(image)
                f[self._mask_fourier] = 0
                image = np.real(np.fft.ifft2(f))

            if self.apply_filters and len(self.filters_container) != 0:

                for p in self.filters_container.values():
                    image = p(image)

        if self.threshold and self.type == 'corr':

            if self.threshold_value > 0:
                image = ndimage.maximum_filter(image, size=2)

                level = self._data_corr_std[f] / np.average(self._data_corr_std[self.k * 3:])

                if level > 1:

                    image = (
                                    image / self._data_avg > level ** self.threshold_adaptive * self.autocorrelation_max * self.threshold_value) * \
                            self._range[self.type][1]
                else:
                    image = (image / self._data_avg > self.autocorrelation_max * self.threshold_value) * \
                            self._range[self.type][1]

            else:
                image = -ndimage.maximum_filter(-image, size=2)
                image = (image < self._data_corr_std[f] / np.average(
                    self._data_corr_std[self.k * 3:]) * self.autocorrelation_max * self.threshold_value) * \
                        self._range[self.type][1]

        return image

    def apply_function(self, fn, progress_callback):
        """
        Applies the function on every frame

        Parameters
        ----------
        fn : Callable[np.Array]
        progress_callback : pyqtSignal

        Returns
        -------
        np.Array
        """
        out = []
        for f in range(len(self)):
            out.append(fn(self.frame(f)))
            # print('\r\t{}/ {}'.format(f + 1, len(self)), end='')
            progress_callback.emit((f + 1) / len(self) * 100)
        return np.array(out)

    def make_intensity_raw(self, progress_callback):
        """
        Calculates intensity signal from the raw image data

        Parameters
        ----------
        progress_callback : pyqtSignal

        Returns
        -------
        str
            'done'
        """
        print('make_intensity_raw was used')
        # self.print('Processing raw intensity')
        type_buffer = self.type
        self.type = 'raw'
        self.graphs['intensity_raw'] = self.apply_function(np.sum, progress_callback) / self.area
        self.type = type_buffer
        return 'done'

    def make_intensity_int(self, progress_callback):
        """
        Calculates intensity signal from the integral image data

        Parameters
        ----------
        progress_callback : pyqtSignal

        Returns
        -------
        str
            'done'
        """
        print('make_intensity_int was used')

        type_buffer = self.type
        self.type = 'int'
        self.graphs['intensity_int'] = self.apply_function(np.sum, progress_callback) / self.area / self.intensity(0)
        self.type = type_buffer
        return 'done'

    def make_std_int(self, progress_callback):
        """
        Calculates standard deviation signal from the integral image data

        Parameters
        ----------
        progress_callback : pyqtSignal

        Returns
        -------
        str
            'done'
        """
        print('make_std_int was used')

        type_buffer = self.type
        self.type = 'int'
        self.graphs['std_int'] = self.apply_function(np.std, progress_callback) / self.intensity(0)
        self.type = type_buffer
        return 'done'

    def make_correlation(self):
        """
        Computes the correlation of the differential image with applied selected filters with the selected pattern.
        The computation takes a while and generates a large amount of data which is saved as an attribute of the class.

        """
        time0 = time.time()

        if self.idea3d is None:
            raise Exception('No selected NP patter for the file {}'.format(self.file))

        img_type = self.type
        self.type = 'diff'

        raw_diff = np.zeros(self.shape)
        self._data_diff_std = []

        self.print('Processing data for correlation')

        for f in range(len(self)):
            print('\r\t{}/ {}'.format(f + 1, len(self)), end='')
            raw_diff[:, :, f] = self.frame(f)
            self._data_diff_std.append(np.std(self.frame(f)))

        print('\n')

        self._data_corr = scipy.signal.correlate(
            raw_diff,
            self.idea3d,
            mode='same'
        ) * 1e5

        self._data_corr_std = np.std(self._data_corr, axis=(0, 1))
        self.type = img_type
        self._range['corr'] = [- np.max(self._data_corr[:, :, self.k * 3:]),
                               np.max(self._data_corr[:, :, self.k * 3:])]

        self.print('\n\t--elapsed time--\n\t{:.2f} s'.format(time.time() - time0))

    def histogram(self):
        """
        Returns values for the histogram of the current frame

        Returns
        -------
        tuple
            np.arrays of values and counts for bins in the histogram
        """
        frame = self.frame(self._f)
        n = 100
        values = np.linspace(np.min(frame), np.max(frame), n)
        counts = ndimage.measurements.histogram(
            frame,
            np.min(frame),
            np.max(frame),
            n
        )
        return values, counts

    def frame_np(self, f):
        """
        Returns the lists of positions and colors of particles in the specified frame

        Parameters
        ----------
        f : int
            index of the frame

        Returns
        -------
        tuple
            lists of positions and colors of particles in the frame
        """
        positions = []
        colors = []

        for idnp in self.nps_in_frame[f]:
            nnp = self.np_container[idnp]
            positions.append(nnp.position(f))

            if f == nnp.first_frame + len(nnp.positions) // 2:
                # colors.append(red)
                colors.append(nnp.color)
            else:
                colors.append(nnp.color)

        return positions, colors

    def run_count_nps(self, start, stop, dpx):
        """
        Creates necessary lists and runs the function count_nps

        Parameters
        ----------
        start : int
            first frame
        stop : int
            last frame
        dpx : int
            distance of particles in pixels

        """
        self.np_container = []
        self.nps_in_frame = [[] for i in range(len(self))]
        self._count_nps(start, stop, dpx)

    def _count_nps(self, start, stop, dpx):
        """
        Detects and counts particles. For each it creates an instance of the class Nanoparticle and save its information

        Parameters
        ----------
        start : int
            first frame
        stop : int
            last frame
        dpx : int
            distance of particles in pixels

        """

        if self.threshold_value > 0:
            color = green
            plot = 'nps_pos'
        else:
            color = red
            plot = 'nps_neg'

        duration = False
        success = True
        minor = False

        # duration = purple
        # success = green
        # minor = black

        def check_np(slice):
            x0_np = np.array([
                slice[0].start,
                slice[1].start,
                slice[2].start
            ])
            x1_np = np.array([
                slice[0].stop,
                slice[1].stop,
                slice[2].stop
            ])

            if self.k // 2 > x1_np[2] - x0_np[2]:
                return duration

            amx_np = np.argmax(data_corr[slice])
            amx_np = np.unravel_index([amx_np], data_corr[slice].shape)
            mx_np = np.max(data_corr[slice][:, :, amx_np[2]])

            slice_extended = np.s_[
                x0_np[0] - dpx: x1_np[0] + dpx,
                x0_np[1] - dpx: x1_np[1] + dpx,
                x0_np[2]: x1_np[1]
            ]

            data_np_labeled = data_labeled[slice_extended]

            for npi in np.unique(data_np_labeled):
                if npi - 1 in blocklist_npid or npi == 0:
                    continue

                amx_i = np.argmax(data_corr[np_slices[npi - 1]])
                amx_i = np.unravel_index([amx_i], data_corr[np_slices[npi - 1]].shape)
                mx_i = np.max(data_corr[np_slices[npi - 1]])

                x0_i = np.array([
                    np_slices[npi - 1][0].start,
                    np_slices[npi - 1][1].start,
                    np_slices[npi - 1][2].start,
                ])

                if np.abs(x0_i[2] + amx_i[2] - x0_np[2] - amx_np[2]) < dpx and mx_i < mx_np:
                    blocklist_npid.append(npi - 1)
                    continue
                elif np.linalg.norm(x0_i + np.array(amx_i) - x0_np - np.array(amx_np)) <= 3 * dpx and mx_i > mx_np:
                    return minor

            return success

        time0 = time.time()
        self.print('\nDetecting NPs')

        self.graphs[plot] = np.array([0 for i in range(len(self))])
        blocklist_npid = []

        data_threshold = np.zeros(self.shape)
        data_corr = np.zeros(self.shape)
        self._data_mask = np.zeros(self.shape)

        if start < self.k * 2:
            start_p = self.k * 2
        else:
            start_p = start

        for f in range(start_p, stop):
            data_threshold[:, :, f] = self.frame(f)

            if self._mask_ommit is not None:
                data_threshold[:, :, f][self._mask_ommit] = 0

        data_threshold[data_threshold > 0.1] = 1
        data_threshold = data_threshold.astype(np.uint8)

        if self.threshold_value > 0:
            data_corr[:, :, start_p:stop] = self._data_corr[:, :, start_p:stop]
        else:
            data_corr[:, :, start_p:stop] = self._data_corr[:, :, start_p:stop] * -1

        data_labeled, _ = ndimage.label(data_threshold, np.ones((3, 3, 3)))
        np_slices = ndimage.find_objects(data_labeled)

        for np_slice in np_slices:
            idnp = len(self.np_container)
            if check_np(np_slice):
                x = (np_slice[0].start + np_slice[0].stop) / 2
                y = (np_slice[1].start + np_slice[1].stop) / 2

                dt = int(np_slice[2].stop - np_slice[2].start)

                nnp = Particle(idnp, np_slice[2].start, [np.array([x, y])] * dt, positive=self.threshold_value > 0)
                nnp.color = color
                # nnp.color = check_np(np_slice)

                if idnp in blocklist_npid:
                    nnp.color = yellow

                self.np_container.append(nnp)

                if self._mask_ommit is not None:
                    if self._mask_ommit[int(x), int(y)]:
                        nnp.color = red
                    else:
                        self.graphs[plot][np_slice[2].start] += 1
                        self._data_mask[int(x), int(y), int(np_slice[2].start):] = 1
                else:
                    self.graphs[plot][np_slice[2].start] += 1
                    self._data_mask[int(x), int(y), int(np_slice[2].start):] = 1

                for i in range(dt):
                    self.nps_in_frame[np_slice[2].start + i].append(idnp)

        self.show_nps = True

        self.print('\n\t--elapsed time--\n\t{:.2f} s'.format(time.time() - time0))
        return


class Particle():
    """
    A class representing the detected particles

    Attributes
    ----------
    p_id : int
        id of the particle
    positions: list
        list of positions of particle within the frames when it occurs
    first frame : int
        index of the first frame of the occurrence
    color : tuple
        tuple of values between 0 and 1 of r, g, b channels
    positive: bool
        True - adsorption, False - release
    last frame : int
        index of last frame of the occurrence
    spot : int
        id of the spot, where the particle is present

    Methods
    -------
    position(f)
        Returns the position of the particle at a given frame
    """

    def __init__(self, p_id, first_frame, positions, positive):
        """
        Parameters
        ----------
        p_id : int
            particle id
        first_frame : int
            index of the first frame of the occurrence
        positions : list
            list of positions of particle within the frames when it occurs
        positive : bool
            True - adsorption, False - release
        """
        self.p_id = p_id
        self.positions = positions
        self.first_frame = first_frame

        self.color = tl.random_color()
        self.positive = positive
        self.last_frame = first_frame + len(positions)
        self.spot = None

    def position(self, f):
        """
        Returns the position in the specified frame

        Parameters
        ----------
        f : int
            index of the frame

        Returns
        -------
        np.array
            position in the frame
        """
        return self.positions[f - self.first_frame][::-1]
