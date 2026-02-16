# coding=utf-8


from email.mime import audio
from email.policy import default
from enum import auto
import json
import os
import time
import random
import shutil
import subprocess
import sys
import configparser
import logging    



#import gradio as gr
#import numpy as np
#import requests





AUTO_DIR = "D:\\data_center\\video_out\\auto"
AUTO_DOING__DIR = "D:\\data_center\\video_out\\auto_doing"
AGE_VIDEO_PROJECT = "D:\\data_center\\ai_age_project"


sys.path.append(AGE_VIDEO_PROJECT)
cf = configparser.ConfigParser()


def execc_create_video(new_full_path):
    logging.info('execc_create_video is running')
    logging.info('the task path is :%s', new_full_path)


    config_file = os.path.join(AGE_VIDEO_PROJECT, 'age_video_main.conf')
    logging.info('config_file: %s ', config_file)
    cf.read(config_file, encoding='utf-8')
    #cf.read('./age_video_main.conf', encoding='utf-8')
    prompt_file = cf.get('beauty2_conf', 'prompt_file') 
    png_file_path = cf.get('beauty2_conf', 'png_file_path')
    logging.info('system config: prompt_file %s ', prompt_file)
    logging.info('system config: png_file_path  %s', png_file_path)


    txt_list = [os.path.join(new_full_path,name) for name in sorted(os.listdir(new_full_path)) if  name.endswith(('.txt')) ]
    logging.info('txt_list: %s', txt_list)

    new_prompt_file = os.path.join(new_full_path, txt_list[0])
    cf.set('beauty2_conf', 'prompt_file', new_prompt_file) 
    cf.set('beauty2_conf', 'png_file_path', new_full_path)

    prompt_file = cf.get('beauty2_conf', 'prompt_file') 
    png_file_path = cf.get('beauty2_conf', 'png_file_path')
    logging.info('system config:new prompt_file %s ', prompt_file)
    logging.info('system config:new png_file_path %s', png_file_path)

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


def detect_auto_dir():
    folders = []
    for item in os.listdir(AUTO_DIR):
        full_path = os.path.join(AUTO_DIR, item)
        if os.path.isdir(full_path):
            folders.append(item)
    logging.info('auto dir need to handler task_id:%s',  folders)

    if len(folders) > 0 :
        full_path = os.path.join(AUTO_DIR, folders[0])
        shutil.move(full_path, AUTO_DOING__DIR)

        new_full_path = os.path.join(AUTO_DOING__DIR, folders[0])
        execc_create_video(new_full_path)

    return True
        


if __name__ == "__main__": 

    log_file = os.path.join(AGE_VIDEO_PROJECT, 'age_video_main_detect.log')
    logging.basicConfig(filename=log_file, filemode='a', level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    logging.info('age_video_main_detect is running....')

 
    detect_auto_dir()
   
    