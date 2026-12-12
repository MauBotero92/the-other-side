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
PURPOSE:        Get the extra nodes in the Outliner and return it. 
PROCEDURE:      > Create a variable to store which panel of the Outliner is the one that is being used in the session.
                > Checks On the option 'Ignore Hidden in Outliner' in the Outliner/Display menu.
                > Declare a list variable with all the null group names.
                > Declare a set variable with all the default cameras that comes in any Maya session.
                > Declare a list of all the nodes on the Outliner that are not parented to anything, except from the
                default cameras.
                > Declare a list of all the extra nodes that are on the scene. It compares the items on top_nodes and
                in null_list, and if there is one that is not in the null_list, it adds it on the extra_nodes list.
                > Return the extra_nodes variable.
ASSUMPTIONS:    None.
'''
def mbr_egn_get_extra_nodes_in_outliner():

    cur_outliner = cmds.getPanel(type='outlinerPanel')

    # Checks on the option 'Ignore Hidden in Outliner' in the Display menu (Outliner)
    for panel in cur_outliner or []:
        outliner_editor = cmds.outlinerPanel(panel, q=True, outlinerEditor=True)
        cmds.outlinerEditor(outliner_editor, e=True, ignoreHiddenAttribute=True)

    # Creates a list of the top level nodes and the extra nodes that are different from the default nulls
    null_list = ['CAM', 'CHAR', 'CRE', 'PROPS', 'SET', 'MISC', 'LIGHTS', 'VEH', 'FX']
    default_cams = {'persp', 'top', 'front', 'side'}
    top_nodes = [node for node in cmds.ls(assemblies=True) if node not in default_cams]
    extra_nodes = [node for node in top_nodes if node not in null_list]

    return extra_nodes

'''
PURPOSE:        Get the unloaded references in the scene.
PROCEDURE:      > Declare a variable with all the references in the scene (loaded and unloaded).
                > Creates a ref_nodes list for the reference nodes excluding the default ones that Maya creates in every 
                session.
                > Loops through the ref_nodes list and deletes any node that doesn't have a file connected to it. For 
                any ref in the ref_nodes list, try to get the filename that is connected to the ref node. If it fails,
                unlock the node and delete it.
                > Declare the same ref_nodes list and add all the reference nodes excluding again the default ones
                that Maya creates in every session.
                > Declare a list with all unloaded reference nodes in the session.
                > Return the ref_unloaded variable.
ASSUMPTIONS:    None.
'''
def mbr_egn_get_unloaded_references():

    all_refs = cmds.ls(type='reference')

    # Creates a list for the reference nodes excluding the default ones that Maya creates
    ref_nodes = [ref for ref in all_refs
                 if not ref.endswith(('sharedReferenceNode', '_UNKNOWN_REF_NODE_'))
                 and not cmds.referenceQuery(ref, isNodeReferenced=True)]

    # Loops through the list and deletes any reference node that doesn't have a file connected to it
    for ref in ref_nodes:
        try:
            cmds.referenceQuery(ref, filename=True)
        except RuntimeError:
            cmds.lockNode(ref, lock=False)
            cmds.delete(ref)

    # Recreates the list for the reference nodes excluding the default ones that Maya creates
    all_refs = cmds.ls(type='reference')
    ref_nodes = [ref for ref in all_refs
                 if not ref.endswith(('sharedReferenceNode', '_UNKNOWN_REF_NODE_'))
                 and not cmds.referenceQuery(ref, isNodeReferenced=True)]

    # Creates a list with the unloaded reference nodes
    ref_unloaded = [ref for ref in ref_nodes if not cmds.referenceQuery(ref, isLoaded=True)]

    return ref_unloaded

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_egn_get_camera_transforms():

    # Get all camera shape nodes in the scene excluding the startup cameras that comes in every Maya session
    user_cam_shapes = [cam for cam in cmds.ls(type='camera') if not cmds.camera(cam, q=True, startupCamera=True)]

    # Get the transform nodes of the user cameras
    user_cam_transforms = cmds.listRelatives(user_cam_shapes, parent=True) or []

    return user_cam_transforms

# -------------------------------------------
#
#       Low Level Functions:
#       Publish Scene
#
# -------------------------------------------

'''
PURPOSE:        Get the shot folder and name for a given scene path.
PROCEDURE:      > Split the last level in a list of two (the absolute path without the last level, and the last level), 
                and declare a variable to store the first item in it, leaving the last level behind.
                > Get the basename of the shot_dir variable (potentially the shot number), and re-write it in upper case.
                Then store it in a variable.
                > Return both the shot_dir, and shot_number variables to return the directory and the shot number
                strings.
