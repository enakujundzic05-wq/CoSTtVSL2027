import time
from pathlib import Path
import random
from collections import deque
from collections import defaultdict
# %%
def send_trigger(trigger_code,port):  # TRIGGER CODE
    port.setData(int(trigger_code)) # Set data to send the trigger  # TRIGGER CODE
    # Hold the trigger for 10 milliseconds
    time.sleep(0.01) # TRIGGER CODE
    # Return trigger to zero
    port.setData(0) # TRIGGER CODE
    
#%%
def create_bids_folder_meg(base_floder, sub_id, current_ses):
    # folder
    base_folder = Path(base_floder)
    meg_folder = base_folder / f'sub-{sub_id}' / f'ses-{current_ses}' / 'meg'
    anat_folder = base_folder / f'sub-{sub_id}' / f'ses-{current_ses}' / 'anat'
    beh_folder = base_folder / f'sub-{sub_id}' / f'ses-{current_ses}' / 'beh'
    eyetracking_folder = base_folder / f'sub-{sub_id}' / f'ses-{current_ses}' / 'eyetracking'
    # create folder
    if meg_folder.exists() == False:
        meg_folder.mkdir(parents=True)
    if anat_folder.exists() == False:
        anat_folder.mkdir(parents=True)
    if beh_folder.exists() == False:
        beh_folder.mkdir(parents=True)
    if eyetracking_folder.exists() == False:
        eyetracking_folder.mkdir(parents=True)
    
    # return
    return meg_folder, anat_folder, beh_folder, eyetracking_folder