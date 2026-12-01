# %%
########################## Counterbalance ###########################
# need to change for a new participant
# 1(structured -> random)
# 2(random -> structured)
counterbalance_mode = 1 

############################ audio pref ############################
from psychopy import prefs
prefs.validate()
prefs.hardware['audioLib'] = ['ptb']
prefs.hardware['audioDevice'] = ['Speakers (Realtek(R) Audio)'] # need to change accordingly
#prefs.hardware['audioDevice'] = ['Speakers (RME Fireface UCX)'] # need to change accordingly
#prefs.hardware['audioDevice'] = ['Headset (ThinkPad USB-C Dock Audio)']
prefs.hardware['audioLatencyMode'] = 3 

# %%
############################ monitor pref ############################
from psychopy import monitors
my_monitor = monitors.Monitor(name='MEG_screen')
my_monitor.setSizePix((1920, 1080)) # need to change accordingly
my_monitor.setDistance(57)
my_monitor.save()

############################ packages ############################
from psychopy import sound, core, visual, event, data, gui, parallel
import numpy as np
import pandas as pd
from pathlib import Path
import os
import time
import sys
import random
############################ functions ############################
from helper_function import create_bids_folder_meg
from eyetracking_function import eyetracking_prep_calibration_start
#from word_association_memory_eyetracking_function import word_association_memory_eyetracking_task
from word_learning_memory_eyetracking_function import word_learning_memory_eyetracking_task
from resting_state_function import reseting_state_with_fixation
from target_detection_eyetracking_function import target_detection_task_eyetracking
from pause_adjustment_eyetracking_function import pause_adj_main_task_whole_eyetracking
# %%
########################## set variables ##############################
# set variables
def convert_range(x):
    return x / 127.5 - 1
use_color=[64,64,64] #change accordingly to the projector
use_color=[convert_range(x) for x in use_color]
# window size
use_size = [1920, 1080]
# if fullscreen
use_fullscreen = 1

# login defult
my_dict = {'Subject ID':'',
           'Session ID':'',
           'Run ID':'',
           'Use MEG?':[0, 1],
           'Use Eyelink?':[0, 1]}
# other defult variables
use_meg = 0
use_eyelink = 0
current_run = 0
current_ses = 0
sub_id = 0
stream_order = []

# %%
############################# before start the expeimrnt ###############################
# start the GUI for subject informaion
my_gui = gui.DlgFromDict(my_dict,title='Subject Information',sortKeys = 0 ,show= 0)
#subject_info = my_gui.show()
my_gui.show()
subject_info = my_dict
if my_gui.OK:
    use_meg = int(subject_info['Use MEG?'])
    use_eyelink = int(subject_info['Use Eyelink?'])
    try:
        sub_id = int(subject_info['Subject ID'])
        current_run = int(subject_info['Run ID'])
        current_ses = int(subject_info['Session ID'])
    except ValueError:
        print("Must be integers.")
        sys.exit()
else:
    core.quit()
    sys.exit()

#Screen setup
my_win = visual.Window(size=use_size,monitor='testMonitor', units='pix', 
                        fullscr=True, allowGUI=True, color=use_color)
Photodiode_block= visual.Circle(my_win,radius=0.03, edges=128, lineColor='white', fillColor='white', pos=(-0.47,0.9),units='norm') # not using in this task, but keep it
my_win.mouseVisible = False

use_audio_file = ['1.tiff','2.tiff','3.tiff',
                  '4.tiff','5.tiff','6.tiff',
                  '7.tiff','8.tiff','9.tiff',
                  '10.tiff','11.tiff','12.tiff'] # need to change accodingly 