ASSUMPTIONS:    The scene path variable needs to be within this path pattern 'P:/...Sequences/TSeq/TShot/dept'.
'''
def mbr_egn_get_shot_folder_and_name(scene_path):

    # Get the directory where the current file lives in
    shot_dir = scene_path.rsplit('/', 1)[0]

    # Get the current file name (in upper case)
    shot_number = os.path.basename(shot_dir).upper()

    return shot_dir, shot_number

'''
PURPOSE:        Get the files in the given shot directory
PROCEDURE:      > Declare a list and use the util_list_directory_contents to add every file that is within the given
                directory.
                > Return the files_in_folder variable.
ASSUMPTIONS:    The given directory needs to have this path pattern 'P:/...Sequences/TSeq/TShot'.
'''
def mbr_egn_get_pub_list(shot_dir):

    # Get current files in shot folder to compare with the string that is being built
    files_in_folder = mbr_util_list_directory_contents(shot_dir, content_type='files')

    return files_in_folder

'''
PURPOSE:        Build the publish file name string. 
PROCEDURE:      > Declare a string with the given shot_dir and shot_number, and build an f-string with it. This would
                be the directory and shot number of the opened file.
                > Declare a variable to get the index of the last '/' character.
                > Declare a variable to build a new string slicing the string of the pub_shot_path variable (declared
                at first). The resulting string should be the shot number, which should be the last level of the 
                pub_shot_path variable.
                > Return the pub_shot_file, and the pub_shot_path variables.
ASSUMPTIONS:    The shot_dir needs to follow this pattern: 'P:/...Sequences/TSeq/TShot'.
                The shot_number needs to follow this pattern: 'T000_000.ma'.
'''
def mbr_egn_get_pub_file(shot_dir, shot_number):

    # Build the string for publish shot path
    pub_shot_path = f"{shot_dir}/{shot_number}.ma"

    # Build the published shot file name
    last_sep_index = pub_shot_path.rfind('/')
    pub_shot_file = pub_shot_path[last_sep_index + 1:]

    return pub_shot_file, pub_shot_path

'''
PURPOSE:        Validate the publish process and raise a critical error indicating to the user what to do in order
                to publish the shot properly for the next department.
PROCEDURE:      > Declare a variable to get the extra nodes in the Outliner using the function egn_get_extra_nodes_in_outliner.
                > Declare a variable to get the unloaded reference nodes by using the function egn_get_unloaded_references.
                > Declare a variable to get the constraints nodes that are not referenced nodes.
                > If department is anim, run guard check for anim. But if department is layout, run guard check for layout.
                Else, raise an error saying that the file is not in the right folder.
                > If the outliner have nodes other than the null groups as top level nodes, raise a ValueError.
                > If there are unloaded reference nodes in the scene, raise a ValueError.
                > If the current file is a Maya Binary, raise a ValueError.
                > If there are animation layers in the scene other than the BaseAnimation layer, raise a ValueError.
                > If there are non-referenced constraints in the scene, raise a ValueError.
ASSUMPTIONS:    The scene file is the current file that is open in the Maya session.
'''
def mbr_egn_validate_scene_for_publish(scene_file, scene_path):

    # Gets the department of the file, which should be either anim or layout
    dept = scene_path.rsplit('/', 1)[-1]

    # Get extra nodes in the outliner
    extra_nodes = mbr_egn_get_extra_nodes_in_outliner()

    # Get unloaded reference nodes in the scene
    ref_unloaded = mbr_egn_get_unloaded_references()

    # Get non-referenced constraints
    constraints = [cons for cons in cmds.ls(type='constraint') if not cmds.referenceQuery(cons, isNodeReferenced=True)]

    # Get the user cameras in the scene
    user_cams = mbr_egn_get_camera_transforms()

    # Checks which department the publishing is being made from
    if dept == 'anim':
        # Rule 1: The outliner only have the nulls of the nulls_list as the top level nodes
        if extra_nodes:
            raise ValueError("ERROR: Outliner is not clean.\n"
                             "Please check that all the nodes are within the shot tree organization nulls.\n\n"
                             "The allowed nulls on the scene are:\n"
                             "CAM\nCHAR\nCRE\nPROPS\nSET\nMISC\nLIGHTS\nVEH\nFX.\n\n"
                             "Use the Shot Tree tool to create the nulls if creating them is needed.\n"
                             "Move the nulls that are not in this list to one that is allowed.")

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

    elif dept == 'layout':
        # Rule 1: The outliner only have the nulls of the nulls_list as the top level nodes
        if extra_nodes:
            raise ValueError("ERROR: Outliner is not clean.\n"
                             "Please check that all the nodes are within the shot tree organization nulls.\n\n"
                             "The allowed nulls on the scene are:\n"
                             "CAM\nCHAR\nCRE\nPROPS\nSET\nMISC\nLIGHTS\nVEH\nFX.\n\n"
                             "Use the Shot Tree tool to create the nulls if creating them is needed.\n"
                             "Move the nulls that are not in this list to one that is allowed.")

        # Rule 2: There are unloaded reference nodes in the scene
        elif ref_unloaded:
            raise ValueError("ERROR: There are unloaded reference nodes in the scene.\n"
                             "Please remove the reference nodes through the Outliner or the Reference Editor.")

        # Rule 3: Current file is a Maya Binary
        elif scene_file.endswith('.mb'):
            raise ValueError("ERROR: The file must be a Maya ASCII (.ma) and not a Maya Binary (.mb).\n"
                             "Please save the current file as a Maya ASCII (.ma).")

        # Rule 4: There is only one camera in the scene
        elif len(user_cams) != 1:
            raise ValueError('ERROR: There are more or less than one camera on the scene.\n '
                             'If there is no camera in the scene, create one. If there are more than one camera, delete\n'
                             'the ones which are not being used.')

    else:
        raise ValueError('ERROR: Your scene is not saved on the right path. Resave your scene either on the\n'
                         '"anim" or "layout" shot folder.')

# -------------------------------------------
#
#       Low Level Functions:
#       Messages to User
#
# -------------------------------------------

'''
PURPOSE:        Publish confirmation message to indicate the user the publish was successful.
PROCEDURE:      > Use the helper_message_box function to create an information message passing on a message variable, then
                store it in a variable.
                > Execute the message.
