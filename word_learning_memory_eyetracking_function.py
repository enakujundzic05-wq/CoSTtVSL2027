from psychopy import core, data, visual, event, sound
import random
import os
import psychtoolbox as ptb
from helper_function import send_trigger



#%%
def word_memory_meg_task(Photodiode_block,data_path,word_learning_memory_result,my_win,use_eyelink,use_meg,tracker=None,port=None,HOST_EDF=None,DISP_EDF=None):
    ####################### initial for this task ############################
    # text initial
    use_intro_text = '''In this task, you will see a picture that belongs to one of the sequences you just learned.
    
Your task is to choose 3 images in the correct order and form the target sequence.

Use arrows "left" and "right", and press "Enter" to confirm your choice.

Start the task by pressing Spacebar'''
    use_text_1 = visual.TextStim(my_win, text=use_intro_text, height=50, pos=[0, 0], 
                            font='Times New Roman', color='white',units='pix',wrapWidth=my_win.size[0]-1)
    correct_text = visual.TextStim(my_win, text='✔', height=100, pos=[0, 0], 
                            font='Times New Roman', color='green',units='pix',wrapWidth=my_win.size[0]-1)
    wrong_text = visual.TextStim(my_win, text='x', height=100, pos=[0, 0], 
                            font='Times New Roman', color='red',units='pix',wrapWidth=my_win.size[0]-1)
    text_stim = visual.ImageStim(my_win, image=None, size=[180,180], pos=[0, -220], 
                           units='pix') #displays the cue image, the first for the sequence completion
    choose_stim = visual.ImageStim(my_win, size=[130,130], pos=[0,-175], 
                            units='pix') #displays the sequence of pictures CHOSEN
    def draw_chosen(chosen):
        # the pictures chosen so far, as a centred row at y = 0
        start_x = -((180 + 20) * len(chosen)) / 2 + 180 / 2
        for i, name in enumerate(chosen):
            visual.ImageStim(my_win, image=os.path.join(img_path, name), size=[180, 180],
                             pos=(start_x + i * (180 + 20), 0), units='pix').draw()
    # correct number
    #CHANGED: Added stimulus path and image path variables for stimuli
    right_num = 0
    syl=""
    stimuli_path="use_stimuli/"
    img_path=stimuli_path
    
   #word dict
    word_dict = {
        '1.tiff': ["1.tiff", "2.tiff", "3.tiff"],
        '2.tiff': ["1.tiff", "2.tiff", "3.tiff"],
        '3.tiff': ["1.tiff", "2.tiff", "3.tiff"],
        '4.tiff': ["4.tiff", "5.tiff", "6.tiff"],
        '5.tiff': ["4.tiff", "5.tiff", "6.tiff"],
        '6.tiff': ["4.tiff", "5.tiff", "6.tiff"],
        '7.tiff': ["7.tiff", "8.tiff", "9.tiff"],
        '8.tiff': ["7.tiff", "8.tiff", "9.tiff"],
        '9.tiff': ["7.tiff", "8.tiff", "9.tiff"],
        '10.tiff': ["10.tiff", "11.tiff", "12.tiff"],
        '11.tiff': ["10.tiff", "11.tiff", "12.tiff"],
        '12.tiff': ["10.tiff", "11.tiff", "12.tiff"]}
    # all syllable initial 
    word_initial=['1.tiff','2.tiff','3.tiff','4.tiff','5.tiff','6.tiff','7.tiff',"8.tiff","9.tiff","10.tiff","11.tiff", "12.tiff"]
    # clock
    my_clock = core.Clock()
    ########################## start text #####################################
    event.clearEvents()
    use_text_1.draw()
    my_win.flip()
    while True:
        keys = event.getKeys(keyList=['space', 'escape'])
        if 'escape' in keys:
            abort_task()
        if 'space' in keys:
            break
        core.wait(0.02)
    my_win.flip()
    core.wait(0.5)
    
    trial_num = 0
    correct_in_a_row = 10 # goes until score of 10 in a row is reached
    streak = 0            # how many trials in a row are correct right now
    cue_deck = []         # the 12 images in random order
    
    while streak < correct_in_a_row: 
        if not cue_deck:
            cue_deck = word_initial.copy()
            random.shuffle(cue_deck)
        current_syllable = cue_deck.pop() # prevents the same image from showing twice before other ones
        #
        img = os.path.join(stimuli_path, syl)
        trial_num +=1
        # the correct answer for this trial
        target = word_dict[current_syllable]
        # set the box
        all_syllables = word_initial.copy()
        random.shuffle(all_syllables)
        n_boxes = len(all_syllables)
        box_size = 140
        gap = 10
        start_x = -((box_size + gap) * n_boxes) / 2 + box_size/2
        boxes = []
        #displays boxes with stimuli
        for i, syl in enumerate(all_syllables):
            x = start_x + i * (box_size + gap)
            rect = visual.Rect(my_win, width=box_size, height=box_size,
                            pos=(x, -220), lineColor="white",fillColor=None)
            img = os.path.join(img_path, syl)
            label = visual.ImageStim(my_win, image=img, size=[130,130],
                                     pos=(x, -220))
            boxes.append((rect, label))
        # 5. 呈现首音节
        text_stim.image = os.path.join(img_path, current_syllable)
        text_stim.pos = (0, 190) 
        text_stim.size = [180, 180]
        #use_text_1.draw()
        text_stim.draw()
        my_win.flip()
        onset_time = core.getTime()
        if use_meg ==1 :
            send_trigger(word_initial.index(current_syllable)+1,port) # changed accordingly 
        if use_eyelink ==1 :
            tracker.sendMessage(str(word_initial.index(current_syllable)+1)) # changed accordingly
        word_learning_memory_result.addData('trial_num',trial_num)
        word_learning_memory_result.addData('stimuli_type','sequence_initial')
        word_learning_memory_result.addData('which_image',current_syllable)
        word_learning_memory_result.addData('correct_or_not','None')
        word_learning_memory_result.addData('onset_time',onset_time)
        word_learning_memory_result.nextEntry()
        # plot boxes
        current_index = 0
        chosen = []
        
        while len(chosen) < 3:
            #
            #use_text_1.draw()
            text_stim.image = os.path.join(img_path, current_syllable)
            text_stim.pos = (0, 190)
            text_stim.size = [180, 180]
            text_stim.draw()
            # 6.1 绘制所有框，当前框高亮
            for idx, (rect, label) in enumerate(boxes):
                if idx == current_index :
                    rect.fillColor = 'lightblue' 
                else:
                    rect.fillColor = None
                        ##
                rect.draw()
                label.draw()
            draw_chosen(chosen)
            my_win.flip()
            
            # 6.3 等待按键
            keys = event.waitKeys(keyList=["left","right","return", "escape"])
            if "escape" in keys:
                if use_eyelink == 1:
                    tracker.setOfflineMode()
                    tracker.closeDataFile()
                    tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
                    core.wait(5.0)
                    tracker.close()
                if os.path.exists(data_path):  # Optional: Delete the existing file before writing (ensures fresh start)
                    os.remove(data_path)
                word_learning_memory_result.saveAsWideText(data_path)
                my_win.close()
                core.quit()
            elif "right" in keys:
                current_index = (current_index + 1) % n_boxes
            elif "left" in keys:
                current_index = (current_index - 1) % n_boxes
            elif "return" in keys:
                # 确认选择
                syl = all_syllables[current_index]
                if syl in chosen:
                    # 已选过则忽略
                    continue
                if use_meg ==1 :
                    send_trigger(word_initial.index(syl)+1+100,port) # changed accordingly 
                if use_eyelink ==1 :
                    tracker.sendMessage(str(word_initial.index(syl)+100+1)) # changed accordingly
                chosen.append(syl)
                onset_time = core.getTime()
                word_learning_memory_result.addData('trial_num',trial_num)
                word_learning_memory_result.addData('stimuli_type','response')
                word_learning_memory_result.addData('which_image',syl)
                word_learning_memory_result.addData('correct_or_not','None')
                word_learning_memory_result.addData('onset_time',onset_time)
                word_learning_memory_result.nextEntry()
        #
        onset_time = core.getTime()
        word_learning_memory_result.addData('trial_num',trial_num)
        word_learning_memory_result.addData('stimuli_type','response')
        word_learning_memory_result.addData('which_image',chosen)
        word_learning_memory_result.addData('correct_or_not',chosen == target)
        streak = streak + 1 if chosen == target else 0 # correct trials in a row (a mistake sets it back to 0)
        word_learning_memory_result.addData('streak',streak)
        word_learning_memory_result.addData('onset_time',onset_time)
        word_learning_memory_result.nextEntry()
        #show all 3 chosen pictures before the feedback
        text_stim.draw()
        for rect, label in boxes:
            rect.draw()
            label.draw()
        draw_chosen(chosen)
        my_win.flip()
        core.wait(0.5)
        # feedback
        if chosen == target:
            correct_text.draw()
            right_num +=1
        else:
            wrong_text.draw()
       # use_text_1.draw() #instructions displayed
        text_stim.draw() #cue image displayed
        for idx, (rect, label) in enumerate(boxes):
            rect.lineColor = "yellow" if idx == current_index else "white" #highlighting the final selection boxes
            rect.draw()
            label.draw()
        my_win.flip()
        my_clock.reset()
        while my_clock.getTime() < 0.5:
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
                word_learning_memory_result.saveAsWideText(data_path)
                my_win.close()
                core.quit()
        # CHANGED: save after every trial, so nothing is lost if the task is stopped or crashes (it can run for a long time now)
        if os.path.exists(data_path):
            os.remove(data_path)
        word_learning_memory_result.saveAsWideText(data_path)
    ##### end task #####
    onset_time = core.getTime()
    word_learning_memory_result.addData('trial_num',0)
    word_learning_memory_result.addData('stimuli_type','memory_result')
    word_learning_memory_result.addData('which_image','None')
    word_learning_memory_result.addData('correct_or_not','None')
    word_learning_memory_result.addData('onset_time',onset_time)
    word_learning_memory_result.addData('correct_number',right_num)
    word_learning_memory_result.nextEntry()    
    my_win.flip()
    return word_learning_memory_result, right_num






