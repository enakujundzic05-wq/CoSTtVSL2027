from psychopy import core, visual, event, data, gui
from psychopy.hardware.keyboard import Keyboard
import psychtoolbox as ptb
import numpy as np
import pandas as pd
import os
import math
import random
import threading
import time
import csv
from queue import Queue
from helper_function import send_trigger

#lll

#refresh_rate=60.15  #change if on a different monitor
#syllabel_duration=0.3500    #stimulus duration in sec
#item_frames=round(syllabel_duration*refresh_rate)

#%%
def current_pause_position_control(syllable_num,use_stream):
    pause_position = 0
    within_words_position = 0 
    if syllable_num == 0 or syllable_num % 3 == 0:
        pause_position = 1
        within_words_position = 1
    elif (syllable_num-1) % 3 == 0:
        pause_position = 1
        within_words_position = 2
    elif (syllable_num-2) % 3 == 0:
        pause_position = 2
        within_words_position = 0
    return pause_position, within_words_position

#%%
def current_pause_position_structured(sylable_num,use_stream):
    pause_position = 0
    within_words_position = 0
    #within word transition; from 1st to 2nd item of a word
    index1 = (use_stream[sylable_num] == 1 and use_stream[sylable_num + 1] == 2) or \
                (use_stream[sylable_num] == 4 and use_stream[sylable_num + 1] == 5) or \
                    (use_stream[sylable_num] == 7 and use_stream[sylable_num + 1] == 8) or \
                        (use_stream[sylable_num] == 10 and use_stream[sylable_num + 1] == 11)
    #within word transition; from 2nd to 3rd item of a word
    index2 = (use_stream[sylable_num] == 2 and use_stream[sylable_num + 1] == 3) or \
                (use_stream[sylable_num] == 5 and use_stream[sylable_num + 1] == 6) or \
                    (use_stream[sylable_num] == 8 and use_stream[sylable_num + 1] == 9) or \
                        (use_stream[sylable_num] == 11 and use_stream[sylable_num + 1] == 12)
    #between word transition; from the last item of one word to the first item of the second etc
    index3 = (use_stream[sylable_num] == 3 and use_stream[sylable_num + 1] == 4) or \
                (use_stream[sylable_num] == 3 and use_stream[sylable_num + 1] == 7) or \
                    (use_stream[sylable_num] == 3 and use_stream[sylable_num + 1] == 10) or \
                        (use_stream[sylable_num] == 6 and use_stream[sylable_num + 1] == 1) or \
                            (use_stream[sylable_num] == 6 and use_stream[sylable_num + 1] == 7) or \
                                (use_stream[sylable_num] == 6 and use_stream[sylable_num + 1] == 10) or \
                                    (use_stream[sylable_num] == 9 and use_stream[sylable_num + 1] == 1) or \
                                        (use_stream[sylable_num] == 9 and use_stream[sylable_num + 1] == 4) or \
                                            (use_stream[sylable_num] == 9 and use_stream[sylable_num + 1] == 10) or \
                                                (use_stream[sylable_num] == 12 and use_stream[sylable_num + 1] == 1) or \
                                                    (use_stream[sylable_num] == 12 and use_stream[sylable_num + 1] == 4) or \
                                                        (use_stream[sylable_num] == 12 and use_stream[sylable_num + 1] == 7)
    if index1: # HTP1 -- HTP
        pause_position = 1
        within_words_position = 1
    elif index2: # HTP2 -- HTP
        pause_position = 1
        within_words_position = 2
    elif index3: # LTP -- LTP
        pause_position = 2
        within_words_position = 0 
    return pause_position, within_words_position

#%%
def current_syllable_duration(sylable_num, use_stream, adj_mode, base_pause ,slider_rating,
                              structured_or_control,random_index,current_slider_ticks,applied_duration_before):
    # define the current pause postion function 
    if structured_or_control == 1:
        current_pause_position = current_pause_position_structured
    elif structured_or_control == 0:
        current_pause_position = current_pause_position_control
    
    # get the current pause position
    if sylable_num < len(use_stream)-1:
        pause_position ,within_words_position = current_pause_position(sylable_num,use_stream)
    else:
        pause_position = 1
        within_words_position = 1
        
    # get the current duration for the syllabe
    syllabel_duration = 0.233
    if pause_position == 2: # between words pause
        if adj_mode == pause_position:
            if random_index == 0: # 0 is reverse
                use_pause_length = slider_rating
                use_pause_length = (current_slider_ticks[0]+current_slider_ticks[1]) - use_pause_length
            elif random_index == 1:
                use_pause_length = slider_rating
            syllabel_duration = 0.233 + use_pause_length 
        else: 
            syllabel_duration = 0.233 + base_pause
    elif pause_position == 1: # within words pause
        if adj_mode == pause_position: 
            if within_words_position == 1:
                if random_index == 0: # 0 is reverse
                    use_pause_length = slider_rating
                    use_pause_length = (current_slider_ticks[0]+current_slider_ticks[1]) - use_pause_length
                elif random_index == 1:
                    use_pause_length = slider_rating
                syllabel_duration = 0.233 + use_pause_length

            elif within_words_position == 2:
                if sylable_num == 0:
                    if random_index == 0: # 0 is reverse
                        use_pause_length = slider_rating
                        use_pause_length = (current_slider_ticks[0]+current_slider_ticks[1]) - use_pause_length
                    elif random_index == 1:
                        use_pause_length = slider_rating
                    syllabel_duration = 0.233 + use_pause_length
                else:
                    syllabel_duration = applied_duration_before
        else:
            syllabel_duration = 0.233 + base_pause
    
    return syllabel_duration

