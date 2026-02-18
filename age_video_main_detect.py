# coding=utf-8


from email.mime import audio
from email.policy import default
from enum import auto
from urllib import request
import json
import os
import time
import random
import shutil
import subprocess
import sys
import configparser
import logging    


from PIL import Image
#import gradio as gr
#import numpy as np
#import requests





AUTO_DIR = "D:\\data_center\\video_out\\auto"
AUTO_DOING__DIR = "D:\\data_center\\video_out\\auto_doing"
AUTO_DIGITAL__DIR = "D:\\data_center\\video_out\\auto_digital"
AGE_VIDEO_PROJECT = "D:\\data_center\\ai_age_project"
COMFYUI_INPUT_DIR = "D:\\data_center\\ComfyUI_windows_portable_5060ti\\ComfyUI\\input"


sys.path.append(AGE_VIDEO_PROJECT)
cf = configparser.ConfigParser()

def get_digital_conf(new_full_path):
    conf_list = [os.path.join(new_full_path,name) for name in sorted(os.listdir(new_full_path)) if  name.endswith(('.conf')) ]
    ret = 0
    if len(conf_list) != 1:
        return ret
    try:
        logging.info('open the config file: %s', conf_list[0])
        conf_full_path = os.path.join(new_full_path, conf_list[0])
        cf_sfef = configparser.ConfigParser()
        cf_sfef.read(conf_full_path, encoding='utf-8')        
        command = cf_sfef.get('digital_persion_single', 'command')
        image1 = cf_sfef.get('digital_persion_single', 'image1')
        mask1 = cf_sfef.get('digital_persion_single', 'mask1')
        image2 = cf_sfef.get('digital_persion_single', 'image2')
        mask2 = cf_sfef.get('digital_persion_single', 'mask2')
        audio1 = cf_sfef.get('digital_persion_single', 'audio1')
        audio2 = cf_sfef.get('digital_persion_single', 'audio2')
        workflow = cf_sfef.get('digital_persion_single', 'workflow')
        keyword = cf_sfef.get('digital_persion_single', 'keyword')
    except Exception as e:
        logging.info(f"read file error: {e}")
    return command,image1,mask1, image2, mask2, audio1, audio2, workflow,keyword

def queue_prompt_file(task_id, workflow_json_str, keyword, image1, mask1, image2, mask2, audio1, audio2 ):
    logging.info('queue_prompt_file is beging,  task_id:%s', task_id)
    #print('queue_prompt_file is beging,  workflow_json_str:{}'.format( workflow_json_str) )
    prompt = json.loads(workflow_json_str)
  
    logging.info('aaaaaaaaa, mask1:%s,  mask2:%s, image1:%s, image2:%s',  mask1,  mask2, image1, image2)
 
    random_number = random.randint(1, 10000000)   
    prompt_detail_str = keyword
    #print(prompt_detail_str)

    #prompt["1111"] = "{\"inputs\":{\"image\": \"b_34171538_01_bg.png\" }, \"class_type\": \"LoadImage\", \"_meta\": {\"title\": \"加载图像\" } }"
    #prompt["1112"] = "{\"inputs\":{\"image\": \"b_34171538_01_mask.png\" }, \"class_type\": \"LoadImage\", \"_meta\": {\"title\": \"加载图像\" } }"

    logging.info('prompt_detail_str:%s', prompt_detail_str)
    prompt["24"]["inputs"]["audio"] =  audio1
    prompt["90"]["inputs"]["audio"] =  audio2
    prompt["14"]["inputs"]["text"] = prompt_detail_str
    prompt["32"]["inputs"]["image"] = image1
    prompt["137"]["inputs"]["image"] = image2
    prompt["1111"]["inputs"]["image"] = mask1
    prompt["1112"]["inputs"]["image"] = mask2
    prompt["129"]["inputs"]["mode.mask_1"] = ["1113",0]
    prompt["129"]["inputs"]["mode.mask_2"] = ["1114",0]  
    prompt["130"]["inputs"]["mode.mask_1"] = ["1113",0]
    prompt["130"]["inputs"]["mode.mask_2"] = ["1114",0]      
    prompt["141"]["inputs"]["filename_prefix"] = task_id + '\\' + 'b_'+  task_id
    #prompt["162"]["inputs"]["filename_prefix"] = task_id + '\\' + 'b_'+  task_id
    prompt["145:106"]["inputs"]["seed"] = random_number
    prompt["146:106"]["inputs"]["seed"] = random_number + 1

    #logging.info('prompt..: %s', prompt)
    p = {"prompt": prompt}
    data = json.dumps(p).encode('utf-8')
    logging.info('cccccc')
    req =  request.Request("http://127.0.0.1:8188/prompt", data=data)
    request.urlopen(req)
    logging.info('digital_persion queue_prompt_file is end')

