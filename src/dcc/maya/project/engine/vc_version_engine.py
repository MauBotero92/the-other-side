# ---------------------------------------------------------------------------------------
#
#       TOS Pipeline - Version Up Engine
#
#       Author:     Mauricio Botero
#       Contact:    mauthorn@gmail.com
#
#       Description:
#       Versions up the current Maya scene following the TOS naming conventions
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
    'mbr_egn_version_up_scene',
]

# -------------------------------------------
#
#       Low Level Functions:
#       Version Up Shot
#
# -------------------------------------------

'''
PURPOSE:        Isolate the version digits at the end of the given scene file name and store it in variables.
PROCEDURE:      > Get the indexes of the first digit and the last digit.
                > Slice the version number out of the scene file string and store it in a variable.
                > Save in three different variables each one of the version number.
                > Return the three variables.
ASSUMPTIONS:    None
'''
def mbr_egn_isolate_version_digits(scene_file):

    # Isolate the version indexes in the scene file string
    scene_l_index = scene_file.rfind('_v')
    scene_r_index = scene_file.rfind('_')

    # Isolate the three digits for the version numbers
    scene_v = scene_file[scene_l_index + 2:scene_r_index]
    scene_v_first_str = scene_v[0]
    scene_v_second_str = scene_v[1]
    scene_v_third_str = scene_v[2]

    return scene_v_first_str, scene_v_second_str, scene_v_third_str

'''
PURPOSE:        Version up logic
PROCEDURE:      > Get the start index of the version number
                > If 3rd digit is not 9, version up the 3rd digit and save the new string
                > If 3rd digit is 9 and 2nd digit is not 9, version up 2nd digit and save the new string
                > If 2nd and 3rd digits are 9, version up the first digit and save the new string
                > Slice the first section of the scene file string 
                > Save the new string name by adding the sliced string and the new version plus the subversion reset
                > Build the full string path of the new path as a variable and return it
ASSUMPTIONS:    None
'''
def mbr_egn_version_up_logic(scene_file, scene_path, first_str, second_str, third_str):

    # Get the index of the start of the version number from the scene file
    scene_l_index = scene_file.rfind('_v')

    # Versions up logic
    if third_str != '9':
        third_int = int(third_str)
        third_int += 1
        version_new = f"{first_str}{second_str}{str(third_int)}"

    elif third_str == '9' and second_str != '9':
        second_int = int(second_str)
        second_int += 1
        version_new = f"{first_str}{str(second_int)}0"

    elif third_str == '9' and second_str == '9':
        first_int = int(first_str)
        first_int += 1
        version_new = f"{str(first_int)}00"

    # Rebuild scene file string
    scene_name_sliced = scene_file[:scene_l_index]
    scene_new_name = f"{scene_name_sliced}_v{version_new}_00.ma"
    scene_path_new = f"{scene_path}/{scene_new_name}"

    return scene_path_new, version_new

'''
PURPOSE:        Validate the naming for the version scene file. Raise errors if any rule is broken.
PROCEDURE:      > Declare a variable that stores the base name of the scene file without the extension.
                > If name doesn't have a v character and is followed by three integers, raise a ValueError.
                > If name doesn't have an underscore before the v character, raise a ValueError.
                > If name doesn't have a _ character and a subversion number after the version, raise a Value Error.
ASSUMPTIONS:    None
'''
def mbr_egn_validate_version_scene_name(scene_file):

    name = os.path.splitext(scene_file)[0]

    # Rule 1: Long enough to hold a version and subversion (v001_00)
    if len(name) < 7:
        raise ValueError("Scene file is too short to contain a version.")

    # Rule 2: Has a subversion '_'
    last_uc = name.rfind('_')
    if last_uc == -1:
        raise ValueError('Scene file must end with a subversion, like _00.')

    # Rule 3: Subversion must be two int
    subversion = name[last_uc + 1:]
    if not len(subversion) == 2 or not subversion.isdigit():
        raise ValueError("Subversion must be two digits after the last underscore, like _00.")

    # Rule 4: 'v' character followed by three integers
    version = name[last_uc - 4: last_uc]
    if not version[:1] == 'v' or not version[1:].isdigit() or not len(version) == 4:
        raise ValueError("Version must be a 'v' followed by three digits, like v001_00.")

    # Rule 5: '_' before the v character
    if not name[last_uc - 5:last_uc - 4] == '_':
        raise ValueError("Version must have an underscore before it. like _v001.")

# -------------------------------------------
#
#       Low Level Functions:
#       Messages to User
#
# -------------------------------------------

'''
PURPOSE:        Version Up error message that the user sees in Maya if encounters a filter barrier.
PROCEDURE:      > Use the helper_message_box function to create a critical error passing on a message variable, then
                store it in a variable.
                > Execute the message.
ASSUMPTIONS:    The user wants to execute a critical error.
'''
def mbr_egn_version_error_message(message):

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
PURPOSE:        Versions up the current file
PROCEDURE:      > Try block to allow raising custom errors declared on the validate function.
                > Get the scene path, file, and dir names.
                > Validate the scene with the naming rules.
                > Isolate the version int as str.
                > Execute the version up logic to store the new path and version number on variables.
                > While the new path exists, execute the version up logic until the path doesn't exists.
                > If some of the rules are broken, execute the corresponding error.
                > Execute the save scene command with the new path name
ASSUMPTIONS:    None
'''
def mbr_egn_version_up_scene():

    try:

        # Get the scene path and file names
        scene_full_name, scene_file, scene_dir = mbr_util_get_scene_paths()

        # Check the name before doing anything else
        mbr_egn_validate_version_scene_name(scene_file)

        # Isolate the version integers
        v_first_str, v_second_str, v_third_str = mbr_egn_isolate_version_digits(scene_file)

        # Versions up
        path_new, v_new = mbr_egn_version_up_logic(scene_file, scene_dir, v_first_str, v_second_str, v_third_str)

        # Checks if the new version already exists
        while os.path.exists(path_new):

            # Isolate version digits in separate variables
            scene_v_new_first_str = v_new[0]
            scene_v_new_second_str = v_new[1]
            scene_v_new_third_str = v_new[2]

            # Version up scene path
            path_new, v_new = mbr_egn_version_up_logic(scene_file, scene_dir, scene_v_new_first_str, scene_v_new_second_str, scene_v_new_third_str)

    except ValueError as rule_error:
        mbr_egn_version_error_message(str(rule_error))
        return

    # Save New Scene
    mbr_util_save_new_scene(path_new)