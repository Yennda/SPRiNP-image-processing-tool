<!-- TOC start (generated with https://github.com/derlin/bitdowntoc) -->

- [SPRiNP-image-processing](#sprinp-image-processing)
- [Installation](#installation)
   * [Required software](#required-software)
   * [Creation of the local copy from the repository](#creation-of-the-local-copy-from-the-repository)
   * [Setting Up Conda Environment](#setting-up-conda-environment)
   * [Setting Up the Interpreter](#setting-up-the-interpreter)
- [Running the Application](#running-the-application)
- [Basics](#basics)
   * [Open menu](#open-menu)
   * [Filters menu](#filters-menu)
   * [NP recognition](#np-recognition)
   * [Export/Import](#exportimport)
   * [Keyboard shortcuts](#keyboard-shortcuts)
   * [File names convention](#file-names-convention)
- [Notes](#notes)
      + [Conda environemnt](#conda-environemnt)
      + [Pyinstaller](#pyinstaller)
      + [Markdown](#markdown)
      + [Building Sphinx documentation](#building-sphinx-documentation)

<!-- TOC end -->

<!-- TOC --><a name="sprinp-image-processing"></a>
# SPRiNP-image-processing

![icon-big.png](sprinpim/icons/icon-big.png)


SPRiNP-image-processing-tool is a code developed in Python 3.X with graphical user interface for viewing and processing image data from SPR
imaging platform. It includes algorithm for a recognition of adsorbed particles. The code was developed at the Institute
of Photonics and Electronic, Czech Academy of Sciences https://www.ufe.cz/en.

Detailed documentation created by Sphinx can by accessed through docs\build\html\index.html 

<!-- TOC --><a name="installation"></a>
# Installation

<!-- TOC --><a name="required-software"></a>
## Required software

_Pycharm Community edition_   
https://www.jetbrains.com/pycharm/download/?section=windows

_Git_   
https://git-scm.com/downloads

_Anaconda_   
https://www.anaconda.com/download

<!-- TOC --><a name="creation-of-the-local-copy-from-the-repository"></a>
## Creation of the local copy from the repository

The link of the repository is here https://github.com/Yennda/SPRiNP-image-processing.git

- Open the PyCharm -> Get form VCS

![pch-new-project.png](docs/source/chapters/Images_readme/pch-new-project.png)

- Paste the link of the repository -> Done

![pch-from-vc-git-installed-02.png](docs/source/chapters/Images_readme/pch-from-vc-git-installed-02.png)

- The new project folder is created and the copy of the repository is downloaded into the computer.

<!-- TOC --><a name="setting-up-conda-environment"></a>
## Setting Up Conda Environment

The Conda environment contains all the modules needed to run the script.

- Type _Anaconda prompt_ in the Start menu search. Select the application.
-

![conda-00.png](docs/source/chapters/Images_readme/conda-00.png)

- This will open the terminal. Use the _cd_ command to open the project folder

![conda-02.png](docs/source/chapters/Images_readme/conda-02.png)

- and run the command

```commandline
conda env create -f environment.yml
``` 

- this will create a new conda environment and install the modules specified in the _environment.yml_ file into it
- for further procedure, run the command

```
conda list env
```

- the command prints a list of existing environments and their locations.
  Copy the location of the _base_ environment because it will be used immediately
  to set up the interpreter in PyCharm. Here is the path
  _C:\Users\bukacek\AppData\Local\anaconda3_

![conda-05.png](docs/source/chapters/Images_readme/conda-05.png)

<!-- TOC --><a name="setting-up-the-interpreter"></a>
## Setting Up the Interpreter

- Switch to PyCharm and in the lower right corner click on _No interpreter_ -> _Add New Interpreter_ -> _Add Local
  Interpreter_    
  ![pch-interpret.png](docs/source/chapters/Images_readme/pch-interpret.png)

- In the left part of the window, select _Conda environment_ and in the _Conda executable_ box we need to set the path
  to the conda executable file
  ![pch-select-conda.png](docs/source/chapters/Images_readme/pch-select-conda.png)

- Insert the path copied from the _Anaconda prompt_ terminal and continue in the path, open the _Scripts_ folder and
  select the _conda.exe_ file in it

![pch-select-conda-02.png](docs/source/chapters/Images_readme/pch-select-conda-02.png)

- Click on _Load Environments_

![pch-seleect-conda-03.png](docs/source/chapters/Images_readme/pch-select-conda-03.png)

- This will load the environments that are available. Select _sprinpim_ in the menu, which is the name of the environment
  created for our project

![pch-seleect-conda-04.png](docs/source/chapters/Images_readme/pch-select-conda-04.png)

- Confirm with _OK_
- The setting up of the environment is finished

<!-- TOC --><a name="running-the-application"></a>
# Running the Application

- The application runs by executing the _cli.py_ file
- Open this file in PyCharm
- Right-click and select the option _Run 'gui'_ from the menu

![pch-run.png](docs/source/chapters/Images_readme/pch-run.png)

- After the first run, the application is started by clicking on the green arrow icon in the header of PyCharm and
  closed by clicking on the red square icon

![run.png](docs/source/chapters/Images_readme/run.png)

![stop.png](docs/source/chapters/Images_readme/stop.png)

- When closing and reopening PyCharm, the settings will not change, so to run the application, just open PyCharm and
  click on the green arrow.

<!-- TOC --><a name="basics"></a>
# Basics

<!-- TOC --><a name="open-menu"></a>
## Open menu

Click open to open the file containing the image data. Follow the name convention described in the _Help_ menu in the
_Toolbar_. In the filebrowser click one of the files regardless the channel number or the format (.bin/.tsv), any of the
variations will provide the program with the same information.

![basics-open.png](docs/source/chapters/Images_readme/basics-open.png)

![basics-open-files-02.png](docs/source/chapters/Images_readme/basics-open-files-02.png)
_Any of the files in the red box can be opened when accessing image data belonging to the measurement with the name "
raw_01". The last number in the name denotes the number of the channel._

When the file is selected, _File info_ in the toolbar can be accessed and further options can be selected in the _Open_
menu.

- Channel selection: Select at least one channel
- Horizontal/vertical: Selected channels are displayed in a stack going wither from the left to the right or from the
  top to the bottom.
- Change orientation: transpose the matrix of the image data.
- Crops the image, so the longer dimension is 400 px (Recommended only for the reduction of time of calculations)
- Downsample: averages every _k_ frames. It reduces the frame rate. For Example: If the original data is a sequence of
  100 frames with a frame rate of 10 fps, using Downsample value 5 transforms it to a sequence of 20 frames at a frame
  rate of 2 fps
  Settings of the Open menu for the data of SPR imaging can look like this:   
  ![basics-open-02.png](docs/source/chapters/Images_readme/basics-open-02.png)   
  Resulting in:     
  ![basics-open-03.png](docs/source/chapters/Images_readme/basics-open-03.png)

For the navigation in the data, contrast enhancement and change of the views, see _Help_ menu in the application.

<!-- TOC --><a name="filters-menu"></a>
## Filters menu

![basics-filters.png](docs/source/chapters/Images_readme/basics-filters.png)

- You can select form multiple filters. If the original data has a good quality, it is not necessary to ude them, as the
  slow down the application
- The pattern for the correlation has to be selected prior to the calculation of the correlation. Select a bright trace
  of a
  nanoparticle (NP) in the middle of its occurrence that is also representative of the most of the NPs.
  ![basics-filters-02.png](docs/source/chapters/Images_readme/basics-filters-02.png)

- The selected pattern is saved in the folder _idea/_ that is created in the directory of the image data. To use the
  same pattern for all the channels in the measurement, simply copy the file and change the name to match the name of
  the measurement and the specific channel. Then restart the application.

  ![basics-filters-03.png](docs/source/chapters/Images_readme/basics-filters-03.png)

- _Remove defects_ filters out all the pixels in the sequence intensity of which exceeds a certain threshold. The
  threshold is se by the slide bar. To check, which pixels have been removed, check it in the view, which can be entered
  by pressing _Alt + 5_.

<!-- TOC --><a name="np-recognition"></a>
## NP recognition

- _Threshold:_ sets the value of the threshold. If the checkbox is checked, the threshold is applied in the view.
- _Negative events:_ if checked, the inversed pattern will be detected. (Correlation will be multiplied by -1)
- _Adaptive coefficient:_ if the standard deviation of the frame is higher than an average value, the threshold is
  proportionaly increased. Use carfully and check the result.
- _Minimal distance:_ minimal distance in space and time that has to be between two patterns. Preferably do NOT use.
- _Ommit regions:_ Define regions that will be ommited from the NP detection. Use for removal of defects, thus limiting
  false positive events.

  ![basics-NPrec-01.png](docs/source/chapters/Images_readme/basics-NPrec-01.png)

<!-- TOC --><a name="exportimport"></a>
## Export/Import

All of the exported data are saved into the folders _exports_ for image data or _saved\_data_ for tables created
automatically in the folder of the opened data.

- _Export data:_ exports the sequence of frames in the view as a Numpy format.
- _Export NP counts:_ export counts of NPs in the .csv file. According to _Adsorption/Release_ checkbox, the counts are
  positive/negative.
- _Export/Import parameters:_ saves/loads all the parameters used for the data processing in json file.
- _Export/Import NPs:_ save position and time of appereance of all detected NPs into .csv file. Loads them from the
  file.
- _Import NPs + filter:_ loads the NPs and applies the filtering.     
  _The algorithm iterates over all the detected NPs and collects all the NPs, the distance of which is lower than or
  equal to 1 px, into aggregates. The NP traces from aggregates with more than 4 events are excluded from the
  statistics._
- _Analyse NPs:_ Characterizes intensity, SNR, etc. of each NP and saves it in a .csv file
- _Create GIF:_ Creates animated gif from the view. First and last frame is specified by the forms _Start_ and _stop_.
  Speed by the form _slowdown_.
- _Create Video:_ Similar as _Create gif_ but exports a video file. It is a recommended option as the file size is
  substantially lower.

  ![basics-exim.png](docs/source/chapters/Images_readme/basics-exim.png)

<!-- TOC --><a name="keyboard-shortcuts"></a>
## Keyboard shortcuts

__Please, use preferably english keyboard__

'8'/'5' increases/decreases contrast   
Mouse scrolling moves the time    
'1' and '3' jumps 1 frames in time   
'4' and '6' jumps 10 frames in time  
'7' and '9' jumps 100 frames in time  
'8' and '5' increase or decrease contrast  
'ctrl + 1 or 2 or 3 or 4 or 5' switches to raw, integral, differential image, correlation or differential without any filters  
'alt + 1 or 2 or 3' switches to fourier transformed raw, integral or differential image  
'alt + 4' shows positions of all the detected NPs  
'alt + 5' shows pixels that have been filtered out by running Remove defects  
'alt + 6' shows regions with detected patterns that have been omitted after the filtering of nanoparticles (Import NPs + filter button)  
'i' sets the current frame as a reference for the integral image  
'f' turns on/off all the filters  

The shortcuts work locally for the active channel (mouse within its area) or globally for all the channels (mouse outside any channel).  

Clicking into graphs also works as a navigation.

Official MATPLOTLIB shortcuts at https://matplotlib.org/users/navigation_toolbar.html

<!-- TOC --><a name="file-names-convention"></a>
## File names convention

- The raw file starts with 'raw' and ends with the underscore and a nuber of the channel (1 - 4). Different formats do not work.
```
eg. raw_02_1, raw_200603 cycle 2 1kDa 60nm PBS_4, etc.
```  

- The spr data files have to be named exactly the same as the corresponding raw files, starting with 'spr' instead of 'raw'.
    
```
eg. spr_02_1, spr_200603 cycle 2 1kDa 60nm PBS_4, etc.
```  


<!-- TOC --><a name="notes"></a>
# Notes

<!-- TOC --><a name="conda-environemnt"></a>
### Conda environemnt
Updating of the environment.yml - file that stores the list of all the modules installed in the conda environment
```
conda env export > environment.yml
```

<!-- TOC --><a name="pyinstaller"></a>
### Pyinstaller
Command for building an executable file using pyinstaller: (https://realpython.com/pyinstaller-python/)
```
 pyinstaller --icon=sprinpim/icons/icon.ico cli.py --name "SPRiNP-image-processing" --onefile
```

<!-- TOC --><a name="markdown"></a>
### Markdown
Generate table of contents for Markdown:

https://derlin.github.io/bitdowntoc/


<!-- TOC --><a name="building-sphinx-documentation"></a>
### Building Sphinx documentation

- navigate to the main directory _\sprinpim_
- This command generates code documentation from the python docstrings
```
sphinx-apidoc -o docs/source/chapters sprinpim/
```

- Build documentation in the html format by the command:
```
.\docs\make html
```
The generated documentation html page can be found in _sprinpim\docs\build\html_, open the file _index.html_