#%%
#def SL_adj_audio_play(use_sound, use_stream, adj_mode, base_pause, structured_or_control,random_index,current_slider_ticks,
                      #timing_queue, audio_finished, duration_lock):
    # variable_use_sound -- a PTB object list contains 12 syllables sound
    # variable_use_sequence -- a list of number contains the sequence of syllables
    # function_get_duration -- a function that returns the duration of the current syllable
    # adj_mode -- 1 for within words 2 for between words
    # structured_or_control -- 1 for structured 0 for control
    
    #global slider_rating # a global variable (protected by a lock) shared with the main thread
    #prev_end = None  # check the time accuracny of the sound
    #stop_audio=threading.Event()
    # preload the sound to the list
    #this_stream = []
    #for sylable_num in range(len(use_stream)):
        #this_stream.append(use_sound[use_stream[sylable_num]-1])
    
    # start the current sequence of sounds
    #for sylable_num, this_sound in enumerate(this_stream):
        #
       # if sylable_num == 0:
        #    time.sleep(0.01)  # 10 毫秒，够主线程刷新 slider_rating ###################################
        # check whether need to out of the loop
        #if stop_audio.set():
            #print("音频线程已退出")
          #  break
        #
        # the current duration of this sound
       # with duration_lock:
          #  if sylable_num == 0:
             #   applied_duration_before = 0
             #   applied_duration = current_syllable_duration(sylable_num, use_stream, adj_mode, base_pause, slider_rating ,
             #                                                   structured_or_control,random_index,current_slider_ticks, applied_duration_before)
          #  else:
               # applied_duration_before = applied_duration
              #  applied_duration_temp = current_syllable_duration(sylable_num, use_stream, adj_mode, base_pause, slider_rating ,
                  #                                                  structured_or_control,random_index,current_slider_ticks, applied_duration_before)
                #applied_duration = applied_duration_temp
        # play this syllable
        #this_sound.draw()
        #current_start = time.perf_counter()
        # wait for certain time
        #set_trigger_time = 0
        #while time.perf_counter() - current_start < applied_duration:
            #time.sleep(0.001)
        #current_end = time.perf_counter()
       # current_start = time.perf_counter()
        
       # while time.perf_counter() - current_start < applied_duration:
          #  if stop_audio.is_set():
              #  break
           # this_sound.draw()
           # my_win.flip()
            
        #current_end = time.perf_counter()
        # record the actual time used for this sound
       # if sylable_num == 0:
            #interval = current_end - current_start
       # if sylable_num > 0:
            #interval = current_end - prev_end
       # which_syllable = use_stream[sylable_num]
        #timing_queue.put((sylable_num, interval, applied_duration, which_syllable))
        #prev_end = current_end
    
    # end loop
   # audio_finished.set()

#%%
def end_screen_this_run(win,duration,Photodiode_block,use_eyelink,use_meg,tracker=None,port=None,HOST_EDF=None,DISP_EDF=None):
    rest_test = f'''This run finished'''
    test = visual.TextStim(win, text=rest_test, height=40, pos=[0, 0],font='Times New Roman', color='white',units='pix',wrapWidth=win.size[0]-1)
    my_clock = core.Clock()
    #
    test.draw()
    win.flip()
    if use_meg ==1 :
        send_trigger(210,port) ## changed accordingly
    if use_eyelink ==1 :
        tracker.sendMessage(str(210)) ## changed accordingly
    my_clock.reset()
    while my_clock.getTime() < duration:
        if event.getKeys(['p']): # need to change accordingly
            break
        if event.getKeys(['escape']):
            if use_eyelink == 1:
                tracker.setOfflineMode()
                tracker.closeDataFile()
                tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
                core.wait(5.0)
                tracker.close()
            win.close() 
            core.quit()
    win.flip()      #for picture display