ASSUMPTIONS:    The message is informational and not a question or an error.
'''
def mbr_egn_publish_confirmation_message(message):

    success_msg = mbr_helper_message_box(
        'Success',
        message,
        type='information'
    )
    success_msg.exec()

'''
PURPOSE:        Publish error message to indicate when the user is violating one of the publish rules.
PROCEDURE:      > Use the helper_message_box function to create a critical message passing on a message variable, then
                store it in a variable.
                > Execute the message.
ASSUMPTIONS:    The message is critical and not informational or a question.
'''
def mbr_egn_publish_error_message(message):

    error_msg = mbr_helper_message_box(
        'Error',
        message,
        type='critical',
    )
    error_msg.exec()

'''
PURPOSE:        Publish warning message to indicate when the user needs de make a decision and click a button
                (usually a yes or no question)
PROCEDURE:      > User the helper_message_box function to create a warning message passing on a message variable, then
                store it in a variable.
                > Execute the message.
ASSUMPTIONS:    The message is a question and not informational or an error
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
PROCEDURE:      > Try to run the publish shot block, if it fails raise a ValueError with its corresponding message.
                > TRY: Get the scene path, and files names through the function util_get_scene_paths
                > TRY: Get the directory and shot number (in upper case) of the current file that is opened in the
                Maya session through the function egn_get_shot_folder_and_name.
                > TRY: Get the files that live in the shot directory through the files_in_dir function.
                > TRY: Build the published shot string that needs to be compared with the list files_in_dir through the
                function egn_get_pub_list.
                > TRY: Validate the scene for publish through the function validate_scene_for_publish.
                > TRY: If pub_shot_file string is in files_in_dir, raise a question to the user to determine if he/she
                wants to overwrite it. If yes, execute the function util_save_new_scene with the replace flag in False
                to avoid changing Maya session, then raise a confirmation message indicating that the shot was published
                successfully. If no, raise a confirmation message indicating that the operation was cancelled, then 
                return to get out of the function flow.
                > TRY: If pub_shot_file is not in files_in_dir, execute the util_save_new_scene function with the 
                replace flag in False to avoid changing Maya session, then raise a confirmation message indicating that
                the shot was published successfully.
ASSUMPTIONS:
'''
def mbr_egn_publish_scene():

    try:

        # Get the scene path and file names
        scene_full_name, scene_file_name, scene_path_name = mbr_util_get_scene_paths()

        # Get the directory where the current file lives and the shot number in upper case
        shot_dir, shot_number = mbr_egn_get_shot_folder_and_name(scene_path_name)

        # Get the actual files that live in the shot directory
        files_in_dir = mbr_egn_get_pub_list(shot_dir)

        # Build the published shot file string that needs to be compared with the files_in_dir
        pub_shot_file, pub_shot_path = mbr_egn_get_pub_file(shot_dir, shot_number)

        # Validate scene for publish
        mbr_egn_validate_scene_for_publish(scene_file_name, scene_path_name)

        # Save file copy
        if pub_shot_file in files_in_dir:
            yes_action, no_action, msg_clicked = mbr_egn_publish_warning_message('There is already a published shot, do you want to overwrite it?')

            if msg_clicked == yes_action:

                # Publish shot and return to old session
                mbr_util_save_new_scene(pub_shot_path, replace=False)
                mbr_egn_publish_confirmation_message('Shot published successfully!')

            else:
                mbr_egn_publish_confirmation_message('Operation Cancelled.')

        else:
            # Publish shot and return to old session
            mbr_util_save_new_scene(pub_shot_path, replace=False)
            mbr_egn_publish_confirmation_message('Shot published successfully!')

    except ValueError as rule_error:
        mbr_egn_publish_error_message(str(rule_error))