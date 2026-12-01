from pathlib import Path
from psychopy import visual, core,event
def eyetracking_prep_calibration_start(eyetracking_folder, sub_id, current_run,my_win,use_eyelink):
    tracker = None
    HOST_EDF = None
    DISP_EDF = None
    if use_eyelink ==1:
        # import necessay packages
        import pylink
        from EyeLinkCoreGraphicsPsychoPy_py310 import EyeLinkCoreGraphicsPsychoPy
        # Eyetracking prepartion
        IP_ADDRESS = "100.1.1.1"
        # Define EDF file names
        HOST_EDF = f's{sub_id}r{current_run}.edf'
        DISP_EDF = str(eyetracking_folder / HOST_EDF)
        # initialize tracker
        tracker = pylink.EyeLink(IP_ADDRESS)
        win_height = my_win.size[1]
        tracker.openDataFile(HOST_EDF)
        tracker.setOfflineMode()
        tracker.sendCommand('sample_rate 1000')
        # Instantiate a graphics environment (genv) for calibration
        genv = EyeLinkCoreGraphicsPsychoPy(tracker, my_win)
        # Set background and foreground colors for calibration
        genv.setCalibrationColors((1, 1, 1), my_win.color)
        genv.setTargetType('circle')
        genv.setTargetSize(win_height*0.015)
        genv.setCalibrationSounds('off', 'off', 'off')
        tracker.sendCommand("calibration_type = HV9")
        pylink.openGraphicsEx(genv)
        # Start tracker setup
        text_eyetracker = visual.TextStim(
                    my_win,
                    text='STARTING EYE TRACKER SETUP, PRESS C TO CALIBRATE',
                    )
        text_eyetracker.draw()
        my_win.flip()
        event.waitKeys(keyList=['c'])
        my_win.flip()
        tracker.doTrackerSetup(my_win.size[0] - 1, my_win.size[1] - 1)
        tracker.startRecording(1, 1, 1, 1)  # Start recording eye movements
    return tracker, HOST_EDF, DISP_EDF
