#%%
from psychopy import core, event, visual,data
import os
from helper_function import send_trigger
import pandas as pd

use_stimuli_path = 'use_stimuli' # same folder as in the main script
image_size = (180,180) # size of the stream and target images in pixels (the window uses pixel units)
#%%
def rest_screen(Photodiode_block,my_win,target_detection_result,rest_time,use_eyelink,use_meg,tracker=None,port=None,HOST_EDF=None,DISP_EDF=None):
    ################## initial #######################
    rest_text = f"rest for {rest_time} seconds"
    rest_text_stim = visual.TextStim(my_win, text=rest_text, height=40, pos=[0, 0], 
                        font='Times New Roman', color='white',units='pix',wrapWidth=my_win.size[0]-1)
    my_clock = core.Clock()
    ################# start rest #######################
    # start intro 
    rest_text_stim.draw()
    my_win.flip()
    onset_time = core.getTime()
    if use_meg ==1 :
        send_trigger(96,port) ## changed accordingly
    if use_eyelink ==1 :
        tracker.sendMessage(str(96)) ## changed accordingly
    my_clock.reset()
    while my_clock.getTime() < rest_time:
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
    my_win.flip()
    target_detection_result.addData('trial_num',0)
    target_detection_result.addData('stimuli_type','rest')
    target_detection_result.addData('which_target','None')
    target_detection_result.addData('which_stream','None')
    target_detection_result.addData('onset_time',onset_time)
    target_detection_result.nextEntry()
