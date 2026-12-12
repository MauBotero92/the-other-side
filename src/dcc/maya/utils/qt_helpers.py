# -------------------------------------
#
#       Import Modules
#
# -------------------------------------

from TOS_Pipeline.src.dcc.maya.utils.qt_compat import wdg

import maya.cmds as cmds

# -------------------------------------------
#
#       Export Config
#
# -------------------------------------------

__all__ = [
    'mbr_helper_block_signals',
    'mbr_helper_unlock_signals',
    'mbr_helper_set_enabled',
    'mbr_helper_set_enabled',
    'mbr_helper_set_disabled',
    'mbr_helper_clear_combos',
    'mbr_helper_fill_next_combo',
    'mbr_helper_fill_file_list',
    'mbr_helper_message_box',
    'mbr_helper_save_file_dialog',
]

# -------------------------------------------
#
#       Functions
#
# -------------------------------------------

'''
PURPOSE:        Simplify the blockSignals command in Qt
PROCEDURE:      > Loop through the user list and apply the blockSignals command
ASSUMPTIONS:    None
'''
def mbr_helper_block_signals(user_list):

    for widget in user_list:
        widget.blockSignals(True)

'''
PURPOSE:        Simplify the unlockSignals command in Qt
PROCEDURE:      > Loop through the user list and apply the unlockSignals command
ASSUMPTIONS:    None
'''
def mbr_helper_unlock_signals(user_list):

    for widget in user_list:
        widget.blockSignals(False)

'''
PURPOSE:        Simplify the setEnabled command in Qt
PROCEDURE:      > Loop through the user list and apply the setEnabled command
ASSUMPTIONS:    None
'''
def mbr_helper_set_enabled(user_list):

    for widget in user_list:
        widget.setEnabled(True)

'''
PURPOSE:        Simplify the setDisabled command in Qt
PROCEDURE:      Loop through the user list and apply the setDisabled command
ASSUMPTIONS:    None
'''
def mbr_helper_set_disabled(user_list):

    for widget in user_list:
        widget.setEnabled(False)

'''
PURPOSE:        Simplify the clear command in Qt
PROCEDURE:      Loop through the user list and apply the clear command
ASSUMPTIONS:    None
'''
def mbr_helper_clear_combos(user_list):

    for widget in user_list:
        widget.clear()

'''
PURPOSE:        Fill a combo box with a default value and an user list 
PROCEDURE:      > Add the '-' character as a default first item in the combo box the user set
                > Add the user list to the combo box
                > Enable the combo box
ASSUMPTIONS:    None
'''
def mbr_helper_fill_next_combo(user_list, combo):

    combo.addItem('-')
    combo.addItems(user_list)

    # Settings Defaults
    combo.setEnabled(True)

'''
PURPOSE:        Fill a file widget with an user list
PROCEDURE:      > If the user list is empty, disable the list widget. Else, enable the list widget and add the user list
                items to the list widget 
ASSUMPTIONS:    None
'''
def mbr_helper_fill_file_list(files_list, file_widget):

    file_widget.clear()

    if len(files_list) == 0:
        file_widget.setEnabled(False)
        file_widget.addItem('No files in folder')
    else:
        file_widget.setEnabled(True)
        file_widget.addItems(files_list)

'''
PURPOSE:        Simplifies message box creation and allows user to choose between different message types
PROCEDURE:      > Creates QMessageBox and set the window and text of the message
                > If type is question, set the icon to question. If type is critical, set the icon to critical. 
                > If type is information, set the icon to information. Else, return to break the flow
ASSUMPTIONS:    None
'''
def mbr_helper_message_box(title, text, type='question', options=False, roles=[]):

    msg = wdg.QMessageBox()
    msg.setWindowTitle(title)
    msg.setText(text)

    # Set Icon of MessageBox
    if type == 'question':
        msg.setIcon(wdg.QMessageBox.Question)
    elif type == 'warning':
        msg.setIcon(wdg.QMessageBox.Warning)
    elif type == 'critical':
        msg.setIcon(wdg.QMessageBox.Critical)
    elif type == 'information':
        msg.setIcon(wdg.QMessageBox.Information)
    else:
        return 'Not Valid'

    if options:
        # Empty list for buttons
        actions = []

        # Fills up actions list
        if roles:
            for role in roles:

                # Default Roles
                if role == 'Yes':
                    msg_accept_btn = msg.addButton('Yes', wdg.QMessageBox.YesRole)
                    actions.append(msg_accept_btn)

                elif role == 'No':
                    msg_decline_btn = msg.addButton('No', wdg.QMessageBox.NoRole)
                    actions.append(msg_decline_btn)

                elif role == 'Accept':
                    msg_accept_btn = msg.addButton('Accept', wdg.QMessageBox.AcceptRole)
                    actions.append(msg_accept_btn)

                elif role == 'Cancel':
                    msg_decline_btn = msg.addButton('Cancel', wdg.QMessageBox.RejectRole)
                    actions.append(msg_decline_btn)

                elif role == 'Save':
                    msg_accept_btn = msg.addButton('Save', wdg.QMessageBox.AcceptRole)
                    actions.append(msg_accept_btn)

                elif role == "Don't Save":
                    msg_decline_btn = msg.addButton("Don't Save", wdg.QMessageBox.DestructiveRole)
                    actions.append(msg_decline_btn)

        return msg, actions

    return msg

'''
PURPOSE:
PROCEDURE:
ASSUMPTIONS:
'''
def mbr_helper_save_file_dialog():

    path, selected_filter = wdg.QFileDialog.getSaveFileName(
        parent=None,
        caption='Save Maya File',
        filter='Maya ASCII (*.ma);;Maya Binary (*.mb)'
    )
    cmds.file(rename=path)

    return path