#target_text_list = ['tu','pi','ro','go','la','bu','bi','da','ku','pa','do','ti'] # need to change accodingly 
target_text_list=[f"{i}" for i in range(1, 13)]
use_target_list = [1,2,3,4,5,6,7,8,9,10,11,12]
# stimuli path
use_stimuli_path='use_stimuli'
# use word file
#use_word_file=[f'word_{i+1}.wav' for i in range(4)]
use_word_file=[f'{i+1}.tiff' for i in range(4)]
use_word_text = [visual.ImageStim(my_win, image=os.path.join(use_stimuli_path, i), size=(150, 150), units='pix') for i in use_word_file]
#use_word_text = ['tupiro','golabu','bidaku','padoti']
use_word_text_file = [f'{i+1}.tiff' for i in range(4)]  # Adjust to your actual choice image filenames
use_word_text = [visual.ImageStim(my_win, image=os.path.join(use_stimuli_path, i), size=(150, 150), units='pix') for i in use_word_text_file]
# use structured stream file 
use_structured_stream_file=[f'structured_sequence_eyetracking_{i+1}.tiff' for i in range(12)] # need to change accodingly
# use random stream file
use_random_stream_file=[f'random_sequence_eyetracking_{i+1}.tiff' for i in range(12)] # need to change accodingly
# use pause_adjustment design
structured_pauseadj_file='structured_pause_adj_eyetracking.csv'
random_pauseadj_file='random_pause_adj_eyetracking.csv'
# %%
############################## pre-load audio file and adjustment sequence##############################
# load syllable sounds
#use_syllable_sound = [sound.Sound(os.path.join(use_stimuli_path, i)) for i in use_audio_file]
use_syllable_sound=[visual.ImageStim(my_win, image=os.path.join(use_stimuli_path, i), size=(180, 180), units='pix') for i in use_audio_file]
# load structured stream sounds
#use_structured_stream_sound = [sound.Sound(os.path.join(use_stimuli_path, i)) for i in use_structured_stream_file]
use_structured_stream_sound= [visual.ImageStim(my_win, image=os.path.join(use_stimuli_path, i), size=(180, 180), units='pix') for i in use_structured_stream_file]
# load random stream sounds
#use_random_stream_sound = [sound.Sound(os.path.join(use_stimuli_path, i)) for i in use_random_stream_file]
use_random_stream_sound=[visual.ImageStim(my_win, image=os.path.join(use_stimuli_path, i), size=(180, 180), units='pix') for i in use_random_stream_file]
# load word sounds
#use_word_sound = [sound.Sound(os.path.join(use_stimuli_path, i)) for i in use_word_file]
use_word_sound = [visual.ImageStim(my_win, image=os.path.join(use_stimuli_path, i), size=(180, 180), units='pix') for i in use_audio_file]
# load pause adj sequence structured
df = pd.read_csv(os.path.join(use_stimuli_path, structured_pauseadj_file), header=None)
audio_seq_structured = np.array(df)
audio_seq_structured = audio_seq_structured.T
# load pause adj sequence random
df = pd.read_csv(os.path.join(use_stimuli_path, random_pauseadj_file), header=None)
audio_seq_random = np.array(df)
audio_seq_random = audio_seq_random.T

# prepare for eyetracking
if use_eyelink == 1:
    pass
else:
    tracker = None
    HOST_EDF =None
    DISP_EDF =None
# prepare for MEG trigger
if use_meg == 1:
    port_address = '0x4ff8' # TRIGGER CODE 
    port = parallel.ParallelPort(address=port_address) # TRIGGER CODE
else:
    port = None
# create BIDS fromat folder
meg_folder, anat_folder, beh_folder, eyetracking_folder=create_bids_folder_meg(Path.cwd().joinpath('data_eyetracking_meaning'), sub_id, current_ses)

# create or read the stream order target detection task --structured
output_dir_stream_structured = beh_folder / f'structured_stream_order_sub-{sub_id}.csv'
if not output_dir_stream_structured.exists():
    random_sequence = list(range(1, 13))
    random.shuffle(random_sequence)
    df = pd.DataFrame(random_sequence, columns=['stream_order'])
    df.to_csv(output_dir_stream_structured,   index=False)
    stream_order_structured = random_sequence
elif output_dir_stream_structured.exists():
    # read csv and convert to list
    df = pd.read_csv(output_dir_stream_structured)
    stream_order_structured = df['stream_order'].tolist()
