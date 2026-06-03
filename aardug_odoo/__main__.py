import argparse
import sys
import os

from .main import get_gui_for_command, parse_command_line, process_module_command, process_wizard_command, process_view_command, process_model_command, process_security_command, process_controller_command

args = sys.argv

def main():
    gui_mode = False
    if '--gui' in args:
        gui_mode = True

    arguments = parse_command_line(gui=gui_mode)
    arguments_parsed = arguments.parse_args()

    if gui_mode:
        get_gui_for_command(arguments_parsed.command, arguments)
        return

    if arguments_parsed.command == "view":
        process_view_command(arguments_parsed.module, arguments_parsed.force, arguments_parsed.name, arguments_parsed.new, arguments_parsed.view)

    if arguments_parsed.command == "model":
        process_model_command(arguments_parsed.module, arguments_parsed.force, arguments_parsed.name, arguments_parsed.new, arguments_parsed.complete)

    if arguments_parsed.command == "security":
        process_security_command(arguments_parsed.module, arguments_parsed.force, arguments_parsed.name)

    if arguments_parsed.command == "module":
        process_module_command(arguments_parsed.module, arguments_parsed.force, arguments_parsed.version, arguments_parsed.description)

    if arguments_parsed.command == "controller":
        process_controller_command(arguments_parsed.module, arguments_parsed.force, arguments_parsed.name)

    if arguments_parsed.command == "wizard":
        process_wizard_command(arguments_parsed.module, arguments_parsed.force, arguments_parsed.name, arguments_parsed.inherit, arguments_parsed.skip_view, arguments_parsed.non_transient)

if __name__ == "__main__":
    main()