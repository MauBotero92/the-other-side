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
#       Low Level Functions
#
# -------------------------------------------

'''
PURPOSE:        Isolate the three digits of the version number
PROCEDURE:      > Find the indexes of the first digit and the last digit
                > Slice the version number out of the scene file string and store it in a variable
                > Save in three different variables each one of the version number
ASSUMPTIONS:    None
'''
def mbr_egn_isolate_version_digits(scene_file):

    # Isolate the version indexes in the scene file string
    scene_file_l_index = scene_file.find('_', 9)
    scene_file_r_index = scene_file.rfind('_')

    # Isolate the three digits for the version numbers
    scene_file_v = scene_file[scene_file_l_index + 2:scene_file_r_index]
    scene_file_v_first_str = scene_file_v[0]
    scene_file_v_second_str = scene_file_v[1]
    scene_file_v_third_str = scene_file_v[2]

    return scene_file_v_first_str, scene_file_v_second_str, scene_file_v_third_str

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

    # Isolate the index of the start of the version number from the scene file
    version_l_index = scene_file.find('_', 9)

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
    scene_name_sliced = scene_file[:version_l_index]
    scene_new_name = f"{scene_name_sliced}_v{version_new}_00.ma"
    scene_path_new = f"{scene_path}/{scene_new_name}"

    return scene_path_new, version_new

# -------------------------------------------
#
#       Engine Functions
#
# -------------------------------------------

'''
PURPOSE:        Versions up the current file
PROCEDURE:      > Declare variables to get the scene full path, file name, and path name
                > Isolate the version integers of the scene file name
                > If the scene file version 3rd digit is not equal to 9, version up only the 3rd integer
                > If the scene file version 3rd digit is equal to 0 and the 2nd digit is not equal to 9, version up the
                2nd digit and reset the 3rd to zero
                > If both the scene file version 2nd and 3rd digits are 9, reset the 2nd and 3rd digits to 0 and version
                up the 1st digit
                > Rebuild the scene file string with the new version and 00 as a subversion
                > While the new path exists already on the computer, apply the same version up logic until it hits
                a path that doesn't exists
                > Save old scene, rename scene to new path, and save new scene
ASSUMPTIONS:    None
'''
def mbr_egn_version_up_scene():

    # Get the scene path and file names and isolate version digits
    scene_full_name, scene_file_name, scene_path_name = mbr_util_get_scene_paths()
    scene_file_v_first_str, scene_file_v_second_str, scene_file_v_third_str = mbr_egn_isolate_version_digits(scene_file_name)

    # Versioned up scene path
    scene_path_new, version_new = mbr_egn_version_up_logic(scene_file, scene_path, scene_file_v_first_str, scene_file_v_second_str, scene_file_v_third_str)

    # Checks if the new version already exists
    while os.path.exists(scene_path_new):

        # Isolate version digits in separate variables
        scene_v_new_first_str = version_new[0]
        scene_v_new_second_str = version_new[1]
        scene_v_new_third_str = version_new[2]

        # Version up scene path
        scene_path_new, version_new = mbr_egn_version_up_logic(scene_file, scene_path, scene_v_new_first_str, scene_v_new_second_str, scene_v_new_third_str)

    # Save New Scene
    mbr_util_save_new_scene(scene_path_new)