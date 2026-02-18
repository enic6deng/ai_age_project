# coding=utf-8

import configparser
import json
from urllib import request
import os
import numpy as np
import sys
import inspect
import argparse
import shutil
import sys
import time
import logging  
from PIL import Image

#AGE_VIDEO_PROJECT = "E:\\document\\ai_age_project"
AGE_VIDEO_PROJECT = "D:\\data_center\\ai_age_project"
sys.path.append(AGE_VIDEO_PROJECT)
cf = configparser.ConfigParser()


def queue_prompt_file(workflow_json_str, start_png, end_png, img_type, task_id, file_prefix):
    logging.info('queue_prompt_file is beging, ')
    #print('queue_prompt_file is beging,  workflow_json_str:{}'.format( workflow_json_str) )
    start_png_it = start_png.split('\\')[-1]
    end_png_it = end_png.split('\\')[-1]

    prompt = json.loads(workflow_json_str)
    logging.info('load workflow_json_str over')
    prompt["6"]["inputs"]["text"] = "1girl"
    prompt["62"]["inputs"]["image"] = start_png_it
    prompt["71"]["inputs"]["image"] = end_png_it
    if img_type == 1:
        prompt["67"]["inputs"]["width"] = 480
        prompt["67"]["inputs"]["height"] = 832
    #file_prefix = task_id +'_'+ '1'
    prompt["75"]["inputs"]["filename_prefix"] = task_id + '\\' + file_prefix + '_'
    logging.info('file_prefix: %s', file_prefix)
    p = {"prompt": prompt}
    data = json.dumps(p).encode('utf-8')
    logging.info('json.dumps is over')
    req =  request.Request("http://127.0.0.1:8188/prompt", data=data)
    request.urlopen(req)
    logging.info('queue_prompt_file is end')


def craete_sfef_video(start_png, end_png, workflow_template_file, comfyui_input_dir, task_id, file_prefix):
    logging.info( 'craete_sfef_video begining...' )
    try:
        logging.info('open a workflow file: %s', workflow_template_file)
        with open (workflow_template_file,"r", encoding='utf-8') as workflow:
            workflow_json_str =  workflow.read()
            #logging.info( 'workflow_json_str:',  workflow_json_str)
            shutil.copy(start_png, comfyui_input_dir)
            shutil.copy(end_png, comfyui_input_dir)
            image = Image.open(start_png)
            width, height = image.size
            img_type = 0
            if height > width :
                img_type = 1
            logging.info('start_png:%s, end_png: %s,  width:%d, heght:%d, img_type:%s,', start_png, end_png, width, height, img_type)
            queue_prompt_file(workflow_json_str, start_png, end_png, img_type, task_id, file_prefix)
    except Exception as e:
        logging.info(f"read file error: {e}")


if __name__ == "__main__": 

    conf_file = os.path.join(AGE_VIDEO_PROJECT, 'ai_sfef.conf')
    cf.read(conf_file, encoding='utf-8')

    log_file = os.path.join(AGE_VIDEO_PROJECT, 'ai_sfef.log')
    logging.basicConfig(filename=log_file, filemode='a', level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    logging.info('ai_sfef  is running....')
    logging.info('system config: png_start_file_path %s ', cf.get('sfef_conf', 'png_start_file_path'))
    logging.info('system config: png_end_file_path %s ', cf.get('sfef_conf', 'png_end_file_path'))
    logging.info('system config: workflow_template_file %s ', cf.get('sfef_conf', 'workflow_template_file'))
    logging.info('system config: comfyui_input_dir %s ', cf.get('sfef_conf', 'comfyui_input_dir'))
    logging.info('system config: task_id %s ', cf.get('sfef_conf', 'task_id'))
    craete_sfef_video(cf.get('sfef_conf', 'png_start_file_path'), cf.get('sfef_conf', 'png_end_file_path'), cf.get('sfef_conf', 'workflow_template_file'),cf.get('sfef_conf', 'comfyui_input_dir'), cf.get('sfef_conf', 'task_id'))

    