#%%
def target_detection_one_loop(Photodiode_block,data_path,my_win,target_detection_result,current_stream,current_stream_sound,current_target,current_target_sound,current_target_text,trial_num,use_eyelink,use_meg,tracker=None,port=None,HOST_EDF=None,DISP_EDF=None,strcutured_or_random=None):
    event.clearEvents()
    ############################# initial for this trial ############################
    # create fixation cross
    fixation = visual.ShapeStim(my_win,vertices=((0, -30), (0, 30), (0, 0), (-30, 0), (30, 0)),
                                lineWidth=3,closeShape=False,lineColor='white',units='pix')
    # load the 12 stream images and the image order of this stream (structured or random)
    stream_images = [visual.ImageStim(my_win, image=os.path.join(use_stimuli_path, f'{strcutured_or_random}_sequence_eyetracking_{i+1}.tiff'), size=image_size, units='pix') for i in range(12)]
    stream_df = pd.read_csv(os.path.join(use_stimuli_path, f'{strcutured_or_random}_stream_target_detection.csv'), header=None)
    stream_seq = stream_df.iloc[int(current_stream)-1].dropna().astype(int).tolist()
    # create target image (same image as that item has in the stream)
    target = stream_images[current_target-1]
    target_duration = 0.375 # 0.340+35
    # text
    use_text = visual.TextStim(my_win,text='Ready to press',pos=(0,0),height=70,color='white',units='pix')
    # define a clock
    my_clock = core.Clock()
    
    ############################# start first fixation  ###############################
    fixation.draw()
    my_win.flip()
    onset_time = core.getTime()
    if use_meg ==1 :
        send_trigger(92,port)
    if use_eyelink ==1 :
        tracker.sendMessage(str(92)) #changed accordingly
    my_clock.reset()
    while my_clock.getTime() < 1: # plot for 1s 
        if event.getKeys(['p']):
            break
        if event.getKeys(['escape']):
            if use_eyelink == 1:
                tracker.setOfflineMode()
                tracker.closeDataFile()
                tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
                core.wait(5.0)
                tracker.close()
            if os.path.exists(data_path):  # Optional: Delete the existing file before writing (ensures fresh start)
                os.remove(data_path)
            target_detection_result.saveAsWideText(data_path)
            my_win.close() 
            core.quit()
    target_detection_result.addData('trial_num',trial_num)
    target_detection_result.addData('stimuli_type','fixation')
    target_detection_result.addData('which_target','None')
    target_detection_result.addData('which_stream','None')
    target_detection_result.addData('onset_time',onset_time)
    target_detection_result.nextEntry()
    
    ########################## show the target image *1 ########################
    target.draw()
    my_win.flip()
    onset_time = core.getTime()
    if use_meg==1:
        send_trigger(current_target+100,port)
    if use_eyelink==1:
        tracker.sendMessage(str(current_target+100)) # changed accordingly
    my_clock.reset()
    target_detection_result.addData('trial_num',trial_num)
    target_detection_result.addData('stimuli_type','target_sound_1')
    target_detection_result.addData('which_target',current_target)
    target_detection_result.addData('which_stream','None')
    target_detection_result.addData('onset_time',onset_time)
    target_detection_result.nextEntry()
    #offset_trigger_sent = False
    while my_clock.getTime() < target_duration+0.1:
        # if current_target_sound.isFinished: # offset trigger
        #     if not offset_trigger_sent:
        #         if use_meg==1:
        #             send_trigger(current_target+100,port)
        #         if use_eyelink==1:
        #             tracker.sendMessage(str(current_target+100)) # changed accordingly
        #         offset_trigger_sent = True
        #         #print('offset')
        if event.getKeys(['p']):
            break
        if event.getKeys(['escape']):
            if use_eyelink == 1:
                tracker.setOfflineMode()
                tracker.closeDataFile()
                tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
                core.wait(5.0)
                tracker.close()
            if os.path.exists(data_path):  # Optional: Delete the existing file before writing (ensures fresh start)
                os.remove(data_path)
            target_detection_result.saveAsWideText(data_path)
            my_win.close() 
            core.quit()
    
    ############################## little break between two target sound #############################
    my_win.flip() # blank
    my_clock.reset()
    while my_clock.getTime() < target_duration-0.1:
        if event.getKeys(keyList=['escape']):
            my_win.close()
            core.quit()
    
    ############################ show the target image *2 ###############################
    target.draw()
    my_win.flip()
    onset_time = core.getTime()
    if use_meg==1:
        send_trigger(current_target+100,port)
    if use_eyelink==1:
        tracker.sendMessage(str(current_target+100)) # changed accordingly 
    target_detection_result.addData('trial_num',trial_num)
    target_detection_result.addData('stimuli_type','target_sound_2')
    target_detection_result.addData('which_target',current_target)
    target_detection_result.addData('which_stream','None')
    target_detection_result.addData('onset_time',onset_time)
    target_detection_result.nextEntry()
    my_clock.reset()
    #offset_trigger_sent = False
    while my_clock.getTime() < target_duration+0.1:
        # if current_target_sound.isFinished: # offset trigger
        #     if not offset_trigger_sent:
        #         if use_meg==1:
        #             send_trigger(current_target+100,port)
        #         if use_eyelink==1:
        #             tracker.sendMessage(str(current_target+100)) # changed accordingly
        #         offset_trigger_sent = True
        #         #print('offset')
        if event.getKeys(['p']):
            break
        if event.getKeys(['escape']):
            if use_eyelink == 1:
                tracker.setOfflineMode()
                tracker.closeDataFile()
                tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
                core.wait(5.0)
                tracker.close()
            if os.path.exists(data_path):  # Optional: Delete the existing file before writing (ensures fresh start)
                os.remove(data_path)
            target_detection_result.saveAsWideText(data_path)
            my_win.close() 
            core.quit()
    
    ############################### little break after target sound ##############################
    my_win.flip() # blank (visual version)
    my_clock.reset()
    while my_clock.getTime() < target_duration:
        if event.getKeys(keyList=['escape']):
            my_win.close()
            core.quit()
            
    ############################### draw "ready to press" ########################################
    use_text.draw()
    my_win.flip()
    onset_time = core.getTime()
    if use_meg ==1 :
        send_trigger(93,port)
    if use_eyelink ==1 :
        tracker.sendMessage(str(93)) #changed accordingly
    my_clock.reset()
    while my_clock.getTime() < 1:
        if event.getKeys(['p']):
            break
        if event.getKeys(['escape']):
            if use_eyelink == 1:
                tracker.setOfflineMode()
                tracker.closeDataFile()
                tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
                core.wait(5.0)
                tracker.close()
            if os.path.exists(data_path):  # Optional: Delete the existing file before writing (ensures fresh start)
                os.remove(data_path)
            target_detection_result.saveAsWideText(data_path)
            my_win.close() 
            core.quit()
    target_detection_result.addData('trial_num',trial_num)
    target_detection_result.addData('stimuli_type','ready')
    target_detection_result.addData('which_target','None')
    target_detection_result.addData('which_stream','None')
    target_detection_result.addData('onset_time',onset_time)
    target_detection_result.nextEntry()
    
    ############################### fixation before stream #######################################
    fixation.draw()
    my_win.flip()
    onset_time = core.getTime()
    if use_meg ==1 :
        send_trigger(92,port)
    if use_eyelink ==1 :
        tracker.sendMessage(str(92)) #changed accordingly
    my_clock.reset()
    while my_clock.getTime() < 0.5: # was 0.5-0.2 plus 0.2 s audio pre-schedule
        if event.getKeys(['p']):
            break
        if event.getKeys(['escape']):
            if use_eyelink == 1:
                tracker.setOfflineMode()
                tracker.closeDataFile()
                tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
                core.wait(5.0)
                tracker.close()
            if os.path.exists(data_path):  # Optional: Delete the existing file before writing (ensures fresh start)
                os.remove(data_path)
            target_detection_result.saveAsWideText(data_path)
            my_win.close() 
            core.quit()
    target_detection_result.addData('trial_num',trial_num)
    target_detection_result.addData('stimuli_type','fixation')
    target_detection_result.addData('which_target','None')
    target_detection_result.addData('which_stream','None')
    target_detection_result.addData('onset_time',onset_time)
    target_detection_result.nextEntry()
    
    ############################## play stream (images) ################################
    # one image every full_duration seconds (image on for stim_duration, then blank).
    # onsets are scheduled from the first image, so the timing does not drift.
    stim_duration = 0.233#0.340 # image on screen
    full_duration = 0.5#0.375 #image onset to next image onset
    flip_lead = 0.008     # call flip a bit early so it lands on the intended frame

    stream_images[stream_seq[0]-1].draw()
    my_win.flip()
    onset_time = core.getTime()
    my_clock.reset()
    if use_meg==1:
        send_trigger(current_stream,port)
    if use_eyelink==1:
        tracker.sendMessage(str(current_stream)) # changed accordingly
    target_detection_result.addData('trial_num',trial_num)
    target_detection_result.addData('stimuli_type','stream')
    target_detection_result.addData('which_target','None')
    target_detection_result.addData('which_stream',current_stream)
    target_detection_result.addData('onset_time',onset_time)
    target_detection_result.nextEntry()
    event.clearEvents()

    def log_target(position, onset): # a target image appeared in the stream (position counts from 1)
        target_detection_result.addData('trial_num',trial_num)
        target_detection_result.addData('stimuli_type','target_in_stream')
        target_detection_result.addData('which_target',current_target)
        target_detection_result.addData('which_stream',current_stream)
        target_detection_result.addData('onset_time',onset)
        target_detection_result.addData('position_in_stream',position)
        target_detection_result.nextEntry()

    def check_keys(): # returns True if "p" was pressed
        keys = event.getKeys(keyList=['space','escape','p'], timeStamped= my_clock) # can change accordingly
        if keys:
            if keys[0][0] == 'space': # can change accordingly
                onset_time = core.getTime()
                if use_meg ==1 :
                    send_trigger(95,port)
                if use_eyelink==1:
                    tracker.sendMessage(str(95)) # changed accordingly
                target_detection_result.addData('trial_num',trial_num)
                target_detection_result.addData('stimuli_type','response')
                target_detection_result.addData('which_target','None')
                target_detection_result.addData('which_stream',current_stream)
                target_detection_result.addData('onset_time',onset_time)
                target_detection_result.nextEntry()
            if keys[0][0] == 'escape':
                if use_eyelink == 1:
                    tracker.setOfflineMode()
                    tracker.closeDataFile()
                    tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
                    core.wait(5.0)
                    tracker.close()
                if os.path.exists(data_path):  # Optional: Delete the existing file before writing (ensures fresh start)
                    os.remove(data_path)
                target_detection_result.saveAsWideText(data_path)
                my_win.close()
                core.quit()
            if keys[0][0] == 'p':
                return True
        return False

    def wait_until(t_end): # keep checking the keys until my_clock reaches t_end
        while my_clock.getTime() < t_end:
            if check_keys():
                return True
        return False

    if stream_seq[0] == current_target: # the first image of the stream is a target
        log_target(1, onset_time)
    skip_stream = False
    for i, idx in enumerate(stream_seq):
        if i > 0: # image 0 is already on screen
            skip_stream = wait_until(i*full_duration - flip_lead)
            if skip_stream:
                break
            stream_images[idx-1].draw()
            my_win.flip()
            if idx == current_target:
                log_target(i+1, core.getTime())
        skip_stream = wait_until(i*full_duration + stim_duration - flip_lead)
        if skip_stream:
            break
        my_win.flip() # blank until the next image
    if not skip_stream:
        wait_until(len(stream_seq)*full_duration + 1.5) # keep listening for late responses
    my_win.flip()
    
    ############################## return data ################################
    return target_detection_result