# create or read the target order target detection task --structured
output_dir_target_structured = beh_folder / f'structured_target_order_sub-{sub_id}.csv'
if not output_dir_target_structured.exists():
    random_sequence = list(range(1, 13))
    random.shuffle(random_sequence)
    df = pd.DataFrame(random_sequence, columns=['target_order'])
    df.to_csv(output_dir_target_structured,   index=False)
    target_order_structured = random_sequence
elif output_dir_target_structured.exists():
    # read csv and convert to list
    df = pd.read_csv(output_dir_target_structured)
    target_order_structured = df['target_order'].tolist()

# create or read the stream order target detection task --random
output_dir_stream_random = beh_folder / f'random_stream_order_sub-{sub_id}.csv'
if not output_dir_stream_random.exists():
    random_sequence = list(range(1, 13))
    random.shuffle(random_sequence)
    df = pd.DataFrame(random_sequence, columns=['stream_order'])
    df.to_csv(output_dir_stream_random,   index=False)
    stream_order_random = random_sequence
elif output_dir_stream_random.exists():
    # read csv and convert to list
    df = pd.read_csv(output_dir_stream_random)
    stream_order_random = df['stream_order'].tolist()
# create or read the target order target detection task --random
output_dir_target_random = beh_folder / f'random_target_order_sub-{sub_id}.csv'
if not output_dir_target_random.exists():
    random_sequence = list(range(1, 13))
    random.shuffle(random_sequence)
    df = pd.DataFrame(random_sequence, columns=['target_order'])
    df.to_csv(output_dir_target_random,   index=False)
    target_order_random = random_sequence
elif output_dir_target_random.exists():
    # read csv and convert to list
    df = pd.read_csv(output_dir_target_random)
    target_order_random = df['target_order'].tolist()
    
# create or read sequence order for pause adj --structured
output_dir_seq_structured = beh_folder / f'structured_seq_order_sub-{sub_id}.csv'
if not output_dir_seq_structured.exists():
    random_sequence = list(range(1, 145)) # --need to change accordingly
    random.shuffle(random_sequence)
    df = pd.DataFrame(random_sequence, columns=['seq_order'])
    df.to_csv(output_dir_seq_structured,   index=False)
    seq_order_structured = random_sequence
elif output_dir_seq_structured.exists():
    # read csv and convert to list
    df = pd.read_csv(output_dir_seq_structured)
    seq_order_structured = df['seq_order'].tolist()

# create or read sequence order for pause adj --random
output_dir_seq_random = beh_folder / f'random_seq_order_sub-{sub_id}.csv'
if not output_dir_seq_random.exists():
    random_sequence = list(range(1, 145)) # --need to change accordingly
    random.shuffle(random_sequence)
    df = pd.DataFrame(random_sequence, columns=['seq_order'])
    df.to_csv(output_dir_seq_random,   index=False)
    seq_order_random = random_sequence
elif output_dir_seq_random.exists():
    # read csv and convert to list
    df = pd.read_csv(output_dir_seq_random)
    seq_order_random = df['seq_order'].tolist()
    
# create or read the obj_order for the word association memory task
#output_dir_obj_meaning_order = beh_folder / f'obj_meaning_order_sub-{sub_id}.csv'
#original_img_group_name = ['basketball','cassette','hamburger','squirrel']
#if not output_dir_obj_meaning_order.exists():
    #random.shuffle(original_img_group_name)
    #df = pd.DataFrame(original_img_group_name, columns=['obj_meaning_order'])
    #df.to_csv(output_dir_obj_meaning_order,   index=False)
    #img_group_name = original_img_group_name
#elif output_dir_obj_meaning_order.exists():
    # read csv and convert to list
   # df = pd.read_csv(output_dir_obj_meaning_order)
   # img_group_name = df['obj_meaning_order'].tolist()


# %%
########################### start the experiment ###########################
# set win
#my_win = visual.Window(size=use_size,monitor='testMonitor', units='pix', 
                        #fullscr=use_fullscreen, allowGUI=True, color=use_color)