#%% 
def end_screen_and_next(win,duration,Photodiode_block,use_eyelink,use_meg,tracker=None,port=None,HOST_EDF=None,DISP_EDF=None):
    rest_test = f'''This task finished, Target Detection task will start in {duration} seconds.'''
    test = visual.TextStim(win, text=rest_test, height=40, pos=[0, 0],font='Times New Roman', color='white',units='pix',wrapWidth=win.size[0]-1)
    my_clock = core.Clock()
    #
    test.draw()
    win.flip()
    if use_meg ==1 :
        send_trigger(210,port) ## changed accordingly
    if use_eyelink ==1 :
        tracker.sendMessage(str(210)) ## changed accordingly
    my_clock.reset()
    while my_clock.getTime() < duration:
        if event.getKeys(['p']): # need to change accordingly
            break
        if event.getKeys(['escape']):
            if use_eyelink == 1:
                tracker.setOfflineMode()
                tracker.closeDataFile()
                tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
                core.wait(5.0)
                tracker.close()
            win.close() 
            core.quit()
    win.flip()
#%%
def start_screen(win,duration,Photodiode_block,use_eyelink,use_meg,tracker=None,port=None,HOST_EDF=None,DISP_EDF=None):
    rest_test = f'''Pause Adjustment task will start in {duration} seconds.'''
    test = visual.TextStim(win, text=rest_test, height=40, pos=[0, 0],font='Times New Roman', color='white',units='pix',wrapWidth=win.size[0]-1)
    my_clock = core.Clock()
    #
    test.draw()
    win.flip()
    if use_meg ==1 :
        send_trigger(202,port) ## changed accordingly
    if use_eyelink ==1 :
        tracker.sendMessage(str(202)) ## changed accordingly
    my_clock.reset()
    while my_clock.getTime() < duration:
        if event.getKeys(['p']): # need to change accordingly
            break
        if event.getKeys(['escape']):
            if use_eyelink == 1:
                tracker.setOfflineMode()
                tracker.closeDataFile()
                tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
                core.wait(5.0)
                tracker.close()
            win.close() 
            core.quit()
    win.flip()

#%%
def intro_screen(win,duration,Photodiode_block,use_eyelink,use_meg,tracker=None,port=None,HOST_EDF=None,DISP_EDF=None):
    rest_test = '''Welcome to your next task in this study. 
    
You'll see a sequence of pictures and work with different pause lengths to create a consistent rhythm.

Like the previous task, you will see pictures, but the pauses between them might be longer or shorter, altering the rhythm over time. 

Your job is to use a slider to adjust these pauses. Make modifications until the pauses feel equal.

Please ensure the pauses feel equal before you continued to the next trial, but don't spend too much time on each trial.

Once satisfied, confirm your settings by pressing the "Spacebar", which will end the run and the subsequent one will start.

Start the task by pressing the "Spacebar".'''
    my_clock = core.Clock()
### Press "Spacebar" to next page'
    test = visual.TextStim(win, text=rest_test, height=40, pos=[0, 0],font='Times New Roman', color='white',units='pix',wrapWidth=win.size[0]-1)    
    test.draw()
    win.flip()
    if use_meg ==1 :
        send_trigger(201,port) ## changed accordingly
    if use_eyelink ==1 :
        tracker.sendMessage(str(201)) ## changed accordingly
    my_clock.reset()
    while my_clock.getTime() < duration:
        if event.getKeys(['space']): # need to change accordingly
            break
        if event.getKeys(['escape']):
            if use_eyelink == 1:
                tracker.setOfflineMode()
                tracker.closeDataFile()
                tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
                core.wait(5.0)
                tracker.close()
            win.close() 
            core.quit()
    win.flip()
    