def execc_digital_persion(new_full_path, task_id):
    command, image1, mask1, image2, mask2, audio1, audio2, workflow, keyword = get_digital_conf(new_full_path)

    logging.info('open a workflow file: %s', workflow)
    full_workflow = os.path.join(AGE_VIDEO_PROJECT, workflow)
    workflow_fp = open(full_workflow,"r", encoding='utf-8')
    workflow_json_str =  workflow_fp.read()
    #logging.info( 'workflow_json_str:',  workflow_json_str)

    image11 = os.path.join(new_full_path, image1)
    mask11 = os.path.join(new_full_path, mask1)
    image22 = os.path.join(new_full_path, image2)
    mask22 = os.path.join(new_full_path, mask2)
    audio11 = os.path.join(new_full_path, audio1)
    audio22 = os.path.join(new_full_path, audio2)
    shutil.copy(image11, COMFYUI_INPUT_DIR)
    shutil.copy(mask11, COMFYUI_INPUT_DIR)
    shutil.copy(image22, COMFYUI_INPUT_DIR)
    shutil.copy(mask22, COMFYUI_INPUT_DIR)

    shutil.copy(audio11, COMFYUI_INPUT_DIR)
    shutil.copy(audio22, COMFYUI_INPUT_DIR)
    queue_prompt_file(task_id, workflow_json_str, keyword, image1, mask1, image2, mask2, audio1, audio2,)
    workflow_fp.close()
    return

def execc_create_video(new_full_path):
    logging.info('execc_create_video is running')
    logging.info('the task path is :%s', new_full_path)

    duration_shot = get_duration_conf(new_full_path)
    config_file = os.path.join(AGE_VIDEO_PROJECT, 'age_video_main.conf')
    logging.info('config_file: %s ', config_file)
    cf.read(config_file, encoding='utf-8')
    #cf.read('./age_video_main.conf', encoding='utf-8')
    prompt_file = cf.get('beauty2_conf', 'prompt_file') 
    png_file_path = cf.get('beauty2_conf', 'png_file_path')
    workflow_template_file = cf.get('beauty2_conf', 'workflow_template_file')
    logging.info('system config: prompt_file %s ', prompt_file)
    logging.info('system config: png_file_path  %s', png_file_path)
    logging.info('system config: workflow_template_file  %s', workflow_template_file)


    txt_list = [os.path.join(new_full_path,name) for name in sorted(os.listdir(new_full_path)) if  name.endswith(('.txt')) ]
    logging.info('txt_list: %s', txt_list)

    new_prompt_file = os.path.join(new_full_path, txt_list[0])
    cf.set('beauty2_conf', 'prompt_file', new_prompt_file) 
    cf.set('beauty2_conf', 'png_file_path', new_full_path)
    if duration_shot == '10s':
        cf.set('beauty2_conf', 'workflow_template_file', 'D:\\data_center\\ai_age_project\\video_wan2_2_14B_i2v_comm_2v.json')
        cf.set('beauty2_conf', 'duration_shot', '10s')
    else:
        cf.set('beauty2_conf', 'workflow_template_file', 'D:\\data_center\\ai_age_project\\video_wan2_2_14B_i2v_comm.json')

    prompt_file = cf.get('beauty2_conf', 'prompt_file') 
    png_file_path = cf.get('beauty2_conf', 'png_file_path')
    workflow_template_file = cf.get('beauty2_conf', 'workflow_template_file')
    logging.info('system config:new prompt_file %s ', prompt_file)
    logging.info('system config:new png_file_path %s', png_file_path)
    logging.info('system config:new workflow_template_file  %s', workflow_template_file)

    with open(config_file, 'w', encoding='utf-8') as configfile:
        cf.write(configfile)


    cmd_str = AGE_VIDEO_PROJECT + '\\age_video_main.bat'
    try:
        logging.info(f'command: {cmd_str}')
        result = subprocess.run(cmd_str, check=True, capture_output=True, text=True)
        logging.info(f"execc_create_video  was successful")
    except subprocess.CalledProcessError as e:
        logging.info(f"execc_create_video failed: \n{e.stderr}")
    except FileNotFoundError:
        logging.info(f"error ")

    return 

