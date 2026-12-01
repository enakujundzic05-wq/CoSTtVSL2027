from psychopy import core, visual, event
from helper_function import send_trigger
def reseting_state_with_fixation(Photodiode_block,my_win,resting_time,use_eyelink,use_meg, port=None,tracker=None,HOST_EDF=None,DISP_EDF=None): #use_meg, port=None
    ######################## initail ########################
    # start text
    intro_text = ''' This is a resting state scan
    
    please fixate on the fixation cross and think about nothing
    
    Press Green button to start'''
    intro = visual.TextStim(my_win, text=intro_text, height=40, pos=[0, 0], 
                        font='Times New Roman', color='white',units='pix',wrapWidth=my_win.size[0]-1)
    # fixation cross
    fixation = visual.ShapeStim(my_win,vertices=((0, -25), (0, 25), (0, 0), (-25, 0), (25, 0)),
                                    lineWidth=3,closeShape=False,lineColor='white',units='pix')
    # end text
    end_text = '''This task finished'''
    end_screen = visual.TextStim(my_win, text=end_text, height=40, pos=[0, 0], 
                        font='Times New Roman', color='white',units='pix',wrapWidth=my_win.size[0]-1)
    # clock 
    my_clock = core.Clock()
    ###################### start intro #####################
    # start intro 
    intro.draw()
    Photodiode_block.draw()
    my_win.flip()
    if use_meg ==1 :
        send_trigger(61,port)
    if use_eyelink ==1 :
        tracker.sendMessage(str(61))
    my_clock.reset()
    intro.draw()
    my_win.flip()
    while True:
        if event.getKeys(['6']):
            break
        if event.getKeys(['escape']):
            if use_eyelink == 1:
                tracker.setOfflineMode()
                tracker.closeDataFile()
                tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
                core.wait(5.0)
                tracker.close()
            my_win.close() 
            core.quit()
    ###################### start fixation screen ###################
    fixation.draw()
    Photodiode_block.draw()
    my_win.flip()
    if use_meg ==1 :
        send_trigger(62,port)
    if use_eyelink ==1 :
        tracker.sendMessage(str(62))
    my_clock.reset()
    fixation.draw()
    my_win.flip()
    while my_clock.getTime() < resting_time:
        if event.getKeys(['space']):
            break
        if event.getKeys(['escape']):
            if use_eyelink == 1:
                tracker.setOfflineMode()
                tracker.closeDataFile()
                tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
                core.wait(5.0)
                tracker.close()
            my_win.close() 
            core.quit()
    ####################### end screen #######################
    end_screen.draw()
    Photodiode_block.draw()
    my_win.flip()
    if use_meg ==1 :
        send_trigger(63,port)
    if use_eyelink ==1 :
        tracker.sendMessage(str(63))
    my_clock.reset()
    end_screen.draw()
    my_win.flip()
    while my_clock.getTime() < 2:
        if event.getKeys(['space']):
            break
        if event.getKeys(['escape']):
            if use_eyelink == 1:
                tracker.setOfflineMode()
                tracker.closeDataFile()
                tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
                core.wait(5.0)
                tracker.close()
            my_win.close() 
            core.quit()
    ###################### end everything #####################
    if use_eyelink == 1:
        tracker.setOfflineMode()
        tracker.closeDataFile()
        tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
        core.wait(5.0)
        tracker.close()
    my_win.close() 
    core.quit()
