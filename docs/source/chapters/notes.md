# Notes

### Conda environemnt
Updating of the environment.yml - file that stores the list of all the modules installed in the conda environment
```
conda env export > environment.yml
```

### Pyinstaller
Command for building an executable file using pyinstaller: (https://realpython.com/pyinstaller-python/)
```
pyinstaller --icon=sprinpim/icons/icon.ico cli.py --name "SPRiNP-image-processing" --onefile
```

### Markdown
Generate table of contents for Markdown:

https://derlin.github.io/bitdowntoc/


### Building Sphinx documentation

- navigate to the main directory _sprinpim_
- This command generates code documentation from the python docstrings
```
sphinx-apidoc -o docs/source/chapters sprinpim/
```

- Build documentation in the html format by the command:
```
.\docs\make html
```
The generated documentation html page can be found in _sprinpim\docs\build\html_, open the file _index.html_