#%%
# Weber Fraction = 0.3, from 2*JND - 3*JND
def get_current_slider_value_and_ticks(current_ref_length,current_slider_starting_from):
    current_slider_value = 0
    current_slider_ticks = []
    if current_slider_starting_from == 1: # from high
        if current_ref_length == 267:
            current_slider_value = random.randint(math.floor(current_ref_length*1.6), math.ceil(current_ref_length*2.2))
            current_slider_ticks = [0, random.randint(current_slider_value, current_slider_value*2)/1000]
            current_slider_value = current_slider_value/1000
        elif current_ref_length == 317:
            current_slider_value = random.randint(math.floor(current_ref_length*1.6), math.ceil(current_ref_length*1.9))
            current_slider_ticks = [0, random.randint(current_slider_value, current_slider_value*2)/1000]
            current_slider_value = current_slider_value/1000
        elif current_ref_length == 367:
            current_slider_value = random.randint(math.floor(current_ref_length*1.6), math.ceil(current_ref_length*1.9))
            current_slider_ticks = [0, random.randint(current_slider_value, current_slider_value*2)/1000]
            current_slider_value = current_slider_value/1000
        elif current_ref_length == 417:
            current_slider_value = random.randint(math.floor(current_ref_length*1.6), math.ceil(current_ref_length*1.9))
            current_slider_ticks = [0, random.randint(current_slider_value, current_slider_value*2)/1000]
            current_slider_value = current_slider_value/1000
    elif current_slider_starting_from == 0: # from low
        if current_ref_length == 417:
            current_slider_value = random.randint(math.floor(current_ref_length*0.1), math.ceil(current_ref_length*0.4))
            current_slider_ticks = [0, random.randint(math.floor(current_ref_length*1.6), math.ceil(current_ref_length*2.2))/1000]
            current_slider_value = current_slider_value/1000
        elif current_ref_length == 367:
            current_slider_value = random.randint(math.floor(current_ref_length*0.1), math.ceil(current_ref_length*0.4))
            current_slider_ticks = [0, random.randint(math.floor(current_ref_length*1.6), math.ceil(current_ref_length*1.9))/1000]
            current_slider_value = current_slider_value/1000
        elif current_ref_length == 317:
            current_slider_value = random.randint(math.floor(current_ref_length*0.1), math.ceil(current_ref_length*0.4))
            current_slider_ticks = [0, random.randint(math.floor(current_ref_length*1.6), math.ceil(current_ref_length*1.9))/1000]
            current_slider_value = current_slider_value/1000
        elif current_ref_length == 267:
            current_slider_value = random.randint(math.floor(current_ref_length*0.1), math.ceil(current_ref_length*0.4))
            current_slider_ticks = [0, random.randint(math.floor(current_ref_length*1.6), math.ceil(current_ref_length*1.9))/1000]
            current_slider_value = current_slider_value/1000
                
    return current_slider_value, current_slider_ticks


#%%
def get_sequences(audio_seq, seq_order, run, mini_run):
    # 
    if run in (3,4,5):
        run = run - 2
    elif run in (7,8,9):
        run = run - 6
    # 每个 run 有 3 个 mini_run，每个 mini_run 取 24 个序列
    sequences_per_mini_run = 24
    mini_runs_per_run = 2

    # 计算当前 mini_run 的全局索引（从0开始）
    global_index = (run - 1) * mini_runs_per_run + (mini_run - 1)

    # 计算起始和结束位置
    start_idx = global_index * sequences_per_mini_run
    end_idx = start_idx + sequences_per_mini_run

    # 从 seq_order 中取出对应的索引（注意 seq_order 是 1-based）
    selected_indices = [seq_order[i] - 1 for i in range(start_idx, end_idx)]

    # 从 audio_seq 中选出对应的序列
    selected_sequences = [audio_seq[i] for i in selected_indices]
    
    # selected order
    selected_seq_order = [i + 1 for i in selected_indices]

    return selected_sequences, selected_seq_order

