import argparse
import sys
import os
import xml.etree.ElementTree as ET
import shutil
from pathlib import Path
from tkinter import ttk
import tkinter as tk
from tkinter import simpledialog, messagebox

args = sys.argv

ODOO_VERSIONS = ["15.0", "16.0", "17.0", "18.0", "19.0"]
AARDUG_PY_HEADER = """# -*- coding: utf-8 -*-
##############################################################################
#                                                                            #
# Part of Aardug. (Website: www.aardug.nl).                                  #
# See LICENSE file for full copyright and licensing details.                 #
#                                                                            #
##############################################################################
"""
SECURITY_CSV_HEADER = """id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink\n"""

def parse_command_line(gui=False):

    def add_model_args(subparser, gui_mode=False):
        subparser.add_argument(
            "-n", "--name",
            help="Name of the model",
            required=True if not gui_mode else False
        )
        subparser.add_argument(
            "-c", "--new",
            help="Create a new model, uses inherit by default",
            action='store_true',
        )
        subparser.add_argument(
            "-cc", "--complete",
            help="Create a completely new model, with view and security file",
            action='store_true',
        )

    def add_common_args(subparser, gui_mode=False):
        subparser.add_argument(
            "-m", "--module",
            help="Module name",
            required=True if not gui_mode else False
        )
        subparser.add_argument(
            "-v", "--version",
            help=f"Odoo Version",
            default=ODOO_VERSIONS[-1],
            choices=ODOO_VERSIONS,
            type=str,
        )
        subparser.add_argument(
            "-f", "--force",
            help=f"Force the option",
            action='store_true',
        )
        subparser.add_argument(
            "--gui",
            help=f"Use GUI mode",
            action='store_true',
        )

    def add_module_args(subparser, gui_mode=False):
        subparser.add_argument(
            "-d", "--description",
            help="Description of the module",
            default=False,
        )

    def add_view_args(subparser, gui_mode=False):
        #model_name, new, view_name
        subparser.add_argument(
            "-n", "--name",
            help="Name of the model",
            required=True if not gui_mode else False
        )
        subparser.add_argument(
            "-c", "--new",
            help="Create a new model, uses inherit by default",
            action='store_true',
        )
        subparser.add_argument(
            "-vn", "--view",
            help="Name of the view",
            required=False
        )

    def add_security_args(subparser, gui_mode=False):
        subparser.add_argument(
            "-n", "--name",
            help="Name of the model",
            required=True if not gui_mode else False
        )

    def add_controller_args(subparser, gui_mode=False):
        subparser.add_argument(
            "-n", "--name",
            help="Name of the controller (please enter name with dots, like 'my.module.controller')",
            required=True if not gui_mode else False
        )

    def add_wizard_args(subparser, gui_mode=False):
        subparser.add_argument(
            "-n", "--name",
            help="Name of the wizard (without .wizard!)",
            required=True if not gui_mode else False
        )
        subparser.add_argument(
            "-i", "--inherit",
            help="Name of the inherited wizard (leave empty for new wizard)",
            default=False,
        )
        subparser.add_argument(
            "-sv", "--skip-view",
            help="Skip creation of the wizard's view",
            action='store_true',
        )
        subparser.add_argument(
            "-nt", "--non-transient",
            help="Use this flag to create a non-transient wizard (regular models.Model)",
            action='store_true',
        )


    parser = argparse.ArgumentParser(
        epilog="Aardug Odoo CLI"
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    parser_module = subparsers.add_parser("module", help="Create a new Odoo module")
    add_common_args(parser_module, gui)
    add_module_args(parser_module, gui)

    parser_model = subparsers.add_parser("model", help="Create a new Odoo model file")
    add_common_args(parser_model, gui)
    add_model_args(parser_model, gui)

    parser_view = subparsers.add_parser("view", help="Create a new Odoo view")
    add_common_args(parser_view, gui)
    add_view_args(parser_view, gui)

    parser_security = subparsers.add_parser("security", help="Create a new Odoo security file")
    add_common_args(parser_security, gui)
    add_security_args(parser_security, gui)

    parser_controller = subparsers.add_parser("controller", help="Create a new Odoo controller")
    add_common_args(parser_controller, gui)
    add_controller_args(parser_controller, gui)

    parser_wizard = subparsers.add_parser("wizard", help="Create a new or inherit from existing Odoo wizard")
    add_common_args(parser_wizard, gui)
    add_wizard_args(parser_wizard, gui)



    return parser

def process_security_command(module_name, force, model_name):
    print(f"Creating security file for {model_name} in module {module_name}")

    path = os.getcwd()
    module_path = os.path.join(path, module_name)
    module_exists = os.path.exists(module_path)

    if not module_exists:
        print(f"Module {module_name} does not exist.")
        print(f"Use command: module to create a new module.")
        return

    security_folder_path = os.path.join(module_path, "security")
    if not os.path.exists(security_folder_path):
        print(f"Creating security folder in module {module_name}")
        os.makedirs(security_folder_path, exist_ok=True)


    security_file_path = os.path.join(security_folder_path, "ir.model.access.csv")
    if not os.path.exists(security_file_path):
        print(f"Creating security file in module {module_name}")
        with open(security_file_path, "w+") as init_file:
            init_file.write(SECURITY_CSV_HEADER)
            init_file.close()

    model_name_underscore = model_name.replace(".", "_")
    with open(security_file_path, "r+") as security_file:
        lines = security_file.readlines()
        for line in lines:
            if model_name_underscore in line:
                print(f"Security file for {model_name} already exists in module {module_name}.")
                if force:
                    print(f"Force creating security file for {model_name} in module {module_name}.")
                else:
                    print(f"Use --force to overwrite the existing security file.")
                    return
        # If the model is not found, add it to the security file
        security_file.write(f"access_{model_name_underscore},access_{model_name_underscore},model_{model_name_underscore},,1,1,1,1\n")

    #Add to data of the manifest file
    manifest_file_path = os.path.join(module_path, "__manifest__.py")
    with open(manifest_file_path, "r+") as manifest_file:
        lines = manifest_file.readlines()

        # Check if the data section exists
        security_file_present = any(f"security/ir.model.access.csv" in line for line in lines)

        if security_file_present:
            print(f"Line 'security/ir.model.access.csv' already exists in the manifest file.")
            if force:
                print(f"Force adding 'security/ir.model.access.csv' to the manifest file.")
            else:
                print(f"Use --force to overwrite the existing model.")
                return

        # If the data section exists, add the view file to it
        manifest_file.seek(0)
        manifest_file.truncate(0)  # Clear the file content
        for line in lines:
            if 'data' in line:
                lines.insert(lines.index(line) + 1, f"        'security/ir.model.access.csv',\n")
        #
        manifest_file.writelines(lines)

def process_model_command(module_name, force, model_name, new, complete):
    if complete:
        print(f"Creating complete new model {model_name} in module {module_name}")
    else:
        print(f"Creating model {model_name} in module {module_name} with new={new}")

    path = os.getcwd()
    module_path = os.path.join(path, module_name)
    module_exists = os.path.exists(module_path)

    if not module_exists:
        print(f"Module {module_name} does not exist.")
        print(f"Use command: module to create a new module.")
        return

    model_folder_path = os.path.join(module_path, "models")
    if not os.path.exists(model_folder_path):
        print(f"Creating models folder in module {module_name}")
        os.makedirs(model_folder_path, exist_ok=True)
        init_file_path = os.path.join(model_folder_path, "__init__.py")
        with open(init_file_path, "w") as init_file:
            init_file.write(AARDUG_PY_HEADER)

        #Open main init and add directory
        main_init_file_path = os.path.join(module_path, "__init__.py")
        with open(main_init_file_path, "a") as main_init_file:
            main_init_file.write(f"from . import models\n")

    model_name_underscore = model_name.replace(".", "_")
    model_name_capitalized = "".join([str(sub[0].upper())+sub[1:] for sub in model_name.split('.')])
    model_file_path = os.path.join(model_folder_path, f"{model_name_underscore}.py")

    if os.path.exists(model_file_path):
        print(f"Model {model_name} already exists for module {module_name}.")
        if force:
            print(f"Force creating model {model_name} in module {module_name}.")
        else:
            print(f"Use --force to overwrite the existing model.")
            return

    # Create the model file
    with open(model_file_path, "w") as model_file:
        model_file.write(AARDUG_PY_HEADER)
        model_file.write(f"from odoo import models, fields\n")
        model_file.write(f"\n")
        model_file.write(f"class {model_name_capitalized}(models.Model):\n")
        if new or complete:
            model_file.write(f"    _name = '{model_name}'\n")
            model_file.write(f"    _description = '{model_name}'\n")
        else:
            model_file.write(f"    _inherit = '{model_name}'\n")
        model_file.write(f"\n")
        model_file.write(f"    # Add your fields here\n")
        if new or complete:
            model_file.write(f"    # Example field\n")
            model_file.write(f"    name = fields.Char(string='Name')\n")

    #Add to the init file
    init_file_path = os.path.join(model_folder_path, "__init__.py")

    with open(init_file_path, "a") as init_file:
        init_file.write(f"from . import {model_name_underscore}\n")


    if complete:
        #Create view as well
        view_name = f"{model_name_underscore}_views.xml"
        process_view_command(module_name, force, model_name, new, view_name)

        #Also create security file
        process_security_command(module_name, force, model_name)

def process_controller_command(module_name, force, controller_name):
    print(f"Creating controller: {controller_name} in module {module_name}")
    path = os.getcwd()
    module_path = os.path.join(path, module_name)
    module_exists = os.path.exists(module_path)

    if not module_exists:
        print(f"Module {module_name} does not exist.")
        print(f"Use command: module to create a new module.")
        return

    controllers_folder_path = os.path.join(module_path, "controllers")
    if not os.path.exists(controllers_folder_path):
        print(f"Creating controllers folder in module {module_name}")
        os.makedirs(controllers_folder_path, exist_ok=True)
        init_file_path = os.path.join(controllers_folder_path, "__init__.py")
        with open(init_file_path, "w") as init_file:
            init_file.write(AARDUG_PY_HEADER)

        #Open main init and add directory
        main_init_file_path = os.path.join(module_path, "__init__.py")
        with open(main_init_file_path, "a") as main_init_file:
            main_init_file.write(f"from . import controllers\n")

    controller_name_underscore = controller_name.replace(".", "_")
    controller_name_capitalized = "".join([str(sub[0].upper())+sub[1:] for sub in controller_name.split('.')])
    controller_file_path = os.path.join(controllers_folder_path, f"{controller_name_underscore}.py")

    if os.path.exists(controller_file_path):
        print(f"Controller {controller_name} already exists for module {controller_name}.")
        if force:
            print(f"Force creating controller {controller_name} in module {controller_name}.")
        else:
            print(f"Use --force to overwrite the existing controller.")
            return

    # Create the controller file
    with open(controller_file_path, "w") as controller_file:
        controller_file.write(AARDUG_PY_HEADER)
        controller_file.write(f"from odoo import http\n")
        controller_file.write(f"from odoo.http import request\n")
        controller_file.write(f"\n")
        controller_file.write(f"class {controller_name_capitalized}(http.Controller):\n")
        controller_file.write(f"\n")
        controller_file.write(f"    def example_function(self):\n")
        controller_file.write(f"        return \"This is some example function in {controller_name_capitalized}\"\n")

    #Add to the init file
    init_file_path = os.path.join(controllers_folder_path, "__init__.py")

    with open(init_file_path, "a") as init_file:
        init_file.write(f"from . import {controller_name_underscore}\n")

def process_view_command(module_name, force, model_name, new, view_name):
    print(f"Creating view for {model_name} in module {module_name} with")

    path = os.getcwd()
    module_path = os.path.join(path, module_name)
    module_exists = os.path.exists(module_path)

    if not module_exists:
        print(f"Module {module_name} does not exist.")
        print(f"Use command: module to create a new module.")
        return

    view_folder_path = os.path.join(module_path, "views")
    if not os.path.exists(view_folder_path):
        print(f"Creating views folder in module {module_name}")
        os.makedirs(view_folder_path, exist_ok=True)


    model_name_underscore = model_name.replace(".", "_")
    view_file_path = os.path.join(view_folder_path, f"{model_name_underscore}_views.xml")

    if os.path.exists(view_file_path):
        print(f"View {model_name_underscore}_views.xml already exists for module {module_name}.")
        if force:
            print(f"Force creating view {model_name_underscore}_views.xml in module {module_name}.")
        else:
            print(f"Use --force to overwrite the existing model.")
            return

    # Create the model file
    with open(view_file_path, "w"):
        # Create the XML structure
        root = ET.Element("odoo")
        # Add the model name
        model = ET.SubElement(root, "record", id=view_name if view_name else f"view_{model_name_underscore}")
        model.set("model", "ir.ui.view")
        # Add the view name
        name_tag = ET.SubElement(model, "field", name="name")
        name_tag.text = view_name.replace('_', '.') if view_name else f"{model_name_underscore}_inherit_{module_name}".replace('_', '.')
        model_tag = ET.SubElement(model, "field", name="model")
        model_tag.text = model_name
        arch = ET.SubElement(model, "field", name="arch", type="xml")

        tree = ET.ElementTree(root)
        ET.indent(tree, space="\t", level=0)
        # Write the XML to the file
        tree.write(view_file_path, encoding="utf-8", xml_declaration=True, method="xml", short_empty_elements=False)


    #Add to data of the manifest file
    manifest_file_path = os.path.join(module_path, "__manifest__.py")
    with open(manifest_file_path, "r+") as manifest_file:
        lines = manifest_file.readlines()

        # Check if the data section exists
        view_file_present = any(f"views/{model_name_underscore}_views.xml" in line for line in lines)

        if view_file_present:
            print(f"View {model_name_underscore}_views.xml already exists in the manifest file.")
            if force:
                print(f"Force adding view {model_name_underscore}_views.xml to the manifest file.")
            else:
                print(f"Use --force to overwrite the existing model.")
                return

        # If the data section exists, add the view file to it
        manifest_file.seek(0)
        manifest_file.truncate(0)  # Clear the file content
        for line in lines:
            if 'data' in line:
                lines.insert(lines.index(line) + 1, f"        'views/{model_name_underscore}_views.xml',\n")
        #
        manifest_file.writelines(lines)

def process_module_command(module_name, force, version, description):
    # Placeholder for processing the model command
    print(f"Creating module {module_name}")

    path = os.getcwd()
    module_path = os.path.join(path, module_name)
    module_exists = os.path.exists(module_path)


    if module_exists:
        print(f"Module {module_name} already exists.")
        if force:
            print(f"Force creating module {module_name}.")
        else:
            print(f"Use --force to overwrite the existing module.")
            return

    # Create the module directory
    os.makedirs(module_path, exist_ok=True)
    # Create the __init__.py file
    init_file_path = os.path.join(module_path, "__init__.py")
    with open(init_file_path, "w") as init_file:
        init_file.write(AARDUG_PY_HEADER)

    # Create the __manifest__.py file
    manifest_file_path = os.path.join(module_path, "__manifest__.py")
    with open(manifest_file_path, "w") as manifest_file:
        manifest_file.write(AARDUG_PY_HEADER)
        manifest_file.write("{\n")
        manifest_file.write(f"    'name': '{module_name}',\n")
        manifest_file.write(f"    'version': '{version}',\n")
        manifest_file.write(f"    'description': '{description if description else ''}',\n")
        manifest_file.write(f"    'category': 'Aardug/Customisations',\n")
        manifest_file.write(f"    'author': 'Aardug',\n")
        manifest_file.write(f"    'website': 'https://www.aardug.nl/',\n")
        manifest_file.write(f"    'depends': [\n")
        manifest_file.write(f"    ],\n")
        manifest_file.write(f"    'data': [\n")
        manifest_file.write(f"    ],\n")
        manifest_file.write("}\n")

    # Add static/description folder and add icon.png
    src_folder_path = os.path.join(module_path, "static", "description")
    if not os.path.exists(src_folder_path):
        print(f"Creating static/description folder in module {module_name}")
        os.makedirs(src_folder_path, exist_ok=True)
    icon_file_path = os.path.join(src_folder_path, "icon.png")

    original_icon_path = Path(__file__).parent / "assets" / "icon.png"
    shutil.copy(original_icon_path, icon_file_path)
    print(f"Icon file created")

def process_wizard_command(module_name, force, wizard_name, inherit, skip_view, non_transient):
    wizard_name += '.wizard'

    print(f"Creating wizard {wizard_name} in module {module_name}")

    path = os.getcwd()
    module_path = os.path.join(path, module_name)
    module_exists = os.path.exists(module_path)

    if not module_exists:
        print(f"Module {module_name} does not exist.")
        print(f"Use command: module to create a new module.")
        return

    wizards_folder_path = os.path.join(module_path, "wizards")
    if not os.path.exists(wizards_folder_path):
        print(f"Creating wizards folder in module {module_name}")
        os.makedirs(wizards_folder_path, exist_ok=True)
        init_file_path = os.path.join(wizards_folder_path, "__init__.py")
        with open(init_file_path, "w") as init_file:
            init_file.write(AARDUG_PY_HEADER)

        #Open main init and add directory
        main_init_file_path = os.path.join(module_path, "__init__.py")
        with open(main_init_file_path, "a") as main_init_file:
            main_init_file.write(f"from . import wizards\n")

    wizard_name_underscore = wizard_name.replace(".", "_")
    wizard_name_capitalized = "".join([str(sub[0].upper())+sub[1:] for sub in wizard_name.split('.')])
    wizard_py_file_path = os.path.join(wizards_folder_path, f"{wizard_name_underscore}.py")

    if os.path.exists(wizard_py_file_path):
        print(f"Wizard {wizard_name} already exists for module {module_name}.")
        if force:
            print(f"Force creating wizard python file {wizard_name} in module {module_name}.")
        else:
            print(f"Use --force to overwrite the existing model.")
            return

    # Create the wizard python file
    with open(wizard_py_file_path, "w") as wizard_py_file:
        wizard_py_file.write(AARDUG_PY_HEADER)
        wizard_py_file.write(f"from odoo import fields, models, api\n")
        wizard_py_file.write(f"\n")
        if non_transient:
            wizard_py_file.write(f"class {wizard_name_capitalized}(models.Model):\n")
        else:
            wizard_py_file.write(f"class {wizard_name_capitalized}(models.TransientModel):\n")

        if not inherit:
            wizard_py_file.write(f"    _name = '{wizard_name}'\n")
            wizard_py_file.write(f"    _description = '{wizard_name}'\n")
        else:
            wizard_py_file.write(f"    _inherit = '{inherit}'\n")
        wizard_py_file.write(f"\n")
        wizard_py_file.write(f"    # Add your fields here\n")

    #Add to the init file
    init_file_path = os.path.join(wizards_folder_path, "__init__.py")

    with open(init_file_path, "a") as init_file:
        init_file.write(f"from . import {wizard_name_underscore}\n")

    if skip_view:
        print(f"Skipping view.")
        return

    wizard_xml_file_path = os.path.join(wizards_folder_path, f"{wizard_name_underscore}_views.xml")

    if os.path.exists(wizard_xml_file_path):
        print(f"View {wizard_name_underscore}_views.xml already exists for wizard {wizard_name}.")
        if force:
            print(f"Force creating view {wizard_name_underscore}_views.xml for wizard {wizard_name}.")
        else:
            print(f"Use --force to overwrite the existing model.")
            return

    view_name = f"{wizard_name}.view.form"
    view_name_underscore = view_name.replace(".", "_")

    # Create the model file
    with open(wizard_xml_file_path, "w"):
        # Create the XML structure
        root = ET.Element("odoo")
        # Add the model name
        model = ET.SubElement(root, "record", id=view_name_underscore)
        model.set("model", "ir.ui.view")
        # Add the view name
        name_tag = ET.SubElement(model, "field", name="name")
        name_tag.text = view_name
        model_tag = ET.SubElement(model, "field", name="model")
        model_tag.text = inherit if inherit else wizard_name
        arch = ET.SubElement(model, "field", name="arch", type="xml")
        sheet = ET.SubElement(arch, "sheet")

        tree = ET.ElementTree(root)
        ET.indent(tree, space="\t", level=0)
        # Write the XML to the file
        tree.write(wizard_xml_file_path, encoding="utf-8", xml_declaration=True, method="xml", short_empty_elements=False)


    #Add to data of the manifest file
    manifest_file_path = os.path.join(module_path, "__manifest__.py")
    with open(manifest_file_path, "r+") as manifest_file:
        lines = manifest_file.readlines()

        # Check if the data section exists
        wizard_view_file_present = any(f"wizards/{wizard_name_underscore}_views.xml" in line for line in lines)

        if wizard_view_file_present:
            print(f"Wizard view {wizard_name_underscore}_views.xml already exists in the manifest file.")
            if force:
                print(f"Force adding wizard view {wizard_name_underscore}_views.xml to the manifest file.")
            else:
                print(f"Use --force to overwrite the existing model.")
                return

        # If the data section exists, add the view file to it
        manifest_file.seek(0)
        manifest_file.truncate(0)  # Clear the file content
        for line in lines:
            if 'data' in line:
                lines.insert(lines.index(line) + 1, f"        'wizards/{wizard_name_underscore}_views.xml',\n")
        #
        manifest_file.writelines(lines)



def get_gui_for_command(command, parser):

    root = tk.Tk()
    root.title(f"aardug-odoo: {command} GUI")

    frame = ttk.Frame(root, padding=20)
    frame.grid(row=0, column=0, sticky="nsew")

    # Extract subparser for the selected command
    subparser = None
    for action in parser._subparsers._actions:
        if isinstance(action, argparse._SubParsersAction):
            subparser = action.choices.get(command)
            break

    if not subparser:
        messagebox.showerror("Error", f"No parser found for command: {command}")
        return

    # Parse known args to use as prefill values
    known_args, _ = parser.parse_known_args()
    prefill_args = vars(known_args)
    prefill_args.pop("gui", None)
    prefill_args.pop("command", None)

    # Create form fields for each argument in the subparser
    entries = {}
    row = 0

    for action in subparser._actions:
        if action.dest in ('help', 'gui', 'command'):
            continue

        label = ttk.Label(frame, text=action.dest)
        label.grid(row=row, column=0, sticky="w", pady=2)

        if isinstance(action, argparse._StoreTrueAction):
            var = tk.BooleanVar(value=prefill_args.get(action.dest, False))
            entry = ttk.Checkbutton(frame, variable=var)
        else:
            var = tk.StringVar(value=prefill_args.get(action.dest, ""))
            if action.dest == "module" and var.get():
                var.set(os.path.basename(var.get()))
            entry = ttk.Entry(frame, textvariable=var)
        print(var)
        print(entry)
        entries[action.dest] = var
        entry.grid(row=row, column=1, sticky="ew", pady=2)
        row += 1

    def on_submit():
        values = {}
        for action in subparser._actions:
            if action.dest in ('help', 'gui', 'command'):
                continue
            widget = entries.get(action.dest)
            if widget is None:
                continue
            else:
                val = widget.get() if isinstance(widget, tk.StringVar) else widget.get()
                values[action.dest] = val

        try:
            module_name = values.get("module")
            name = values.get("name")
            force = values.get("force", False)

            if command == "module":
                # Map argparse dest names to function args
                version = values.get("version", False)
                description = values.get("description", False)

                process_module_command(module_name, force, version, description)

            elif command == "wizard":

                inherit = values.get("inherit")
                skip_view = values.get("skip_view", False)
                non_transient = values.get("non_transient", False)

                process_wizard_command(
                    module_name,
                    force,
                    name,
                    inherit,
                    skip_view,
                    non_transient
                )

            elif command == "model":
                new = values.get("new", False)
                complete = values.get("new", False)

                process_model_command(
                    module_name,
                    force,
                    name,
                    new,
                    complete
                )

            elif command == "view":
                new = values.get("new", False)
                view = values.get("view")

                process_view_command(
                    module_name,
                    force,
                    name,
                    new,
                    view
                )

            elif command == "security":
                process_security_command(
                    module_name,
                    force,
                    name
                )

            elif command == "controller":
                process_controller_command(
                    module_name,
                    force,
                    name
                )

            else:
                messagebox.showerror("Error", f"Unknown command: {command}")
            root.destroy()
        except Exception as e:
            messagebox.showerror("Execution Error", str(e))

    submit_btn = ttk.Button(frame, text="Run", command=on_submit)
    submit_btn.grid(row=row, column=0, columnspan=2, pady=10)

    root.mainloop()
