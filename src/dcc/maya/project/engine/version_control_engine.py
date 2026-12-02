# -------------------------------------
#
#       Import Modules
#
# -------------------------------------

from TOS_Pipeline.src.core.fs_utils import *
from TOS_Pipeline.src.dcc.maya.utils.maya_utils import mbr_util_get_scene_paths, mbr_util_save_new_scene
from TOS_Pipeline.src.dcc.maya.utils.qt_helpers import mbr_helper_message_box

import os
import maya.cmds as cmds

# -------------------------------------------
#
#       Export Config
#
# -------------------------------------------

__all__ = [
    'mbr_egn_version_up_scene',
    'mbr_egn_subversion_up_scene',
    'mbr_egn_publish_scene'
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

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_isolate_subversion_digits(scene_file):

    scene_uc_index = scene_file.rfind('_')
    scene_sv = scene_file[scene_uc_index + 1:-3]
    scene_sv_first_str, scene_sv_second_str = scene_sv[0], scene_sv[1]

    return scene_sv_first_str, scene_sv_second_str

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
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

'''
PURPOSE:        Subversions up the current file
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_subversion_up_scene():

    # Get the scene path and file names and isolate version digits
    scene_full_name, scene_file_name, scene_path_name = mbr_util_get_scene_paths()

    # Naming Convention Check Guard
    naming_layout_sample = 'T400_000_Layout_v001_00'
    naming_anim_sample = 'T400_000_Animation_v001_00'
    naming_lighting_sample = 'T400_000_Lighting_v001_00'

    naming_layout_length = len(naming_layout_sample)
    naming_anim_length = len(naming_anim_sample)
    naming_lighting_length = len(naming_lighting_sample)

    # Guard check for regular files
    if scene_file_name[0] != 'T':
        # Message Box - Warns the user that the current file doesn't follow the short naming convention
        warning_msg = mbr_helper_message_box('Warning',
                               "Your scene doesn't follow the naming conventions. You would like to save a copy with the naming conventions?",
                               type='question')

        warning_msg_accept_btn = warning_msg.addButton('Yes', wdg.QMessageBox.AcceptRole)
        warning_msg_decline_btn = warning_msg.addButton('No', wdg.QMessageBox.RejectRole)

        warning_msg.exec()
        warning_msg_clicked = warning_msg.clickedButton()

        if warning_msg_clicked == warning_msg_accept_btn:
            # Saves the file following the new naming conventions
            if 'layout' in scene_full_name:
                if len(scene_file_name[:-3]) != naming_layout_length:
                    if not scene_file_name[:-3].endswith('_00'):
                        new_version_path = f"{scene_path_name}/{scene_file_name[:-3]}_00.ma"
                        mbr_util_save_new_scene(new_version_path)

                        # Re-assign variables
                        scene_full_name, scene_file_name, scene_path_name = mbr_util_get_scene_paths()
                        return

            if 'anim' in scene_full_name:
                if len(sceme_file_name[:-3]) != naming_anim_length:
                    if not scene_file_name[:-3].endswith('_00'):
                        new_version_path = f"{scene_path_name}/{scene_file_name[:-3]}_00.ma"
                        mbr_util_save_new_scene(new_version_path)

                        # Re-assign variables
                        scene_full_name, scene_file_name, scene_path_name = mbr_util_get_scene_paths()
                        return

            if 'shading' in scene_full_name:
                if len(scene_file_name[:-3]) != naming_lighting_length:
                    if not scene_file_name[:-3].endswith('_00'):
                        new_version_path = f"{scene_path_name}/{scene_file_name[:-3]}_00.ma"
                        mbr_util_save_new_scene(new_version_path)

                        # Re-assign variables
                        scene_full_name, scene_file_name, scene_path_name = mbr_util_get_scene_paths()
                        return

        elif warning_msg_clicked == warning_msg_decline_btn:
            return

    # Isolate the subversion integers
    scene_file_sv_first_str, scene_file_sv_second_str = mbr_egn_isolate_subversion_digits(scene_file_name)

    # Subversions up
    scene_path_new, scene_file_sv_new = mbr_egn_subversion_up_logic(scene_file_name, scene_path_name, scene_file_sv_first_str, scene_file_sv_second_str)

    while os.path.exists(scene_path_new):

        # Isolate version digits in separate variables
        scene_file_sv_first_str = scene_file_sv_new[0]
        scene_file_sv_second_str = scene_file_sv_new[1]

        # Checks if the new subversion already exists
        scene_path_new, scene_file_sv_new = mbr_egn_subversion_up_logic(scene_file_name, scene_path_name, scene_file_sv_first_str, scene_file_sv_second_str)

    # Save the scene with the new name
    mbr_util_save_new_scene(scene_path_new)

'''
PURPOSE:        Publish the current file
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_publish_scene():

    # Get the scene path and file names and isolate version digits
    scene_full_name, scene_file_name, scene_path_name = mbr_util_get_scene_paths()

    scene_shot_folder = scene_path_name.rsplit('/', 1)[0]
    shot_number = os.path.basename(scene_shot_folder)
    shot_number_upper_case = shot_number.upper()

    published_shot_name = f"{scene_shot_folder}/{shot_number_upper_case}.ma"
    files_in_current_shot_folder = mbr_util_list_directory_contents(scene_shot_folder, content_type='files')

    last_sep_index = published_shot_name.rfind('/')
    published_shot_name_sliced = published_shot_name[last_sep_index + 1:]

    # Checks on the option 'Ignore Hidden in Outliner' in the Display menu (Outliner)
    for panel in cmds.getPanel(type='outlinerPanel') or []:
        editor = cmds.outlinerPanel(panel, q=True, outlinerEditor=True)
        cmds.outlinerEditor(editor, e=True, ignoreHiddenAttribute=True)

    # Creates a list of the top level nodes and the extra nodes that are different from the default nulls
    null_list = ['CAM', 'CHAR', 'CRE', 'PROPS', 'SET', 'MISC', 'LIGHTS', 'VEH', 'VFX']
    default_cams = {'persp', 'top', 'front', 'side'}
    top_nodes = [node for node in cmds.ls(assemblies=True) if node not in default_cams]
    extra_nodes = [node for node in top_nodes if node not in null_list]

    # Creates a list for the unloaded references
    ref_nodes = [ref for ref in cmds.ls(type='reference') if
                 not ref.endswith(('sharedReferenceNode', '_UNKNOWN_REF_NODE_'))]

    for ref in ref_nodes:
        try:
            cmds.referenceQuery(ref, filename=True)
        except RuntimeError:
            cmds.lockNode(ref, lock=False)
            cmds.delete(ref)

    ref_nodes = [ref for ref in cmds.ls(type='reference') if
                 not ref.endswith(('sharedReferenceNode', '_UNKNOWN_REF_NODE_'))]

    ref_unloaded = [ref for ref in ref_nodes if not cmds.referenceQuery(ref, isLoaded=True)]

    # Creates a list with the animation layers in the scene
    anim_layers = cmds.ls(type='animLayer')

    # Creates a list with all the constraints in the scene that are not referenced
    constraints = [cons for cons in cmds.ls(type='constraint') if not cmds.referenceQuery(cons, isNodeReferenced=True)]

    # Check Guard if the outliner only have the nulls of the nulls_list as the top level nodes
    if extra_nodes:
        error_msg = mbr_helper_message_box('ERROR: Outliner is not clean.',
                                           'Please check that all the nodes are within the shot tree organization nulls.',
                                           type='critical')
        error_msg.exec()

    # Check Guard if there are unloaded reference nodes in the scene
    elif ref_unloaded:
        error_msg = mbr_helper_message_box('ERROR: There are unloaded reference nodes in the scene.',
                                           'Please remove the reference nodes through the Outliner or the Reference Editor.',
                                           type='critical')
        error_msg.exec()

    # Check Guard if the current file is a Maya Binary
    elif scene_file_name.endswith('.mb'):
        error_msg = mbr_helper_message_box('ERROR: The file must be a Maya ASCII (.ma) and not a Maya Binary (.mb).',
                                           'Please save the current file as a new version as a Maya ASCII (.ma)',
                                           type='critical')
        error_msg.exec()

    # Check Guard if there are any animation layer other than the Base Animation
    elif len(anim_layers) > 1:
        error_msg = mbr_helper_message_box('ERROR: There are animation layers that are not baked into the Base Animation layer.',
                                           'Please merge any animation layer to the Base Animation layer.',
                                           type='critical')
        error_msg.exec()

    # Check Guard if there are any constraints in the scene
    elif constraints:
        error_msg = mbr_helper_message_box('ERROR: There are unbaked non-referenced constraints in the scene.',
                                           'Please bake all the constraints that were used through layout/animation.')
        error_msg.exec()

    else:
        # Save file copy
        if published_shot_name_sliced in files_in_current_shot_folder:
            publish_response = cmds.confirmDialog(
                m='WARNING: There is already a published shot, do you want to overwrite it?', b=['Yes', 'No', 'Exit'])

            if publish_response == 'Yes':
                # Publish shot
                cmds.file(rename=f"{scene_shot_folder}/{shot_number_upper_case}.ma")
                cmds.file(save=True)

                # Return to session
                cmds.file(rename=f"{scene_path_name}/{scene_file_name}")
                cmds.file(save=True)

                cmds.confirmDialog(m='Shot published successfully!')

            else:
                cmds.confirmDialog(m='Operation Cancelled')
                return

        else:
            # Publish shot
            cmds.file(rename=f"{scene_shot_folder}/{shot_number_upper_case}.ma")
            cmds.file(save=True)

            # Return to session
            cmds.file(rename=f"{scene_path_name}/{scene_file_name}")
            cmds.file(save=True)

            cmds.confirmDialog(m='Shot published successfully!')