#%%
"""def word_learning_meg_task_one_loop(Photodiode_block,data_path,word_learning_memory_result,trial_num,my_win,current_word_num,use_word_sound,use_word_text,use_eyelink,use_meg,tracker=None,port=None,HOST_EDF=None,DISP_EDF=None):
  ####################### initial for this trial ############################
    # text component
    base_letters = use_word_text
    correct_letter = use_word_text[current_word_num-1]
    syl=""
    # stimuli component
    stimuli_path="use_stimuli"
    img_path=stimuli_path
    # word dict
    word_dict = {1:[os.path.join(img_path, "1.tiff"), os.path.join(img_path, "2.tiff"), os.path.join(img_path, "3.tiff")],
                2:[os.path.join(img_path, "4.tiff"), os.path.join(img_path, "5.tiff"), os.path.join(img_path, "6.tiff")],
                3:[os.path.join(img_path, "7.tiff"), os.path.join(img_path, "8.tiff"), os.path.join(img_path, "9.tiff")],
                4:[os.path.join(img_path, "10.tiff"), os.path.join(img_path, "11.tiff"), os.path.join(img_path, "12.tiff")]}
    # all syllable initial 
    word_initial=['1.tiff','2.tiff','3.tiff','4.tiff','5.tiff','6.tiff','7.tiff',"8.tiff","9.tiff","10.tiff","11.tiff", "12.tiff"]
    all_seq=list(word_dict.keys())
    seq_num = next(i for i in word_dict.keys() if i == current_word_num)
    # fixation cross
    #fixation = visual.ShapeStim(my_win,vertices=((0, -25), (0, 25), (0, 0), (-25, 0), (25, 0)),
                                    #lineWidth=3,closeShape=False,lineColor='white',units='pix')
    # correct text
    correct_text = visual.TextStim(my_win, text='✔', height=40, pos=[0, 0], 
                            font='Times New Roman', color='green',units='pix',wrapWidth=my_win.size[0]-1)
    # wrong text
    wrong_text = visual.TextStim(my_win, text='x', height=40, pos=[0, 0], 
                            font='Times New Roman', color='red',units='pix',wrapWidth=my_win.size[0]-1)
    # question text
    question_test = visual.TextStim(my_win, text='Which sequence did you see?', height=40, pos=[0, 200], 
                            font='Times New Roman', color='white',units='pix',wrapWidth=my_win.size[0]-1)
    # x position
    #x_positions = [-382, -127, 127, 382]
    # clock
    my_clock = core.Clock()
    
    def check_escape(): # Escape saves the data and quits
        if event.getKeys(['escape']):
            if use_eyelink == 1:
                tracker.setOfflineMode()
                tracker.closeDataFile()
                tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
                core.wait(5.0)
                tracker.close()
            if os.path.exists(data_path):  # Optional: Delete the existing file before writing (ensures fresh start)
                os.remove(data_path)
            word_learning_memory_result.saveAsWideText(data_path)
            my_win.close()
            core.quit()
    ####################### start experiment #############################
    # start fixation cross
    #fixation.draw()
    my_win.flip()
    if use_meg ==1 :
        send_trigger(75,port) # changed accordingly 
    if use_eyelink ==1 :
        tracker.sendMessage(str(75)) # changed accordingly
    my_clock.reset()
    while my_clock.getTime() < 0.3:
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
            word_learning_memory_result.saveAsWideText(data_path)
            my_win.close()
            core.quit()
    # pre-schedule
    current_sequence = word_dict[current_word_num]
    # the 3 images of the word are loaded now, so nothing has to be read from disk while they are on screen
    image_stims = [visual.ImageStim(my_win, image=path, size=(180, 180), pos=(0,100), units='pix') for path in current_sequence]
    stim_duration = 0.340 # image duration
    full_duration = 0.375           # full stimulus onset 340ms image+35ms blank
    flip_lead = 0.008     # call flip a bit early so it lands on the intended frame
    # 1. show the images one after the other; onsets are scheduled from the first image, so the timing does not drift
    for i, img_stim in enumerate(image_stims):
        if i > 0:
            while my_clock.getTime() < i*full_duration - flip_lead: # wait for the scheduled onset of this image
                check_escape() #above is a function so the whole block is not needed
        img_stim.draw()
        my_win.flip()
        if i == 0: # the word starts with its first image
            onset_time = core.getTime()
            my_clock.reset()
            if use_meg ==1 :
                send_trigger(current_word_num,port) # changed accordingly 
            if use_eyelink ==1 :
                tracker.sendMessage(str(current_word_num)) # changed accordingly
            word_learning_memory_result.addData('trial_num',trial_num)
            word_learning_memory_result.addData('stimuli_type','word_sound')
            word_learning_memory_result.addData('which_sequence', seq_num)
            word_learning_memory_result.addData('correct_or_not','None')
            word_learning_memory_result.addData('onset_time',onset_time)
            word_learning_memory_result.nextEntry()
        while my_clock.getTime() < i*full_duration + stim_duration - flip_lead: # the image stays on
            check_escape()
        my_win.flip() # blank until the next image
    # blank screen until the boxes appear: 1.5 s after the word started (same as in the auditory task)
    while my_clock.getTime() < 0.375*4:
        if event.getKeys(['p']): 
            break
        check_escape()
    # START RESPONSE: SET BOXES AND STIMULI
    # box layout
    all_keys = list(word_dict.keys())
    random.shuffle(all_keys)
    
    n_boxes = len(all_keys)
    box_width = 600 
    box_height = 200
    gap = 20
    start_x = -((box_width + gap) * n_boxes) / 2 + box_width / 2
    
    boxes = []
    box_image_lists = []
    sub_offsets = [-200, 0, 200]  # place for pictures in the box
    
    # 2. Display 4 boxes with 3 stimuli inside each box
    for i, syl in enumerate(all_keys):
        x_center = start_x + i * (box_width + gap)
        
        # Draw the box
        rect = visual.Rect(
            my_win, width=box_width, height=box_height,
            pos=(x_center, -220), lineColor="white", fillColor=None)
        
        # get the list of 3 images
        image_paths = word_dict[syl]
        # display images in the box
        sub_images = []
        for offset, full_path in zip(sub_offsets, image_paths):
            sub_img = visual.ImageStim(
                my_win, 
                image=full_path,   # pass the full path straight to psychopy
                size=[180, 180],
                pos=(x_center + offset, -220) )  # placed side-by-side inside the box
            sub_images.append(sub_img)
            
        boxes.append((rect, sub_images))
        box_image_lists.append(sub_images)
            
    # find the correct choice index for data logging later
    correct_key = current_word_num  
    correct_index = all_keys.index(correct_key)
    

    # 2.3 初始化高亮
    current_index = 0
    for idx, (rect, sub_images) in enumerate(boxes):
        rect.fillColor = 'lightblue' if idx == current_index else None
    
    # draw box
    question_test.draw()
    for rect, sub_images in boxes:
        rect.draw()              # display the container box
        for sub_img in sub_images:
            sub_img.draw()       # display all 3 pictures inside the box
    my_win.flip()
    if use_meg ==1 :
        send_trigger(76,port) # changed accordingly 
    if use_eyelink ==1 :
        tracker.sendMessage(str(76)) # changed accordingly
    # start actual response
    while True:
        question_test.draw()
        for rect, sub_images in boxes:
            rect.draw()          # display the boxes while the question is on the screen
            for sub_img in sub_images:
                sub_img.draw()   # display 3 images inside each box while the question is on the screen
        my_win.flip()
        
        # response
        keys = event.waitKeys(keyList=['left','right','return', 'escape'])
        if 'escape' in keys:
            if use_eyelink == 1:
                tracker.setOfflineMode()
                tracker.closeDataFile()
                tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
                core.wait(5.0)
                tracker.close()
            if os.path.exists(data_path):  # Optional: Delete the existing file before writing (ensures fresh start)
                os.remove(data_path)
            word_learning_memory_result.saveAsWideText(data_path)
            my_win.close()
            core.quit()
            
        if 'left' in keys or 'right' in keys:
            # 取消之前的高亮
            curr_rect, _ = boxes[current_index]
            curr_rect.fillColor = None
            # 更新索引
            if 'right' in keys:
                current_index = (current_index + 1) % len(boxes)
            if 'left' in keys:
                current_index = (current_index - 1) % len(boxes)
            # 新的高亮
            new_rect, _ = boxes[current_index]  #because boxes is tuple it cant have fillColor
            new_rect.fillColor = 'lightblue'
        
        elif 'return' in keys:
            onset_time = core.getTime()
            if use_meg ==1 :
                send_trigger(77,port) # changed accordingly 
            if use_eyelink ==1 :
                tracker.sendMessage(str(77)) # changed accordingly
            word_learning_memory_result.addData('trial_num',trial_num)
            word_learning_memory_result.addData('stimuli_type','response')
            word_learning_memory_result.addData('which_sequence', seq_num)
            word_learning_memory_result.addData('correct_or_not',current_index == correct_index)
            word_learning_memory_result.addData('onset_time',onset_time)
            word_learning_memory_result.nextEntry()
            break
    # feedback
    is_correct   = (current_index == correct_index)
    if is_correct:
        correct_text.draw()
    else:
        wrong_text.draw()
    for rect, sub_images in boxes:  #draw the choices while displaying feedback
        rect.draw()
        for sub_img in sub_images:
            sub_img.draw()
    question_test.draw()
    my_win.flip()
    my_clock.reset()
    while my_clock.getTime() < 0.500:
        if event.getKeys(['escape']):
            if use_eyelink == 1:
                tracker.setOfflineMode()
                tracker.closeDataFile()
                tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
                core.wait(5.0)
                tracker.close()
            if os.path.exists(data_path):  # Optional: Delete the existing file before writing (ensures fresh start)
                os.remove(data_path)
            word_learning_memory_result.saveAsWideText(data_path)
            my_win.close()
            core.quit()
        return data
    return word_learning_memory_result"""