#Photodiode_block= visual.Circle(my_win,radius=0.03, edges=128, lineColor='white', fillColor='white', pos=(-0.47,0.9),units='norm') # not using in this task, but keep it
# load object image
#image_stimuli = []
#for group_index in range(4):
    #row = []
    #for img_index in range(12):
        #img_path = os.path.join(use_stimuli_path, 'obj_pic',img_group_name[group_index],f'{img_group_name[group_index]}_{img_index+1:02d}s.jpg')
        #stim = visual.ImageStim(my_win, image=img_path, size=[500, 500],pos=[0, 0])  
        #row.append(stim)
    #image_stimuli.append(row)
# set mouse to invisible
#my_win.mouseVisible = False
pass_cretria = 8 ##### need to change
# run 0 adjust the eyetracking device
# run 1 word leanring
# run 2 word association learning
# run 3,4 target detection + pause adjustment
# run 5 word association learning again
# run 6,7 target detection + pause adjustment


# structured --> random
if counterbalance_mode ==1:
    if current_run ==0: # run 0 adjust the eyetracking device
        tracker, HOST_EDF, DISP_EDF = eyetracking_prep_calibration_start(eyetracking_folder, sub_id, current_run,my_win,use_eyelink)
        reseting_state_with_fixation(Photodiode_block,my_win,5*60,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
    elif current_run == 1:
        word_learning_memory_eyetracking_task(Photodiode_block,beh_folder,my_win,use_word_sound,use_word_text,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
        
    #elif current_run == 2: # run 2 word association learning
        #word_association_memory_eyetracking_task(Photodiode_block,beh_folder,my_win,use_word_sound,use_word_text,img_group_name,image_stimuli,pass_cretria,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
    
    elif current_run in (3,4,5): # run 3,4,5  target detection + pause adjustment structured
        # initial for target detection
        mode = 'structured'
        use_stream_sound=use_structured_stream_sound
        target_order = target_order_structured
        stream_order = stream_order_structured
        # initial for pause adj
        seq_order = seq_order_structured
        audio_seq = audio_seq_structured
        # start 
        tracker, HOST_EDF, DISP_EDF = eyetracking_prep_calibration_start(eyetracking_folder, sub_id, current_run,my_win,use_eyelink)
        mini_run = 1
        target_detection_task_eyetracking(Photodiode_block,beh_folder,my_win,mini_run,mode,use_syllable_sound,target_text_list,use_stream_sound,target_order,stream_order,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
        pause_adj_main_task_whole_eyetracking(Photodiode_block,beh_folder,my_win,mini_run,seq_order,audio_seq,use_syllable_sound,mode,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
        mini_run = 2
        target_detection_task_eyetracking(Photodiode_block,beh_folder,my_win,mini_run,mode,use_syllable_sound,target_text_list,use_stream_sound,target_order,stream_order,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
        pause_adj_main_task_whole_eyetracking(Photodiode_block,beh_folder,my_win,mini_run,seq_order,audio_seq,use_syllable_sound,mode,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
    
    #elif current_run == 6: # run 1 word leanring
        #word_learning_memory_eyetracking_task(Photodiode_block,beh_folder,my_win,use_word_sound,use_word_text,pass_cretria,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
   #elif current_run == 6: # run 6 word association learning again
        #word_association_memory_eyetracking_task(Photodiode_block,beh_folder,my_win,use_word_sound,use_word_text,img_group_name,image_stimuli,pass_cretria,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
    
    elif current_run in (7,8,9): # run 7,8，9 target detection + pause adjustment random
        # initial for target detection
        mode = 'random'
        use_stream_sound=use_random_stream_sound
        target_order = target_order_random
        stream_order = stream_order_random
        # initial for pause adj
        seq_order = seq_order_random
        audio_seq = audio_seq_random
        # start 
        tracker, HOST_EDF, DISP_EDF = eyetracking_prep_calibration_start(eyetracking_folder, sub_id, current_run,my_win,use_eyelink)
        mini_run = 1
        target_detection_task_eyetracking(Photodiode_block,beh_folder,my_win,mini_run,mode,use_syllable_sound,target_text_list,use_stream_sound,target_order,stream_order,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
        pause_adj_main_task_whole_eyetracking(Photodiode_block,beh_folder,my_win,mini_run,seq_order,audio_seq,use_syllable_sound,mode,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
        mini_run = 2
        target_detection_task_eyetracking(Photodiode_block,beh_folder,my_win,mini_run,mode,use_syllable_sound,target_text_list,use_stream_sound,target_order,stream_order,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
        pause_adj_main_task_whole_eyetracking(Photodiode_block,beh_folder,my_win,mini_run,seq_order,audio_seq,use_syllable_sound,mode,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
# random --> structurerd
if counterbalance_mode ==2:
    if current_run ==0: # run 0 adjust the eyetracking device
        tracker, HOST_EDF, DISP_EDF = eyetracking_prep_calibration_start(eyetracking_folder, sub_id, current_run,my_win,use_eyelink)
        reseting_state_with_fixation(Photodiode_block,my_win,5*60,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
    elif current_run == 1: # run 1 word leanring
        word_learning_memory_eyetracking_task(Photodiode_block,beh_folder,my_win,use_word_sound,use_word_text,pass_num,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
        
    #elif current_run == 2: # run 2 word association learning
       # word_association_memory_eyetracking_task(Photodiode_block,beh_folder,my_win,use_word_sound,use_word_text,img_group_name,image_stimuli,pass_cretria,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
    
    elif current_run in (3,4,5): # run 3,4,5 target detection + pause adjustment random
        # initial for target detection
        mode = 'random' 
        use_stream_sound=use_random_stream_sound 
        target_order = target_order_random
        stream_order = stream_order_random
        # initial for pause adj
        seq_order = seq_order_random
        audio_seq = audio_seq_random
        # start 
        tracker, HOST_EDF, DISP_EDF = eyetracking_prep_calibration_start(eyetracking_folder, sub_id, current_run,my_win,use_eyelink)
        mini_run = 1
        target_detection_task_eyetracking(Photodiode_block,beh_folder,my_win,mini_run,mode,use_syllable_sound,target_text_list,use_stream_sound,target_order,stream_order,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
        pause_adj_main_task_whole_eyetracking(Photodiode_block,beh_folder,my_win,mini_run,seq_order,audio_seq,use_syllable_sound,mode,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
        mini_run = 2
        target_detection_task_eyetracking(Photodiode_block,beh_folder,my_win,mini_run,mode,use_syllable_sound,target_text_list,use_stream_sound,target_order,stream_order,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
        pause_adj_main_task_whole_eyetracking(Photodiode_block,beh_folder,my_win,mini_run,seq_order,audio_seq,use_syllable_sound,mode,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
    
    #elif current_run == 6: # run 1 word leanring
       # word_learning_memory_eyetracking_task(Photodiode_block,beh_folder,my_win,use_word_sound,use_word_text,pass_cretria,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
   #elif current_run == 6: # run 5 word association learning again
        #word_association_memory_eyetracking_task(Photodiode_block,beh_folder,my_win,use_word_sound,use_word_text,img_group_name,image_stimuli,pass_cretria,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
    
    elif current_run in (7,8,9): # run 7,8,9 target detection + pause adjustment structured
        # initial for target detection
        mode = 'structured'
        use_stream_sound=use_structured_stream_sound
        target_order = target_order_structured
        stream_order = stream_order_structured
        # initial for pause adj
        seq_order = seq_order_structured
        audio_seq = audio_seq_structured
        # start 
        tracker, HOST_EDF, DISP_EDF = eyetracking_prep_calibration_start(eyetracking_folder, sub_id, current_run,my_win,use_eyelink)
        mini_run = 1
        target_detection_task_eyetracking(Photodiode_block,beh_folder,my_win,mini_run,mode,use_syllable_sound,target_text_list,use_stream_sound,target_order,stream_order,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
        pause_adj_main_task_whole_eyetracking(Photodiode_block,beh_folder,my_win,mini_run,seq_order,audio_seq,use_syllable_sound,mode,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
        mini_run = 2 
        target_detection_task_eyetracking(Photodiode_block,beh_folder,my_win,mini_run,mode,use_syllable_sound,target_text_list,use_stream_sound,target_order,stream_order,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
        pause_adj_main_task_whole_eyetracking(Photodiode_block,beh_folder,my_win,mini_run,seq_order,audio_seq,use_syllable_sound,mode,subject_info,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)