def get_duration_conf(full_path):
    cf2 = configparser.ConfigParser()
    txt_list = [os.path.join(full_path,name) for name in sorted(os.listdir(full_path)) if  name.endswith(('.conf')) ]
    if len(txt_list) <= 0 :
        return None
    logging.info('txt_list: %s', txt_list)
    config_file = os.path.join(full_path, txt_list[0])
    logging.info('config_file: %s ', config_file)
    cf2.read(config_file, encoding='utf-8')
    if not cf2.has_section('assembly_conf'):
        return None
    if not cf2.has_option('assembly_conf', 'duration_shot'):
        return None
    duration_shot = cf2.get('assembly_conf', 'duration_shot')

    return duration_shot

def get_taskid_config(full_path):
    cf2 = configparser.ConfigParser()
    txt_list = [os.path.join(full_path,name) for name in sorted(os.listdir(full_path)) if  name.endswith(('.conf')) ]
    if len(txt_list) <= 0 :
        return None

    logging.info('txt_list: %s', txt_list)
    config_file = os.path.join(full_path, txt_list[0])
    logging.info('config_file: %s ', config_file)
    cf2.read(config_file, encoding='utf-8')
    if not cf2.has_section('digital_persion_single'):
        return None
    if not cf2.has_option('digital_persion_single', 'command'):
        return None

    command = cf2.get('digital_persion_single', 'command')
    return command

def detect_auto_dir():
    folders = []
    for item in os.listdir(AUTO_DIR):
        full_path = os.path.join(AUTO_DIR, item)
        if os.path.isdir(full_path):
            folders.append(item)
    logging.info('auto dir need to handler task_id:%s',  folders)

    if len(folders) > 0 :
        full_path = os.path.join(AUTO_DIR, folders[0])
        comm = get_taskid_config(full_path)
        #logging.info('comm is : ', comm)
        if comm == None or comm == '':
            try:
                shutil.move(full_path, AUTO_DOING__DIR)
            except FileExistsError:
                logging.info('ERROR Destination file already exists')
            new_full_path = os.path.join(AUTO_DOING__DIR, folders[0])
            execc_create_video(new_full_path)            
        elif comm == 'digital_persion_001':
            task_id = folders[0]
            logging.info('comm is digital_persion_001, taskid: %s', task_id)
            try:
                shutil.move(full_path, AUTO_DIGITAL__DIR)
                digital_full_path = os.path.join(AUTO_DIGITAL__DIR, task_id)
                execc_digital_persion(digital_full_path, task_id)
            except FileExistsError:
                logging.info('ERROR Destination file already exists, ', AUTO_DIGITAL__DIR)
            

    return True
        


if __name__ == "__main__": 

    log_file = os.path.join(AGE_VIDEO_PROJECT, 'age_video_main_detect.log')
    logging.basicConfig(filename=log_file, filemode='a', level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    logging.info('age_video_main_detect is running....')

 
    detect_auto_dir()
   
    