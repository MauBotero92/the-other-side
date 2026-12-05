# ---------------------------------------------------------------------------------------
#
#       TOS Pipeline - Publish Shot Engine
#
#       Author:     Mauricio Botero
#       Contact:    mauthorn@gmail.com
#
#       Description:
#       Publish shot to the top level of the shot folder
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
import maya.cmds as cmds

# -------------------------------------------
#
#       Export Config
#
# -------------------------------------------

__all__ = [
    'mbr_egn_publish_scene'
]

# -------------------------------------------
#
#       Low Level Functions:
#       Publish Rules
#
# -------------------------------------------

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_get_extra_nodes_in_outliner():

    cur_outliner = cmds.getPanel(type='outlinerPanel')

    # Checks on the option 'Ignore Hidden in Outliner' in the Display menu (Outliner)
    for panel in cur_outliner or []:
        outliner_editor = cmds.outlinerPanel(panel, q=True, outlinerEditor=True)
        cmds.outlinerEditor(outliner_editor, e=True, ignoreHiddenAttribute=True)

    # Creates a list of the top level nodes and the extra nodes that are different from the default nulls
    null_list = ['CAM', 'CHAR', 'CRE', 'PROPS', 'SET', 'MISC', 'LIGHTS', 'VEH', 'VFX']
    default_cams = {'persp', 'top', 'front', 'side'}
    top_nodes = [node for node in cmds.ls(assemblies=True) if node not in default_cams]
    extra_nodes = [node for node in top_nodes if node not in null_list]

    return extra_nodes

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_get_unloaded_references():
    all_refs = cmds.ls(type='reference')

    # Creates a list for the reference nodes excluding the default ones that Maya creates
    ref_nodes = [ref for ref in all_refs if not ref.endswith(('sharedReferenceNode', '_UNKNOWN_REF_NODE_'))]

    # Loops through the list and deletes any reference node that doesn't have a file connected to it
    for ref in ref_nodes:
        try:
            cmds.referenceQuery(ref, filename=True)
        except RuntimeError:
            cmds.lockNode(ref, lock=False)
            cmds.delete(ref)

    # Recreates the list for the reference nodes excluding the default ones that Maya creates
    ref_nodes = [ref for ref in all_refs if not ref.endswith(('sharedReferenceNode', '_UNKNOWN_REF_NODE_'))]

    # Creates a list with the unloaded reference nodes
    ref_unloaded = [ref for ref in ref_nodes if not cmds.referenceQuery(ref, isLoaded=True)]

    return ref_unloaded


# -------------------------------------------
#
#       Low Level Functions:
#       Publish Scene
#
# -------------------------------------------

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_get_shot_folder_and_name(scene_path):

    # Get the directory where the current file lives in
    shot_dir = scene_path.rsplit('/', 1)[0]

    # Get the current file name (in upper case)
    shot_number = os.path.basename(shot_dir).upper()

    return shot_dir, shot_number

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_get_pub_list(shot_dir):

    # Get current files in shot folder to compare with the string that is being built
    files_in_folder = mbr_util_list_directory_contents(shot_dir, content_type='files')

    return files_in_folder

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_get_pub_file(shot_dir, shot_number):

    # Build the string for publish shot path
    pub_shot_path = f"{shot_dir}/{shot_number}.ma"

    # Build the published shot file name
    last_sep_index = pub_shot_path.rfind('/')
    pub_shot_file = pub_shot_path[last_sep_index + 1:]

    return pub_shot_file, pub_shot_path

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_validate_scene_for_publish(scene_file):

    # Get extra nodes in the outliner
    extra_nodes = mbr_egn_get_extra_nodes_in_outliner()

    # Get unloaded reference nodes in the scene
    ref_unloaded = mbr_egn_get_unloaded_references()

    # Get non-referenced constraints
    constraints = [cons for cons in cmds.ls(type='constraint') if not cmds.referenceQuery(cons, isNodeReferenced=True)]

    # Rule 1: The outliner only have the nulls of the nulls_list as the top level nodes
    if extra_nodes:
        raise ValueError("ERROR: Outliner is not clean.\n"
                         "Please check that all the nodes are within the shot tree organization nulls.")

    # Rule 2: There are unloaded reference nodes in the scene
    elif ref_unloaded:
        raise ValueError("ERROR: There are unloaded reference nodes in the scene.\n"
                         "Please remove the reference nodes through the Outliner or the Reference Editor.")

    # Rule 3: Current file is a Maya Binary
    elif scene_file.endswith('.mb'):
        raise ValueError("ERROR: The file must be a Maya ASCII (.ma) and not a Maya Binary (.mb).\n"
                         "Please save the current file as a Maya ASCII (.ma).")

    # Rule 4: There are animation layers other than the Base Animation layer
    elif len(cmds.ls(type='animLayer')) > 1:
        raise ValueError("ERROR: There are animation layers that are not baked into the Base Animation layer.\n"
                         "Please merge any animation layer to the Base Animation layer.")

    # Rule 5: There are any non-referenced constraints in the scene
    elif constraints:
        raise ValueError("ERROR: There are unbaked non-referenced constraints in the scene.\n"
                         "Please bake all the constraints that were used through layout/animation.")

# -------------------------------------------
#
#       Low Level Functions:
#       Messages to User
#
# -------------------------------------------

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_publish_confirmation_message(message):

    success_msg = mbr_helper_message_box(
        'Success',
        message,
        type='information'
    )
    success_msg.exec()

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_publish_error_message(message):

    error_msg = mbr_helper_message_box(
        'Error',
        message,
        type='critical',
    )
    error_msg.exec()

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_publish_warning_message(message):

    warning_msg, warning_actions = mbr_helper_message_box(
        'Warning',
        message,
        type='question',
        options=True,
        roles=['Yes', 'No']
    )

    yes_action = warning_actions[0]
    no_action = warning_actions[1]

    warning_msg.exec()
    warning_msg_clicked = warning_msg.clickedButton()

    return yes_action, no_action, warning_msg_clicked

# -------------------------------------------
#
#       Engine Functions
#
# -------------------------------------------

'''
PURPOSE:        Publish the current file
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_publish_scene():

    try:

        # Get the scene path and file names and isolate version digits
        scene_full_name, scene_file_name, scene_path_name = mbr_util_get_scene_paths()

        # Get the directory where the current file lives and the shot number in upper case
        shot_dir, shot_number = mbr_egn_get_shot_folder_and_name(scene_path_name)

        # Get the actual files that live in the shot directory
        files_in_dir = mbr_egn_get_pub_list(shot_dir)

        # Build the published shot file string that needs to be compared with the files_in_dir
        pub_shot_file, pub_shot_path = mbr_egn_get_pub_file(shot_dir, shot_number)

        # # Validate scene for publish
        mbr_egn_validate_scene_for_publish(scene_file_name)

        # Save file copy
        if pub_shot_file in files_in_dir:
            yes_action, no_action, msg_clicked = mbr_egn_publish_warning_message('There is already a published shot, do you want to overwrite it?')

            if msg_clicked == yes_action:

                # Publish shot and return to old session
                mbr_util_save_new_scene(pub_shot_path, replace=False)
                mbr_egn_publish_confirmation_message('Shot published successfully!')

            else:
                mbr_egn_publish_confirmation_message('Operation Cancelled.')
                return

        else:
            # Publish shot and return to old session
            mbr_util_save_new_scene(pub_shot_path, replace=False)
            mbr_egn_publish_confirmation_message('Shot published successfully!')

    except ValueError as rule_error:
        mbr_egn_publish_error_message(str(rule_error))
        return