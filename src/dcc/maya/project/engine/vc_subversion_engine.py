# ---------------------------------------------------------------------------------------
#
#       TOS Pipeline - Subversion Up Engine
#
#       Author:     Mauricio Botero
#       Contact:    mauthorn@gmail.com
#
#       Description:
#       Subversions up the current Maya scene following the TOS naming conventions
#
# ---------------------------------------------------------------------------------------

# -------------------------------------
#
#       Import Modules
#
# -------------------------------------

from TOS_Pipeline.src.core.fs_utils import *
from TOS_Pipeline.src.dcc.maya.utils.maya_utils import mbr_util_get_scene_paths, mbr_util_save_new_scene
from TOS_Pipeline.src.dcc.maya.utils.qt_helpers import mbr_helper_message_box

import os

# -------------------------------------------
#
#       Export Config
#
# -------------------------------------------

__all__ = [
    'mbr_egn_subversion_up_scene',
]

# -------------------------------------------
#
#       Low Level Functions:
#       Subversion Up
#
# -------------------------------------------

'''
PURPOSE:        Isolate subversion digits at the end of the given scene file name and store it in a variable.
PROCEDURE:      > Get the last underscore character index in the given scene file string.
                > Slice the subversion numbers using the underscore variable.
                > Declare variables for the first and the second characters on the sliced variable.
                > Return the latest variables.
ASSUMPTIONS:    None
'''
def mbr_egn_isolate_subversion_digits(scene_file):

    scene_uc_index = scene_file.rfind('_')
    scene_sv = scene_file[scene_uc_index + 1:-3]
    scene_sv_first_str, scene_sv_second_str = scene_sv[0], scene_sv[1]

    return scene_sv_first_str, scene_sv_second_str

'''
PURPOSE:        Logic of the subversion up feature.
PROCEDURE:      > Get the last underscore character index in the given scene file string and store it in a variable
                > If the second character is not '9', convert the second character to an int, add 1, and declare a 
                subversion_new variable combining the first character str with the second character int.
                > If the second character is '9', convert the first character to an int, add 1, and declare a
                subversion_new variable combining the first character int with a '0'.
                > Rebuild the scene file string by slicing the scene file, except the underscore and the old subversion
                number, and declaring a new variable with a new path with the new subversion number.
                > Return the new scene path, and the subversion number.
ASSUMPTIONS:    None
'''
def mbr_egn_subversion_up_logic(scene_file, scene_path, first_str, second_str):

    scene_uc_index = scene_file.rfind('_')

    # Subversion up logic
    if second_str != '9':
        second_int = int(second_str)
        second_int += 1
        subversion_new = f"{first_str}{str(second_int)}"

    elif second_str == '9':
        first_int = int(first_str)
        first_int += 1
        subversion_new = f"{str(first_int)}0"

    # Rebuild scene file string
    scene_name_sliced = scene_file[:scene_uc_index]
    scene_new_name = f"{scene_name_sliced}_{subversion_new}.ma"
    scene_path_new = f"{scene_path}/{scene_new_name}"

    return scene_path_new, subversion_new

'''
PURPOSE:        Validate the naming for the subversion scene file. Raise errors if any rule is broken.
PROCEDURE:      > Declare a variable that stores the base name of the scene file without the extension.
                > If name ends with an integer, raise a ValueError.
                > If name doesn't have an underscore before the subversion number, raise a ValueError.
                > If name doesn't has a version number before the subversion number, raise a ValueError.
ASSUMPTIONS:    None
'''
def mbr_egn_validate_subversion_scene_name(scene_file):

    name = os.path.splitext(scene_file)[0]

    # Rule 1: Ends with an integer
    if not name[-2].isdigit():
        raise ValueError("Scene file name must end with a two-digit subversion, like 01")

    # Rule 2: Underscore before the subversion
    if name[-3] != '_':
        raise ValueError('Subversion must have an underscore before it.')

    # Rule 3: Has a version number
    if name[-8:-6] != '_v' or not name[-6:-3].isdigit():
        raise ValueError('Scene file name is missing a version number before the subversion like _v001.')

# -------------------------------------------
#
#       Low Level Functions:
#       Messages to User
#
# -------------------------------------------

'''
PURPOSE:        Subversion Up error message that the user sees in Maya if encounters a filter barrier.
PROCEDURE:      > Use the helper_message_box function to create a critical error passing on a message variable, then
                store it in a variable.
                > Execute the message.
ASSUMPTIONS:    The user wants to execute a critical error.
'''
def mbr_egn_subversion_error_message(message):

    error_msg = mbr_helper_message_box(
        'Error',
        message,
        type='critical',
    )
    error_msg.exec()

# -------------------------------------------
#
#       Engine Functions
#
# -------------------------------------------

'''
PURPOSE:        Subversions up the current file.
PROCEDURE:      > Try block to allow raising custom errors declared on the validate function.
                > Get the scene path, file, and dir names.
                > Validate the scene with the naming rules.
                > Isolate the subversion int as str.
                > Execute the subversion up logic to store the new path and subversion number on variables.
                > While the new path exists, execute the subversion up logic until the path doesn't exists.
                > If some of the rules are broken, execute the corresponding error.
                > Execute the save scene command with the new path name.
ASSUMPTIONS:    None
'''
def mbr_egn_subversion_up_scene():

    try:

        # Get the scene path and file names
        scene_full_name, scene_file, scene_dir = mbr_util_get_scene_paths()

        # Check the name before doing anything else
        mbr_egn_validate_subversion_scene_name(scene_file)

        # Isolate the subversion integers
        sv_first_str, sv_second_str = mbr_egn_isolate_subversion_digits(scene_file)

        # Subversions up
        path_new, sv_new = mbr_egn_subversion_up_logic(scene_file, scene_dir, sv_first_str, sv_second_str)

        # Checks if the new subversion already exists
        while os.path.exists(path_new):

            # Isolate subversion digits in separate variables
            sv_first_str = sv_new[0]
            sv_second_str = sv_new[1]

            # Subversion up scene path
            path_new, sv_new = mbr_egn_subversion_up_logic(scene_file, scene_dir, sv_first_str, sv_second_str)

    except ValueError as rule_error:
        mbr_egn_subversion_error_message(rule_error)
        return

    # Save the scene with the new name
    mbr_util_save_new_scene(path_new)