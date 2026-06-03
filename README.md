## Aardug CLI - Odoo Development Tools
This is a command line tool to help with Odoo development and (hopefully) standardize some parts of our development process.

This tool ensures that Odoo modules developed by Aardug are consistent and follow the Odoo naming conventions to avoid confusion and errors.

### Overview
Overview

### Installation
Install package locally using pip:
```bash
pip install -e .
```

Restart your terminal and make sure the python Scripts folder is correctly defined in the your system's PATH directory.

### Usage
```bash
aardug-odoo --help
```

### Commands

#### help
Use help to get help on a specific command:
```bash
aardug-odoo --help
aardug-odoo module --help
aardug-odoo model --help
aardug-odoo view --help
aardug-odoo security --help
aardug-odoo controller --help
aardug-odoo wizard --help
```

#### module
Generate a new Odoo module with the specified name and version. The default version is the latest Odoo version (18.0).

This will generate a folder with manifest and init file.
This will also create a static/description folder with the latest icon.

Use --force to overwrite existing files.
```bash
aardug-odoo module -m <module_name> -v <version default=19.0> --description <description default="">
```

#### model
Generate a new Odoo model with the correct filename, class name and _name or _inherit. Will _inherit by default, use -c or --new to create a new model.

This will also create a model directory if not yet present with the correct init file. Will also update the init file in the module root.

Use --force to overwrite existing files. Use --complete to also generate a security file/rule and a new view for the model.
```bash
aardug-odoo model -m <module_name> -n <model_name e.g. sale.order> --complete
```

#### view
Generate a new Odoo view XML with the correct filename, and example structure.

This will also create a view directory if not yet present, and also adds the file to the data in manifest.

Use --force to overwrite existing files.
Use --vn <view_name> to set a custom view name in the XML record.
```bash
aardug-odoo view -m <module_name> -n <model_name e.g. sale.order>
```

#### security
Generate a new Odoo security rule in the ir.models.access.csv file. also creates the file if it does not yet exist.

This will also create a security directory if not yet present, and also adds the file to the data in manifest.

Use --force to overwrite so the rule is added to the file, regardless of its existence.
```bash
aardug-odoo security -m <module_name> -n <model_name e.g. sale.order>
```

#### controller
Generate a new Odoo (http) controller, this will also create the controllers directory if it does not yet exist.

This will also add the controller folder to the module init.py file and creates a new init.py file in the controller folder.

-n: The controller name, please use dots (.) to separate words. Will replace with underscores for file name and will capitalize for the classname.

Use --force to overwrite so the controller is added to the module, regardless of its existence.
```bash
aardug-odoo controller -m <module_name> -n <controller_name e.g. aardug.controller>
```

#### wizard
Generate a new Odoo wizard, this will also create the wizards directory if it does not yet exist.

This will also add the wizards folder to the module init.py file and creates a new init.py file in the wizards folder.

-n: The wizard name, please use dots (.) to separate words. the .wizard suffix will be added automatically so please do not add this. Will replace with underscores for file name and will capitalize for the classname.

-i <inherit.from.this.model>: Inherit flag, if set, will inherit from the specified wizard. If not set, will create a new wizard.

-sv: Skip view, if set, skips the creation of a wizard view, can we usefull when you only want to inherit a function from a wizard in combination with the --inherit flag.

-nt: Non transient, if set, will create a transient wizard (by inheriting models.Model). By default, wizards are transient models (by inheriting models.TransientModel).

Use --force to overwrite so the controller is added to the module, regardless of its existence.
```bash
aardug-odoo wizard -m <module_name> -n <wizard_name e.g. aardug.download>
```

#### GUI
This now includes a very rudimentary GUI version of the CLI tool, to use this pass a command and use the --gui flag.

All values that are passed will be pre-filled in the GUI.

Example:
```bash
aardug-odoo model -m <a_known_module_name> --gui
```

This will open the GUI for the 'model' command with the module name already filled in.

## PyCharm

To import settings into PyCharm, use the PyCharm Settings Import in the PyCharm folder: [/PyCharm/README.md](/PyCharm/README.md)


### Todo
- [ ] Automatically add correct license
- [X] Make simple PyCharm External Tools using the GUI
- [X] ~~Add --gui flag to use the gui version~~
- [X] ~~Add wizard command to generate wizards~~
- [X] ~~Automatically add Aardug logo to module~~
- [X] ~~Automatically generate security file and new view on model command when using --complete flag~~