def word_learning_memory_eyetracking_task(Photodiode_block,beh_folder,my_win,use_word_sound,use_word_text,pass_num,subject_info,use_eyelink,use_meg,tracker=None,port=None,HOST_EDF=None,DISP_EDF=None):

    stim_path = 'use_stimuli'
    words = [(1,2,3), (4,5,6), (7,8,9), (10,11,12)]

    # timing (seconds)
    img_interval = 0.375   # a new image appears every 375 ms
    loop_time = 2.0        # 1 sequence length
    blank_time = 0.5       # blank at the end of every sequence
    block_time = 60.0      # each sequence is shown for one minute
    gap_time = 1.0         # blank between two sequences
    n_rounds = 2           # the 4 sequences are shown twice, then once more (1 loop each)
    flip_lead = 0.008      # call flip a little early so it lands on the right frame

    # data file
    sub_id = int(subject_info)  # subject_info is just the subject number
    data_path = beh_folder / f'sub-{sub_id}_ses-0_task-word_exposure_run-0_beh.tsv'
    word_exposure_result = data.ExperimentHandler(name='word_exposure', version='1.0', extraInfo=subject_info)

    # check that all images exist before starting
    for word in words:
        for n in word:
            if not os.path.exists(os.path.join(stim_path, f'{n}.tiff')):
                raise FileNotFoundError(f'Word exposure stimulus not found: {n}.tiff')

    # images: image k of a sequence always has the same place (left, middle, right)
    images = []
    for word in words:
        row = []
        for k, n in enumerate(word):
            row.append(visual.ImageStim(my_win, image=os.path.join(stim_path, f'{n}.tiff'),
                                        size=(180, 180), pos=((k-1)*240, 0), units='pix'))
        images.append(row)

    # text on the screen, the text itself is set before it is drawn
    message = visual.TextStim(my_win, text='', height=40, pos=[0, 0], font='Times New Roman',
                              color='white', units='pix', wrapWidth=my_win.size[0]-1)

    def quit_task():  # Escape: close the eyetracker, save the data and quit
        if use_eyelink == 1:
            tracker.setOfflineMode()
            tracker.closeDataFile()
            tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
            core.wait(5.0)
            tracker.close()
        if len(word_exposure_result.entries) > 0:
            if os.path.exists(data_path):
                os.remove(data_path)
            word_exposure_result.saveAsWideText(data_path)
        my_win.close()
        core.quit()

    ############################## introduction ##############################
    message.text = '''Welcome to the learning task

You will see short sequences of three pictures appear one after the other

Each sequence repeats for one minute, then the next sequence follows

You do not have to do anything, just watch carefully and try to remember the order of images in each sequence.

Start the task by pressing the "Spacebar"'''
    event.clearEvents()
    message.draw()
    my_win.flip()
    onset_time = core.getTime()
    if use_meg == 1:
        send_trigger(91, port)
    if use_eyelink == 1:
        tracker.sendMessage('91')
    word_exposure_result.addData('stimuli_type', 'intro')
    word_exposure_result.addData('onset_time', onset_time)
    word_exposure_result.nextEntry()
    keys = event.waitKeys(keyList=['space', 'escape'])
    if 'escape' in keys:
        quit_task()
    my_win.flip()
    core.wait(1.0)

    ############################## main task ##############################
    block_num = 0
    for i in range(n_rounds + 1):  # the last round is the final round with one loop per sequence
        if i < n_rounds:
            phase = f'round_{i+1}'
            n_loops = int(block_time // loop_time)
        else:
            phase = 'final'
            n_loops = 1

        for w in range(len(words)):
            block_num += 1
            clock = core.Clock()
            for j in range(n_loops):
                onsets = []
                for k in range(3):  # the three images appear one after the other and stay on screen
                    while clock.getTime() < j*loop_time + k*img_interval - flip_lead:
                        if event.getKeys(['escape']):
                            quit_task()
                    for i in range(k + 1):
                        images[w][i].draw()
                    my_win.flip()
                    onsets.append(core.getTime())
                    if j == 0 and k == 0:  # first image of the sequence starts the clock
                        clock.reset()
                        block_start = onsets[0]
                    if k == 0:  # trigger = sequence number (1-4) at the start of every loop
                        if use_meg == 1:
                            send_trigger(w + 1, port)
                        if use_eyelink == 1:
                            tracker.sendMessage(str(w + 1))
                # the images stay, then a blank until the next loop
                while clock.getTime() < j*loop_time + loop_time - blank_time - flip_lead:
                    if event.getKeys(['escape']):
                        quit_task()
                my_win.flip()
                word_exposure_result.addData('stimuli_type', 'loop')
                word_exposure_result.addData('onset_time', onsets[0])
                word_exposure_result.addData('phase', phase)
                word_exposure_result.addData('block', block_num)
                word_exposure_result.addData('which_word', w + 1)
                word_exposure_result.addData('loop_in_block', j + 1)
                word_exposure_result.addData('onset_img2', onsets[1])
                word_exposure_result.addData('onset_img3', onsets[2])
                word_exposure_result.nextEntry()

            core.wait(n_loops*loop_time - clock.getTime())  # rest of the last blank
            block_end = core.getTime()
            word_exposure_result.addData('stimuli_type', 'block_end')
            word_exposure_result.addData('onset_time', block_end)
            word_exposure_result.addData('phase', phase)
            word_exposure_result.addData('block', block_num)
            word_exposure_result.addData('which_word', w + 1)
            word_exposure_result.addData('block_length', block_end - block_start)
            word_exposure_result.nextEntry()
            core.wait(gap_time)  # blank gap before the next sequence

            # save after every sequence
            if os.path.exists(data_path):
                os.remove(data_path)
            word_exposure_result.saveAsWideText(data_path)

    ############################## end of exposure ##############################
    message.text = 'Learning task is finished! Now the sequence-completion task starts'
    message.draw()
    my_win.flip()
    onset_time = core.getTime()
    if use_meg == 1:
        send_trigger(94, port)
    if use_eyelink == 1:
        tracker.sendMessage('94')
    word_exposure_result.addData('stimuli_type', 'exposure_end')
    word_exposure_result.addData('onset_time', onset_time)
    word_exposure_result.nextEntry()
    core.wait(3.0)
    if os.path.exists(data_path):
        os.remove(data_path)
    word_exposure_result.saveAsWideText(data_path)
    my_win.flip()

    ############################## completion task ##############################
    # runs until the participant has 10 correct in a row
    word_memory_meg_task(Photodiode_block, data_path, word_exposure_result, my_win, use_eyelink, use_meg, tracker, port, HOST_EDF, DISP_EDF)

    ############################## end screen ##############################
    message.text = 'This task finished'
    message.draw()
    my_win.flip()
    onset_time = core.getTime()
    if use_meg == 1:
        send_trigger(94, port)
    if use_eyelink == 1:
        tracker.sendMessage('94')
    word_exposure_result.addData('stimuli_type', 'end')
    word_exposure_result.addData('onset_time', onset_time)
    word_exposure_result.nextEntry()
    core.wait(3.0)
    if os.path.exists(data_path):
        os.remove(data_path)
    word_exposure_result.saveAsWideText(data_path)
    my_win.flip()




#%%
"""def word_learning_meg_task(Photodiode_block,data_path,word_learning_memory_result,my_win,use_word_sound,use_word_text,use_eyelink,use_meg,tracker=None,port=None,HOST_EDF=None,DISP_EDF=None):
    ############################## initial for this run ##############################
    # start text
    intro_text = ''' Match the sequence you have seen with the correct sequence displayed below.

During this, you need to memorize the structure of sequences. 

Press "Arrow Left or Right " to choose word and press "Enter" to confirm. 

Press "Spacebar" to start'''
    intro = visual.TextStim(my_win, text=intro_text, height=40, pos=[0, 0], 
                        font='Times New Roman', color='white',units='pix',wrapWidth=my_win.size[0]-1)
    # end text
    end_text = '''Memory Test

Press "Spacebar" to start'''
    end_screen = visual.TextStim(my_win, text=end_text, height=40, pos=[0, 0], 
                        font='Times New Roman', color='white',units='pix',wrapWidth=my_win.size[0]-1)
    # condiiton list
    loop_one_word = 10
    condition_list = [1,2,3,4] * loop_one_word
    random.shuffle(condition_list)
    # clock
    my_clock = core.Clock()
    intro_duration = 60
    ############################## start intro ##########################################
    # start intro 
    intro.draw()
    my_win.flip()
    onset_time = core.getTime()
    if use_meg ==1 :
        send_trigger(73,port) # changed accordingly 
    if use_eyelink ==1 :
        tracker.sendMessage(str(73)) # changed accordingly
    my_clock.reset()
    while my_clock.getTime() < intro_duration:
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
            word_learning_memory_result.saveAsWideText(data_path)
            my_win.close()
            core.quit()
    word_learning_memory_result.addData('trial_num',0)
    word_learning_memory_result.addData('stimuli_type','intro')
    word_learning_memory_result.addData('which_image','None')
    word_learning_memory_result.addData('correct_or_not','None')
    word_learning_memory_result.addData('onset_time',onset_time)
    word_learning_memory_result.nextEntry()
    ############################# start main task #############################
    trial_num =0
    for current_word_num in condition_list:
        trial_num +=1
        word_learning_memory_result = word_learning_meg_task_one_loop(Photodiode_block,data_path,word_learning_memory_result,trial_num,my_win,current_word_num,use_word_sound,use_word_text,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
        
    ############################# end this task ###############################
    # start end 
    end_screen.draw()
    my_win.flip()
    onset_time = core.getTime()
    if use_meg ==1 :
        send_trigger(74,port) # changed accordingly 
    if use_eyelink ==1 :
        tracker.sendMessage(str(74)) # changed accordingly
    my_clock.reset()
    while my_clock.getTime() < intro_duration:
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
            word_learning_memory_result.saveAsWideText(data_path)
            my_win.close()
            core.quit()
    word_learning_memory_result.addData('trial_num',0)
    word_learning_memory_result.addData('stimuli_type','start_memory_test')
    word_learning_memory_result.addData('which_image','None')
    word_learning_memory_result.addData('correct_or_not','None')
    word_learning_memory_result.addData('onset_time',onset_time)
    word_learning_memory_result.nextEntry()
    my_win.flip()
    ############################# ruturn data ##################################
    return word_learning_memory_result"""



#%%
"""def word_learning_memory_eyetracking_task(Photodiode_block,beh_folder,my_win,use_word_sound,use_word_text,pass_num,subject_info,use_eyelink,use_meg,tracker=None,port=None,HOST_EDF=None,DISP_EDF=None):
    ######################### set initial #####################
    # read the info for this run
    sub_id = int(subject_info['Subject ID'])
    current_run = int(subject_info['Run ID'])
    current_ses = int(subject_info['Session ID'])
    # data path
    data_path = beh_folder / f'sub-{sub_id}_ses-{current_ses}_task-word_learning_memory_run-{current_run}_beh.tsv'
    # data
    word_learning_memory_result = data.ExperimentHandler(name='word_learning_memory', version='1.0', extraInfo=subject_info)
    # intro
    intro_text = ''' Welcome to this task!
     
You will see a sequence of pictures, and your task is to match what you have seen with options below.

During this, you need to memorize pictures and their order in those sequences. 

After the matching task, your memory for sequences will be tested.

You will have to learn until you can memorize all 4 sequences.

Press "Spacebar" to start'''
    intro = visual.TextStim(my_win, text=intro_text, height=40, pos=[0, 0], 
                        font='Times New Roman', color='white',units='pix',wrapWidth=my_win.size[0]-1)
    # end text 
    end_text = '''This task finished'''
    end_screen = visual.TextStim(my_win, text=end_text, height=40, pos=[0, 0], 
                        font='Times New Roman', color='white',units='pix',wrapWidth=my_win.size[0]-1)
    # text for memory result
    test_low_memory = '''Opps, seem like you don't remember all 4 sequences
    
Press "Spacebar" to learn the sequences again'''
    test_pass = '''Congratulations, you pass the memory test!
    
Press "Spacebar" to end this task'''
    memory_result_screen = visual.TextStim(my_win, text='', height=40, pos=[0, 0], 
                        font='Times New Roman', color='white',units='pix',wrapWidth=my_win.size[0]-1)
    # my clock
    my_clock = core.Clock()
    ############################# start task ###############################
    ############################# general intro ############################
    # start intro 
    intro.draw()
    my_win.flip()
    onset_time = core.getTime()
    if use_meg ==1 :
        send_trigger(81,port) # changed accordingly 
    if use_eyelink ==1 :
        tracker.sendMessage(str(81)) # changed accordingly
    my_clock.reset()
    while my_clock.getTime() < 60:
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
            word_learning_memory_result.saveAsWideText(data_path)
            my_win.close()
            core.quit()
    word_learning_memory_result.addData('trial_num',0)
    word_learning_memory_result.addData('stimuli_type','general_intro')
    word_learning_memory_result.addData('which_image','None')
    word_learning_memory_result.addData('correct_or_not','None')
    word_learning_memory_result.addData('onset_time',onset_time)
    word_learning_memory_result.nextEntry()
    ############################ start main task ############################
    right_num = 0
    pass_num=8
    result_final = ''
    while right_num < pass_num:
        word_learning_memory_result=word_learning_meg_task(Photodiode_block,data_path,word_learning_memory_result,my_win,use_word_sound,use_word_text,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
        word_learning_memory_result,right_num = word_memory_meg_task(Photodiode_block,data_path,word_learning_memory_result,my_win,use_eyelink,use_meg,tracker,port,HOST_EDF,DISP_EDF)
        if right_num <pass_num:
            memory_result_screen.text = test_low_memory
            result_final = 'fail'
        else:
            memory_result_screen.text = test_pass
            result_final = 'pass'
        # result screen
        memory_result_screen.draw()
        my_win.flip()
        onset_time = core.getTime()
        if use_meg ==1 :
            send_trigger(79,port) # changed accordingly 
        if use_eyelink ==1 :
            tracker.sendMessage(str(79)) # changed accordingly
        my_clock.reset()
        while my_clock.getTime() < 3:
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
                word_learning_memory_result.saveAsWideText(data_path)
                my_win.close()
                core.quit()
        word_learning_memory_result.addData('trial_num',0)
        word_learning_memory_result.addData('stimuli_type','result_screen')
        word_learning_memory_result.addData('which_image','None')
        word_learning_memory_result.addData('correct_or_not','None')
        word_learning_memory_result.addData('onset_time',onset_time)
        word_learning_memory_result.addData('correct_number',result_final)
        word_learning_memory_result.nextEntry()
    ####################### end screen #################################
    end_screen.draw()
    my_win.flip()
    onset_time = core.getTime()
    if use_meg ==1 :
        send_trigger(82,port) # changed accordingly 
    if use_eyelink ==1 :
        tracker.sendMessage(str(82)) # changed accordingly
    my_clock.reset()
    while my_clock.getTime() < 3:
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
            word_learning_memory_result.saveAsWideText(data_path)
            my_win.close()
            core.quit()
    word_learning_memory_result.addData('trial_num',0)
    word_learning_memory_result.addData('stimuli_type','general_end')
    word_learning_memory_result.addData('which_image','None')
    word_learning_memory_result.addData('correct_or_not','None')
    word_learning_memory_result.addData('onset_time',onset_time)
    word_learning_memory_result.nextEntry()
    ####################### save data #################################
    if use_eyelink == 1:
        tracker.setOfflineMode()
        tracker.closeDataFile()
        tracker.receiveDataFile(HOST_EDF, str(DISP_EDF))
        core.wait(5.0)
        tracker.close()
    if os.path.exists(data_path):  # Optional: Delete the existing file before writing (ensures fresh start)
        os.remove(data_path)
    word_learning_memory_result.saveAsWideText(data_path)
    my_win.close()
    core.quit()"""
    
    