#%%
def target_detection_task_eyetracking(Photodiode_block,beh_folder,my_win,current_mini_run,strcutured_or_random,use_syllable_sound,target_text_list,use_stream_sound,target_order,stream_order_detection,subject_info,use_eyelink,use_meg,tracker=None,port=None,HOST_EDF=None,DISP_EDF=None):
    ############################## initial for this run ##############################
    # read the info for this run
    sub_id = int(subject_info['Subject ID'])
    current_run = int(subject_info['Run ID'])
    current_ses = int(subject_info['Session ID'])
    # data path
    if strcutured_or_random =='structured':
        data_path = beh_folder / f'sub-{sub_id}_ses-{current_ses}_task-targetdetectionstructured_run-{current_run}_{current_mini_run}_beh.tsv'
    elif strcutured_or_random =='random':
        data_path = beh_folder / f'sub-{sub_id}_ses-{current_ses}_task-targetdetectionrandom_run-{current_run}_{current_mini_run}_beh.tsv'
    # data
    target_detection_result = data.ExperimentHandler(name='target_detection', version='2.0', extraInfo=subject_info)
    # current target index and stream index
    if current_run in (3,4,5):
        start_index = (current_run - 3) * 4 + (current_mini_run - 1) * 2
        current_target_index = target_order[start_index:start_index+2]
        current_stream_index = stream_order_detection[start_index:start_index+2]
    elif current_run in (7,8,9):
        start_index = (current_run - 7) * 4 + (current_mini_run - 1) * 2
        current_target_index = target_order[start_index: start_index+2]
        current_stream_index = stream_order_detection[start_index: start_index+2]
    
    # define a intro text
    intro_text = ''' Welcome to the target detection task in this run
     
You will first see the target image

Then you will see a long stream of images

Please press the "Spacebar" whenever you see the target image during the long stream

There are multiple targets in the stream, so please look carefully and press the button every time you see it

Start the task by pressing the "Spacebar"
'''
    intro_text_2 = '''Target Detection Task will start in 2 seconds'''
    if current_mini_run == 1:
        intro = visual.TextStim(my_win, text=intro_text, height=40, pos=[0, 0], 
                        font='Times New Roman', color='white',units='pix',wrapWidth=my_win.size[0]-1)
    elif current_mini_run in (2,3):
        intro = visual.TextStim(my_win, text=intro_text_2, height=40, pos=[0, 0], 
                        font='Times New Roman', color='white',units='pix',wrapWidth=my_win.size[0]-1)
    # define a end text
    end_text = '''This task finished, Pause adjustment task will start in 2 seconds'''
    end_text_2 = '''This task finished, Pause adjustment task will start after a short rest'''
    if current_mini_run in (1,2):
        end_screen = visual.TextStim(my_win, text=end_text, height=40, pos=[0, 0], 
                        font='Times New Roman', color='white',units='pix',wrapWidth=my_win.size[0]-1)
    elif current_mini_run == 3:
        end_screen = visual.TextStim(my_win, text=end_text_2, height=40, pos=[0, 0], 
                        font='Times New Roman', color='white',units='pix',wrapWidth=my_win.size[0]-1)
    # define a clock
    my_clock = core.Clock()
    ################################ check the stimulus files ###############################
    needed_files = [os.path.join(use_stimuli_path, f'{strcutured_or_random}_sequence_eyetracking_{i+1}.tiff') for i in range(12)]
    needed_files.append(os.path.join(use_stimuli_path, f'{strcutured_or_random}_stream_target_detection.csv'))
    missing_files = [f for f in needed_files if not os.path.exists(f)]
    if missing_files:
        raise FileNotFoundError('Target detection stimuli not found: ' + ', '.join(missing_files))

    ################################ introduction ###############################
    if current_mini_run == 1:
        use_duration = 60
    elif current_mini_run in (2,3):
        use_duration = 2
    # start intro 
    intro.draw()
    my_win.flip()
    onset_time = core.getTime()
    if use_meg ==1 :
        send_trigger(91,port) # changed accordingly 
    if use_eyelink ==1 :
        tracker.sendMessage(str(91)) # changed accordingly
    my_clock.reset()
    while my_clock.getTime() < use_duration:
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
    target_detection_result.addData('trial_num',0)
    target_detection_result.addData('stimuli_type','intro')
    target_detection_result.addData('which_target','None')
    target_detection_result.addData('which_stream','None')
    target_detection_result.addData('onset_time',onset_time)
    target_detection_result.nextEntry()
    
    ################################## main experiment #############################
    for i in range(len(current_target_index)):
        # set up variables
        # target
        current_target = current_target_index[i]
        current_target_sound = None # audio not used in the visual version
        current_target_text = None  #visual stimuli so no text is needed
        # stream
        current_stream = current_stream_index[i]
        current_stream_sound = None #visual version, no sound streams being used
        trial_num = i + 1
        # main loop
        target_detection_result = target_detection_one_loop(Photodiode_block,data_path,my_win,target_detection_result,current_stream,current_stream_sound,current_target,current_target_sound,current_target_text,trial_num,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF,strcutured_or_random=strcutured_or_random)
    ################################## end screen ##################################
    end_screen.draw()
    my_win.flip()
    onset_time = core.getTime()
    if use_meg ==1 :
        send_trigger(94,port) # changed accordingly
    if use_eyelink ==1 :
        tracker.sendMessage(str(94)) # changed accordingly
    target_detection_result.addData('trial_num',0)
    target_detection_result.addData('stimuli_type','end')
    target_detection_result.addData('which_target','None')
    target_detection_result.addData('which_stream','None')
    target_detection_result.addData('onset_time',onset_time)
    target_detection_result.nextEntry()
    my_clock.reset()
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
            if os.path.exists(data_path):  # Optional: Delete the existing file before writing (ensures fresh start)
                os.remove(data_path)
            target_detection_result.saveAsWideText(data_path)
            my_win.close() 
            core.quit()
    ############################ save data and end experiment###############################
    if os.path.exists(data_path):  # Optional: Delete the existing file before writing (ensures fresh start)
        os.remove(data_path)
    target_detection_result.saveAsWideText(data_path)
    my_win.flip()
    ############################ rest screen ###############################
    if current_mini_run == 3:
        rest_screen(Photodiode_block,my_win,target_detection_result,15,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
    
    
    
    
    
    