#%%
def pause_adj_main_task_whole_eyetracking(Photodiode_block,beh_folder,my_win,current_mini_run,seq_order,audio_seq,use_syllable_sound,structured_or_random,subject_info,use_eyelink,use_meg,tracker=None,port=None,HOST_EDF=None,DISP_EDF=None):
    ############################## initial for this run ##############################
    # read the info for this run
    sub_id = int(subject_info['Subject ID'])
    current_run = int(subject_info['Run ID'])
    current_ses = int(subject_info['Session ID'])
    current_mini_run = int(current_mini_run)
    
    refresh_rate = my_win.getActualFrameRate()
    if refresh_rate is None:
        refresh_rate = 60.0
        print('WARNING: could not measure the refresh rate, assuming 60 Hz')
    my_win.recordFrameIntervals = True # lets PsychoPy count dropped frames
        
    ############################ data and data path ###################################
    if structured_or_random == 'structured': # structured
        data_path = beh_folder / f'sub-{sub_id}_ses-{current_ses}_task-pauseadjstructured_run-{current_run}_{current_mini_run}_beh.tsv'
        data_path_every_syllable = beh_folder / f'sub-{sub_id}_ses-{current_ses}_task-pauseadjstructured_every_syllable_run-{current_run}_{current_mini_run}_beh.tsv'
    elif structured_or_random == 'random': # random
        data_path = beh_folder / f'sub-{sub_id}_ses-{current_ses}_task-pauseadjrandom_run-{current_run}_{current_mini_run}_beh.tsv'
        data_path_every_syllable = beh_folder / f'sub-{sub_id}_ses-{current_ses}_task-pauseadjrandom_every_syllable_run-{current_run}_{current_mini_run}_beh.tsv'
    # data frame 
    if structured_or_random == 'structured': # structured:
        structured_or_control = 1 # 1 for structured
        exp_pause_adj_data = data.ExperimentHandler(name='pause_adj_structured', version='1.0', extraInfo=subject_info, dataFileName=str(data_path))
    elif structured_or_random == 'random': # random:
        structured_or_control = 0 # 0 for random/control
        exp_pause_adj_data = data.ExperimentHandler(name='pause_adj_random', version='1.0', extraInfo=subject_info, dataFileName=str(data_path))
    # data for every syllable
    every_syllabe_data = data.ExperimentHandler(name='pause_adj_every_syllable', version='1.0', extraInfo=subject_info, dataFileName=str(data_path_every_syllable))
    ########################### slider variables #######################################
    global slider_rating
    initial_slider_ticks = [0.000, 0.200]
    loop_count = 0
    ################################## condition list  ################################
    #--24 trials for each mini run
    TP_condition_list = [1]*12 + [2]*12 # 1 adjusting within, 2 adjusting between
    ref_condition_list = [267,317,367,417] *6
    # everything on screen lasts a whole number of frames: show how well the durations fit this refresh rate
    print(f'Refresh rate: {refresh_rate:.2f} Hz (1 frame = {1000/refresh_rate:.1f} ms)')
    for ms in [340] + sorted(set(ref_condition_list)):
        n_frames = ms*refresh_rate/1000
        print(f'   {ms} ms = {n_frames:.2f} frames -> shown as {round(n_frames)} frames = {1000*round(n_frames)/refresh_rate:.1f} ms' + ('' if abs(n_frames-round(n_frames)) < 0.05 else '   <-- not a whole number of frames'))
    if current_run in(3,4,5):
        index = ((current_run-3)*2+current_mini_run)
        if index % 2 ==0:
            slider_stating_from_where = [1]*6 + [0]*6 + [1]*6 + [0]*6 # 1 slider starts from high, 0 slider starts from low
        else:
            slider_stating_from_where = [0]*6 + [1]*6 + [0]*6 + [1]*6 # 1 slider starts from high, 0 slider starts from low
    elif current_run in(7,8,9):
        index = ((current_run-7)*2+current_mini_run)
        if index % 2 ==0:
            slider_stating_from_where = [1]*6 + [0]*6 + [1]*6 + [0]*6 # 1 slider starts from high, 0 slider starts from low
        else:
            slider_stating_from_where = [0]*6 + [1]*6 + [0]*6 + [1]*6 # 1 slider starts from high, 0 slider starts from low
    
    condition_list = np.array([TP_condition_list, ref_condition_list,slider_stating_from_where])
    condition_list = condition_list.T
    # randomize condition list
    idx = np.random.permutation(len(condition_list))
    condition_list = condition_list[idx]
    ################################# current seq ###############################################
    # current use seq
    use_audio_seq,use_audio_seq_order=get_sequences(audio_seq, seq_order, current_run, current_mini_run)
    
    ################################## slider component ##################################
    # a slider
    my_slider = visual.Slider(my_win, ticks=initial_slider_ticks, labels=['Min','Max'], size=(400, 50), 
                            pos=[0, -175],units='pix', font='Times New Roman')
    kb = Keyboard()
    # 基础参数
    base_speed = 0.001        # 初始速度（每秒单位位置）
    accel = 0.5           # 加速度（每秒额外速度增量）
    max_speed = 1         # 速度上限，防止过快
    # 状态与时钟
    drag_right = False
    drag_left  = False
    press_clock = core.Clock()   # 用于测量按键持续时间
    frame_clock = core.Clock()   # 用于测量每帧耗时
    ############################### screen component #############################
    use_test = ''
    my_test = visual.TextStim(my_win, text=use_test, height=40, pos=[0, 300], 
                            font='Times New Roman', color='white',units='pix',wrapWidth=my_win.size[0]-1)
    my_test.text = f'''Adjust the pause length using slider
    
Press "Arrow Right or Left" to move the slider to the right or left

Press "Spacebar" when you feel the rhythm is stable as in the pauses between pictures are of the same length.

Only pressing the "Spacebar" when you feel the pauses are the same''' # need to change accordingly
    # a timer
    use_time_for_adjust = core.Clock()
    ############################# start the task #################################
    for current_condition_ref in condition_list:
        event.clearEvents()
        # set the initial for this loop
        adj_mode = current_condition_ref[0]
        current_ref_length = current_condition_ref[1]
        current_slider_starting_from = current_condition_ref[2]
        base_pause = current_ref_length/1000
        use_stream = use_audio_seq[loop_count]
        use_stream_number = use_audio_seq_order[loop_count]
        slider_rating_start, current_slider_ticks = get_current_slider_value_and_ticks(current_ref_length,current_slider_starting_from)
        # start intro screen
        if loop_count == 0 and current_mini_run == 1:
            intro_screen(my_win,60,Photodiode_block,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
            start_screen(my_win,2,Photodiode_block,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
        elif loop_count == 0 and current_mini_run in (2,3):
            start_screen(my_win,2,Photodiode_block,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
        elif loop_count != 0:
            start_screen(my_win,1,Photodiode_block,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
            
        # initial for the threading
        #timing_queue = Queue()
        #audio_finished = threading.Event()
        #stop_audio=threading.Event()
        #duration_lock = threading.Lock()
        cond = [0, 1]
        random_index = random.choice(cond) # 0 for reverse order, 1 for normal order for slider
        
        # initial for slider
        #with duration_lock:
        slider_rating = slider_rating_start
        if random_index == 0:
                my_slider = visual.Slider(my_win, ticks=current_slider_ticks, labels=['Max','Min'], 
                                pos=[0, -175], size=(400, 50),units='pix', font='Times New Roman')
                my_slider.value = (current_slider_ticks[0]+current_slider_ticks[1]) - slider_rating
        elif random_index == 1:
                my_slider = visual.Slider(my_win, ticks=current_slider_ticks, labels=['Min','Max'], 
                                pos=[0, -175], size=(400, 50),units='pix', font='Times New Roman')
                my_slider.value = slider_rating
        current_slider = my_slider.value
        
        # show the slider
        my_slider.draw()
        my_test.draw()
        my_win.flip()
        
        # start the auditory stream thread
        use_time_for_adjust.reset() 
        #audio_thread = threading.Thread(target=SL_adj_audio_play,
                                        #args=(use_syllable_sound, use_stream, adj_mode, base_pause, structured_or_control, random_index, current_slider_ticks,
                                              #timing_queue, audio_finished, stop_audio, duration_lock))
        #audio_thread.start()
        if use_meg ==1 :
                send_trigger(use_stream_number+100,port) # changed accordingly
        if use_eyelink ==1 :
            tracker.sendMessage(str(use_stream_number+100)) # changed accordingly
        
        # start to adjust the slider
        event.clearEvents()
        slider_history = [current_slider]
        this_stream_items=[use_syllable_sound[syl_num - 1] for syl_num in use_stream]

        flag = 0
        trial_running=True
        sylable_num =0
        
        frames_elapsed_for_current_item = 0
        item_duration_secs = 0.233
        total_item_duration_frames = round(item_duration_secs * refresh_rate)
        applied_duration = 0

        
        frame_clock.reset()
        drag_right = False
        drag_left = False
        dropped_before = getattr(my_win, 'nDroppedFrames', 0)
        
        while trial_running:
            # initial for the joystick adjustment
            #if sylable_num >= len(use_stream):
                #trial_running = False
                #break
        
            dt = frame_clock.getTime()  #smooth slider use
            frame_clock.reset()
            if dt > 0.1:
                dt = 0.016  #keeps movement tied to seconds rather than relying on refresh frames
                
            current_item_index = sylable_num % len(use_stream)
        #while trial_running and sylable_num < len(use_stream):
            if frames_elapsed_for_current_item == 0: # a new item starts: fix its length now, so moving the slider can not change an item that is already on screen; PREVENTS CHANGES MID ITEM
                applied_duration_before=0 if sylable_num==0 else applied_duration   #PREVENTS CHANGES MID TRIPLET
                applied_duration=current_syllable_duration ( sylable_num, use_stream, adj_mode, base_pause, slider_rating, structured_or_control, random_index, current_slider_ticks, applied_duration_before)
        
            #item_duration_secs=300*(1.0/refresh_rate)
                pause_duration_secs=max(0, applied_duration-item_duration_secs)
                pause_frames=round(pause_duration_secs*refresh_rate)
            #current_stimulus=this_stream_items[sylable_num]
                total_required_frames = total_item_duration_frames + pause_frames
            
            current_stimulus = this_stream_items[current_item_index]
            
            downs_right = kb.getKeys(['right'],      waitRelease=False, clear=True)
            ups_right   = kb.getKeys(['right'],      waitRelease=True,  clear=True)
            downs_left = kb.getKeys(['left'],      waitRelease=False, clear=True)
            ups_left   = kb.getKeys(['left'],      waitRelease=True,  clear=True)

            #current_stimulus.draw()
           # my_slider.draw()
            #my_test.draw()
            #my_win.flip()
            
            # exit or next tiral
            if event.getKeys(['escape']):
                flag = 1
                #stop_audio.set()
                #audio_finished.set()
                # (the EyeLink file is closed and copied after the loop, in the 'if flag == 1' block)
                flag = 1 # exit the whole experiment
                trial_running=False #ends the trial loop and moves on
                break
            elif event.getKeys(['space']):
                if use_meg ==1 :
                    send_trigger(209,port) # changed accordingly
                if use_eyelink ==1 :
                    tracker.sendMessage(str(209)) # changed accordingly
                flag = 2
                #stop_audio.set()
                #audio_finished.set()
                trial_running=False #ends the trial loop and moves on
                break
            
            # if press botton to move right
            if downs_right and not drag_right:
                drag_right = True
                press_clock.reset()
                if use_meg ==1 :
                    send_trigger(207,port) # changed accordingly
                if use_eyelink ==1 :
                    tracker.sendMessage(str(207)) # changed accordingly
            if ups_right and drag_right:
                drag_right = False
                my_slider.value = my_slider.markerPos
                if use_meg ==1 :
                    send_trigger(208,port) # changed accordingly
                if use_eyelink ==1 :
                    tracker.sendMessage(str(208)) # changed accordingly
            
            # if press botton to move left
            if downs_left and not drag_left:
                drag_left = True
                press_clock.reset()
                if use_meg ==1 :
                    send_trigger(205,port) # changed accordingly
                if use_eyelink ==1 :
                    tracker.sendMessage(str(205)) # changed accordingly
            if ups_left and drag_left:
                drag_left = False
                my_slider.value = my_slider.markerPos
                if use_meg ==1 :
                    send_trigger(206,port) # changed accordingly
                if use_eyelink ==1 :
                    tracker.sendMessage(str(206)) # changed accordingly
            
            # if is drag
            if drag_right or drag_left:
                press_time = press_clock.getTime()
                # 线性加速：速度 = 基础 + 加速度 × 持续时间
                cur_speed = base_speed + accel * press_time
                # 限制最大速度
                cur_speed = min(cur_speed, max_speed)
                # 根据方向应用移动（乘以本帧时间以适应帧率波动）
                if drag_right:
                    my_slider.markerPos += cur_speed * dt
                if drag_left:
                    my_slider.markerPos -= cur_speed * dt
            #with duration_lock:
            slider_rating = my_slider.getRating()
            #before_slider = current_slider
            #current_slider = slider_rating
            if slider_rating is None:
                slider_rating = current_slider
            if slider_rating != current_slider:
                current_slider = slider_rating
                slider_history.append(current_slider)
            
            # draw the slider
            #my_slider.draw()
            #my_test.draw()
            #my_win.flip()
            
            if frames_elapsed_for_current_item < total_item_duration_frames:
                current_stimulus.draw()
            my_slider.draw()
            my_test.draw()
            my_win.flip()
            
            #which_syllable=use_stream[sylable_num]
            #interval = item_duration_secs + pause_duration_secs
            if frames_elapsed_for_current_item == 0:
                item_start_time = core.getTime() # first flip of this item = its onset
            frames_elapsed_for_current_item += 1
            if frames_elapsed_for_current_item >= total_required_frames:
                which_syllable = use_stream[current_item_index]
                interval = (core.getTime() - item_start_time) + 1.0/refresh_rate # measured: first flip to last flip, plus the last frame
            
            # record every syllabe real leangth, length needed
            #while not timing_queue.empty():
               # sylable_num, interval, applied_duration,which_syllable = timing_queue.get()
                every_syllabe_data.addData('structured_or_control',structured_or_control)
                every_syllabe_data.addData('which_seq',use_stream_number)
                every_syllabe_data.addData('loop_num',loop_count+1)
                every_syllabe_data.addData('syllable_index',sylable_num+1)
                every_syllabe_data.addData('which_syllable',which_syllable)
                every_syllabe_data.addData('adj_mode',adj_mode)
                every_syllabe_data.addData('used_duration',interval)
                every_syllabe_data.addData('need_duration',applied_duration)
                every_syllabe_data.addData('used_frames',total_required_frames) # frames the item was on (image + pause)
                every_syllabe_data.addData('refresh_rate',refresh_rate)
                every_syllabe_data.addData('onset_time',item_start_time)
                every_syllabe_data.nextEntry()

                sylable_num += 1
                if sylable_num >= len(use_stream):
                    trial_running = False # the sequence is finished: the trial ends (as in the audio version), the current slider value is saved
                frames_elapsed_for_current_item = 0
            # sleep
        #time.sleep(0.001)
        
        dropped_frames = getattr(my_win, 'nDroppedFrames', 0) - dropped_before # frames that took longer than planned in this trial
        # aduio stop
        if use_meg ==1 :
            send_trigger(use_stream_number+100,port) # changed accordingly
        if use_eyelink ==1 :
            tracker.sendMessage(str(use_stream_number+100)) # changed accordingly
        
        # end screen with key press
        if flag == 1: # exit the whole experiment
            if use_eyelink == 1:
                tracker.setOfflineMode()
                tracker.closeDataFile()
                tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
                core.wait(5.0)
                tracker.close()
            if os.path.exists(data_path):  # Optional: Delete the existing file before writing (ensures fresh start)
                os.remove(data_path)
            exp_pause_adj_data.saveAsWideText(data_path)
            if os.path.exists(data_path_every_syllable):  # Optional: Delete the existing file before writing (ensures fresh start)
                os.remove(data_path_every_syllable)
            every_syllabe_data.saveAsWideText(data_path_every_syllable)
            #audio_thread.join()
            my_win.close()
            core.quit()
        if flag == 0: # next trial
            #audio_thread.join()
            my_win.flip()   
        if flag == 2: # next trial
            #audio_thread.join()
            my_win.flip()
        used_time = use_time_for_adjust.getTime()
        my_win.flip()
        
        
        # calculate the last slider value
        if random_index == 0:
            slider_rating_end = my_slider.getRating()
            slider_rating_end = (current_slider_ticks[0]+current_slider_ticks[1]) - slider_rating_end
            # 
            slider_history = [(current_slider_ticks[0]+current_slider_ticks[1]) - slider_rating for slider_rating in slider_history]
        elif random_index == 1:
            slider_rating_end = my_slider.getRating()
        
        slider_history = [float(x) for x in slider_history]
        # put data into the result
        exp_pause_adj_data.addData('trial_number', loop_count+1)
        exp_pause_adj_data.addData('which_seq', use_stream_number)
        exp_pause_adj_data.addData('changing_pause', adj_mode)
        exp_pause_adj_data.addData('pause_length', slider_rating_end)
        exp_pause_adj_data.addData('ref_length', base_pause)
        exp_pause_adj_data.addData('starting_point', slider_rating_start)
        exp_pause_adj_data.addData('slider_max', current_slider_ticks[1])
        exp_pause_adj_data.addData('used_time', used_time)
        exp_pause_adj_data.addData('slider_history', slider_history)
        exp_pause_adj_data.addData('refresh_rate', refresh_rate)
        exp_pause_adj_data.addData('image_frames', total_item_duration_frames) # frames each image is on screen
        exp_pause_adj_data.addData('ref_frames', round(base_pause*refresh_rate)) # reference pause as shown, in frames
        exp_pause_adj_data.addData('ref_length_shown', round(base_pause*refresh_rate)/refresh_rate) # ... and in seconds
        exp_pause_adj_data.addData('pause_frames', round(slider_rating_end*refresh_rate)) # final adjusted pause as shown, in frames
        exp_pause_adj_data.addData('pause_length_shown', round(slider_rating_end*refresh_rate)/refresh_rate) # ... and in seconds
        exp_pause_adj_data.addData('dropped_frames', dropped_frames)
        exp_pause_adj_data.nextEntry()
        
        # next trial
        loop_count += 1
    
    
    ################################# task end ################################ 
    if current_mini_run == 2:
        end_screen_this_run(my_win,2,Photodiode_block,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
        if use_eyelink == 1:
            tracker.setOfflineMode()
            tracker.closeDataFile()
            tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
            core.wait(5.0)
            tracker.close()
        if os.path.exists(data_path):  # Optional: Delete the existing file before writing (ensures fresh start)
            os.remove(data_path)
        exp_pause_adj_data.saveAsWideText(data_path)
        if os.path.exists(data_path_every_syllable):  # Optional: Delete the existing file before writing (ensures fresh start)
            os.remove(data_path_every_syllable)
        every_syllabe_data.saveAsWideText(data_path_every_syllable)
        my_win.close() 
        core.quit()
    elif current_mini_run in (1,):
        end_screen_and_next(my_win,2,Photodiode_block,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
        if os.path.exists(data_path):  # Optional: Delete the existing file before writing (ensures fresh start)
            os.remove(data_path)
        exp_pause_adj_data.saveAsWideText(data_path)
        if os.path.exists(data_path_every_syllable):  # Optional: Delete the existing file before writing (ensures fresh start)
            os.remove(data_path_every_syllable)
        every_syllabe_data.saveAsWideText(data_path_every_syllable)
        my_win.flip()